BASH_HEADER = [r"#!/bin/bash"]
# currently not compliant with gpu submission.
SLURM_STRINGS = {
    "partition" : r"#SBATCH --partition=",
    "qos" : r"#SBATCH --qos=",
    "nodes" : r"#SBATCH --nodes=",
    "ntasks" : r"#SBATCH --ntasks=",
    "time" : r"#SBATCH --time=",
    "name" : r"#SBATCH --job-name=",
    "oname" : r"#SBATCH --output=",
    "account" : r"#SBATCH --account=",
    "gres" : r"#SBATCH --gres=",
}

TOKENS = 'abcdefghijklmnopqrstuvwxyz1234567890'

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
