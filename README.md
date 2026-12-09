# Getting Started on the UChicago DSI Cluster

This repository contains beginner-friendly guides and cheat sheets for getting up and running on
the **University of Chicago Data Science Institute (DSI) high-performance computing (HPC)
cluster**. It is written for people who have never used a cluster before and may not yet be
comfortable working in a terminal.

## Cluster overview

A cluster is a collection of powerful computing **nodes** that you connect to over the internet
from your local machine:

- **Login nodes:** You sign in to a login node to organize files, write or upload scripts, and
  submit work. Do **not** run heavy computations on a login node: that steals resources from other
  users and may get you kicked off the cluster.
- **Slurm (Simple Linux Utility for Resource Management):** The scheduler that manages the job
  queue and assigns your work to an available **compute node** so everyone shares the cluster
  fairly without stepping on each other's toes.
- **Compute nodes:** The heavy-lifting machines where your actual code and jobs run.

For lab work, you will use the **`general`** and **`DDRI`** partitions and the shared project
folder at `/net/spaces/mduchin/dnd_shared`.

---

> **First time setting up the cluster?** Follow a complete single-page end-to-end guide:
>
> - **[Setup Walkthrough (MacOS)](MacOS_setup_walkthrough.md)**
> - **[Setup Walkthrough (Windows)](Windows_setup_walkthrough.md)**

---

## Quick steps

If you prefer a shorter checklist linking out to individual topic guides, work through these steps
in order:

### 1. Get a DSI account and lab access

Before setting up SSH, make sure your cluster account is active. This generally means checking
with me.

Wait until you receive confirmation that your account is active before continuing. See
[DSI access and eligibility](https://cluster-policy.ds.uchicago.edu/quickstart/accounts/).

### 2. Connect to the cluster from your local machine

If you are **off campus**, you will need the **UChicago cVPN** connected first (covered at the top
of both guides below).

Open the guide for your operating system to open a terminal, create an SSH key, and sign in:

- [Windows (PowerShell)](SSH_on_Windows.md)
- [Mac or Linux (Terminal)](SSH_on_Mac_and_Linux.md)
- [Save the lab's SSH shortcuts (`hpc` and `hpc-transfer`)](SSH_shortcuts.md)

Once you are signed in, commands you type in that terminal window run **on the cluster**, not on
your local machine. Try these three commands one at a time (type or paste a line and press Enter):

```bash
whoami
hostname
pwd
```

You should see:

- `whoami` → your **CNetID**
- `hostname` → the name of the **login node** you landed on (for example, `fe01`, `fe02`, or
  `fe03`)
- `pwd` → your current directory (with `ssh hpc` or `ssh hpc-fe01`, this should be
  `/net/spaces/mduchin/dnd_shared`; with `ssh hpc-transfer`, it is your home directory
  `/home/<YOUR_CNETID>`)

DSI uses a load balancer (`login.ds.uchicago.edu`), so you may land on a different login node next
time. That is normal: your files live on shared storage and remain available regardless of which
login node answers. See
[How DSI login nodes work](https://cluster-policy.ds.uchicago.edu/using-the-cluster/login-nodes/).

### 3. Set up your software environment (`uv` and Miniforge)

Follow [Managing Python environments with `uv`](Python_with_uv.md) to install `uv` for isolated
per-project Python environments. If you also need general command-line tools or non-Python
libraries available everywhere, follow [Installing Miniforge](Miniforge.md) to set up a global
`base` Conda environment in your home folder.

### 4. Run your first job or open an interactive session

Depending on what you need to do next:

- **Submit a background (batch) job:** Follow [Run your first Slurm job](Slurm.md) to create a
  practice folder, submit a simple one-line job, check its status, and read its output. Then try
  [downloading the output to your local machine](Moving_files_to_and_from_the_cluster.md).
- **Work interactively (terminal or VS Code):** Follow
  [Connecting VS Code to an interactive DDRI session](Linking_VSCode_to_DSI.md) to request a
  compute node and edit or run code directly in VS Code.

When you are finished working, type `exit` in your SSH window to disconnect and return to your
local machine. Any batch jobs you already submitted with `sbatch` will keep running on the cluster
even after you disconnect or shut down your local machine.

---

## Guides and cheat sheets in this repo

| Guide                                                                              | What it covers                                                                                               |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| [SSH_on_Windows.md](SSH_on_Windows.md)                                             | UChicago cVPN, OpenSSH setup, SSH keys, and first login on Windows (PowerShell).                             |
| [SSH_on_Mac_and_Linux.md](SSH_on_Mac_and_Linux.md)                                 | UChicago cVPN, SSH keys, SSH agent, and first login on macOS and Linux.                                      |
| [SSH_shortcuts.md](SSH_shortcuts.md)                                               | Setting up `hpc`, `hpc-transfer`, and compute-node shortcuts in `~/.ssh/config`.                             |
| [Unix_Commands.md](Unix_Commands.md)                                               | Beginner cheat sheet for navigating folders, reading logs, copying/removing files, and permissions.          |
| [HPC_folder_structure.md](HPC_folder_structure.md)                                 | Where to put code, data, environments, and temporary files (and how to check quotas).                        |
| [Moving_files_to_and_from_the_cluster.md](Moving_files_to_and_from_the_cluster.md) | Uploading and downloading files with `sftp`, `scp`, `rsync`, or FileZilla (graphical).                       |
| [Python_with_uv.md](Python_with_uv.md)                                             | Installing `uv` for isolated per-project Python environments (`uv init`, `uv add`, `uv run`).                |
| [Miniforge.md](Miniforge.md)                                                       | Installing Miniforge (Conda) in your home directory for a global `base` environment (non-Python/CLI tools).  |
| [Slurm.md](Slurm.md)                                                               | Running your first batch job, DSI QoS tiers, and a reference for `sbatch`, `squeue`, `sacct`, and `scancel`. |
| [Slurm_examples/README.md](Slurm_examples/README.md)                               | Worked examples of Bash scripts, passing arguments, and running Python CLIs on Slurm.                        |
| [Linking_VSCode_to_DSI.md](Linking_VSCode_to_DSI.md)                               | Requesting interactive `DDRI` compute nodes and connecting VS Code Remote-SSH.                               |
| [MacOS_setup_walkthrough.md](MacOS_setup_walkthrough.md)                           | End-to-end MacOS walkthrough: SSH, `uv` and Miniforge (`mamba`), VS Code Remote-SSH, and Slurm Example 1.    |
| [Windows_setup_walkthrough.md](Windows_setup_walkthrough.md)                       | End-to-end Windows walkthrough: SSH, `uv` and Miniforge (`mamba`), VS Code Remote-SSH, and Slurm Example 1.  |
| [Troubleshooting.md](Troubleshooting.md)                                           | Fixes for common SSH, cVPN, load-balancer outage, VS Code, Slurm, `uv`, and storage errors.                  |

---

## Getting help

- **Common errors:** Check [Troubleshooting.md](Troubleshooting.md) first for fixes to
  `No route to host`, SSH key issues, VS Code connection errors, Slurm limits, and quota warnings.
- **Cluster status:** If a connection times out or jobs seem stuck, check the
  [DSI Grafana Dashboard](https://grafana.ds.uchicago.edu/) or `#dsi-cluster-information` on Slack
  first.
- **DSI documentation:** [DSI Cluster Information Portal](https://cluster-policy.ds.uchicago.edu/)
- **DSI support:** Email `dsisupport@uchicago.edu`, ask in `#dsi-cluster-information` on the DSI
  Slack workspace, or visit the
  [DSI contact page](https://cluster-policy.ds.uchicago.edu/contact/). When asking for help,
  include your **CNetID**, the exact command you ran, the exact error message, and your **job ID**
  (if you have one).
