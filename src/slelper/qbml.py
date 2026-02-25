import os
from pathlib import Path
import hydra
from omegaconf import DictConfig


STOCK_LINES = [
    "module purge",
    "echo 'This job started at:'",
    "date",
    r"source $HOME/.bashrc",
]

TERMINATING_LINES = [
    "echo 'This job ended at:'",
    "date",
]

def composerun(fname : str,
               slurmlines : list,
               cfg : DictConfig):
    mpbool, ncores = tuple(cfg.jobspec.nt)
    inp_pth = Path(cfg.jobspec.input_pth)
    out_pth = Path(cfg.jobspec.output_pth)
    if mpbool:
        qchem_command = [f"qchem -nt {ncores} {inp_pth} {out_pth}"]
    else:
        qchem_command = [f'qchem {inp_pth} {out_pth}']
    script_lines = slurmlines + [""] + STOCK_LINES + [""] + qchem_command + [""] + TERMINATING_LINES
    with open(fname+'.sh', 'w') as f:
        f.writelines('\n'.join(script_lines))
        f.close()
    os.system(f"sbatch {fname}.sh")

def composerun(
        fname str,
        slurmlines : list,
        cfg : DictConfig,
):
