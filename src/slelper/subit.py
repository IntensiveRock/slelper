import os
import random

import click
from omegaconf import DictConfig, OmegaConf

from slurmhelper import qchem

BASH_HEADER = [r"#!/bin/bash"]

SLURM_STRINGS = {
    "partition" : r"#SBATCH --partition=",
    "qos" : r"#SBATCH --qos=",
    "nodes" : r"#SBATCH --nodes=",
    "ntasks" : r"#SBATCH --ntasks-per-node=",
    "time" : r"#SBATCH --time=",
    "name" : r"#SBATCH --job-name=",
    "oname" : r"#SBATCH --output=",
    "account" : r"#SBATCH --account="
}

TOKENS = 'abcdefghijklmnopqrstuvwxyz1234567890'

@click.command()
@click.argument('cfg', type=click.Path(exists=True))
@click.argument('jobspec', nargs=-1)
def submitjobs(cfg : str, jobspec : list):
    cfg = OmegaConf.load(cfg)
    subfilename = "".join([TOKENS[random.randint(0,35)] for _ in range(8)])
    slurmlines = [SLURM_STRINGS[key]+str(cfg.slurm[key]) for key in cfg.slurm.keys()]
    if cfg.spec == 'qchem':
        cfg.jobspec.input_pth = jobspec[0]
        cfg.jobspec.output_pth = jobspec[1]
        qchem.composerun(subfilename, BASH_HEADER+slurmlines, cfg)
    elif cfg.spec == 'qbml':
        ...



if __name__ == "__main__":
    submitjobs()
