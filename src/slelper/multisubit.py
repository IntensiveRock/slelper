"""
Wrap subit.py to submit multiple jobs simulultaneously.
"""
import os
import random
from pathlib import Path
import hydra
from omegaconf import DictConfig, OmegaConf, ListConfig
import click
import logging

from slelper.constants import *

import importlib
import pkgutil

logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)
_logger.setLevel(logging.INFO)


@click.command()
@click.option('-c', '--config-pth', help="Path to slelper config file.", required=True)
@click.option('-s', '--submit', help="Whether (True) to not (False) to submit scripts.", default=True)
def slelpit(config_pth : DictConfig, submit):
    """
    Submit slurm job(s) for certain software patterns.
    """
    discovered_plugins = {
        name: importlib.import_module(name)
        for finder, name, ispkg
        in pkgutil.iter_modules()
        if name.startswith('slelper_')
    }
    assert len(discovered_plugins) == 1, "More than 1 plugin exists that can be used. Please check your install plugins."
    cfg = OmegaConf.load(config_pth)
    _logger.info("Loaded slelper configuration.")
    conflurm_cfg(cfg.slurm, cfg.n_jobs)
    massaged_cfg = slurmassage_cfg(cfg.slurm, cfg.n_jobs)
    cfg['slurm'] = massaged_cfg
    _logger.info(f"Confirmed slelper configuration for {cfg.n_jobs} spec={cfg.spec} job(s).")
    perjob_slurmlines = [[SLURM_STRINGS[key]+str(massaged_cfg[key][i]) for key in massaged_cfg.keys()] for i in range(cfg.n_jobs)]
    subfilenames = ["".join([TOKENS[random.randint(0,35)] for _ in range(8)]) for _ in range(cfg.n_jobs)]

    # Pass the configuration to the disired software plugin.
    # Plugins should be their own directory
    # We can find plugins!
    plugin_key = [key for key in discovered_plugins.keys()]
    plugin = importlib.import_module(plugin_key[0])
    plugin_line_builder = plugin.CMD_Builder(cfg)
    plugin_lines = [plugin_line_builder.compute_lines(runnum) for runnum in range(cfg.n_jobs)]
    script_lines = [BASH_HEADER + perjob_slurmlines[i] + [""] + STOCK_LINES + [""] + plugin_lines[i] + [""] + TERMINATING_LINES for i in range(cfg.n_jobs)]
    os.mkdir("runfiles")
    for i in range(cfg.n_jobs):
        with open('runfiles/'+subfilenames[i]+'.sh', 'w') as f:
            f.writelines('\n'.join(script_lines[i]))
            f.close()
    if submit:
        for fname in subfilenames:
            os.system(f"sbatch runfiles/{fname}.sh")


def conflurm_cfg(
        slcfg : dict, n_jobs : int
) -> bool:
    """
    Assert that the dictionary can be used to create job(s).
    """
    for key in slcfg.keys():
        val = slcfg[key]
        if type(val) == ListConfig:
            assert len(val) == 1 or len(val) == n_jobs, f"Unsure how to broadcast options for key={key}. Incorrect number of arguments."
        

def slurmassage_cfg(slcfg : dict, n_jobs : int):
    """
    Massage all slurm config entries to lists of length n_jobs.
    """
    massaged_dict = {}
    for key in slcfg.keys():
        val = slcfg[key]
        if type(val) != ListConfig:
            if key == "name":
                massaged_dict[key] = [val+f'{i+1}' for i in range(n_jobs)]
            elif key == "oname":
                massaged_dict[key] = [val+f'{i+1}.out' for i in range(n_jobs)]
            else:
                massaged_dict[key] = [val for _ in range(n_jobs)]
        else:
            massaged_dict[key] = val
    return massaged_dict
    

