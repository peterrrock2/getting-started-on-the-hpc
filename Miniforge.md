# Installing Miniforge (Conda) on the DSI Cluster

Use **Miniforge** to set up a single global `base` Conda environment in your home folder for
general command-line tools and non-Python libraries you want available everywhere on the cluster.
Miniforge provides both `conda` and `mamba` preconfigured exclusively for the open-source
`conda-forge` channel, which avoids Anaconda's Terms of Service prompts and cross-channel package
conflicts. For Python packages, use [`uv`](Python_with_uv.md) so each Python project keeps its own
isolated environment.

Installing Miniforge once in your home folder (`~/miniforge3`) works well on DSI:

- **Persistent everywhere:** Your home folder (`/home/<YOUR_CNETID>`) is visible from every login
  node and compute node, so tools in your `base` environment stay available across interactive
  sessions and Slurm batch jobs.
- **Plenty of room:** Your home folder has a **50 GB** quota, which gives you space for Miniforge
  and general tools (keep large datasets in `/net/spaces/mduchin/dnd_shared`, not in `~`).
- **Lustre-friendly:** Keeping Conda in your home folder avoids placing tens of thousands of tiny
  package files onto DSI's shared Lustre filesystem (`/net/spaces`).

See
[DSI environment management](https://cluster-policy.ds.uchicago.edu/using-the-cluster/environments/)
for cluster-level background.

---

## 1. Start a short interactive session on a compute node

Because installing packages can exceed DSI's login-node CPU and memory limits, run the
installation on a compute node instead of the login node.

From your local machine, sign in with `ssh hpc` (or `ssh hpc-fe01`), then request a short
interactive session on the `DDRI` partition:

```bash
srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=01:00:00 bash -l
```

Wait until a new prompt appears (you can run `hostname` to confirm you are on a compute node, not
`fe01`, `fe02`, or `fe03`).

---

## 2. Download and install Miniforge in your home folder

Run these commands one at a time on the compute node:

```bash
cd ~
curl -fLO https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b -p "$HOME/miniforge3"
```

What these flags do:

- `-b`: runs the installer in batch mode without interactive prompts.
- `-p "$HOME/miniforge3"`: installs Miniforge into `/home/<YOUR_CNETID>/miniforge3`.

Remove the installer file once it finishes:

```bash
rm Miniforge3-Linux-x86_64.sh
```

---

## 3. Initialize Conda for Bash

Tell Bash to activate your `base` Conda environment automatically whenever you sign in:

```bash
"$HOME/miniforge3/bin/conda" init bash
source ~/.bashrc
conda --version
```

Your terminal prompt should now start with `(base)`.

---

## 4. Installing tools into your `base` environment

Whenever you need a Conda-packaged tool or non-Python library available across your sessions,
install it into `base` from an interactive compute node (not a login node):

```bash
mamba install <package_name>
```

`mamba` is included with Miniforge and accepts the same subcommands as `conda` (`conda install`
works too), but its native C++ extractor unpacks large packages with thousands of files noticeably
faster on DSI's network home directory. Because Miniforge already defaults strictly to
`conda-forge`, you do not need to pass `-c conda-forge` on each install.

If an interrupted install ever triggers a `CondaVerificationError` about a corrupted package in
`~/miniforge3/pkgs/`, clear the cached files with `conda clean --all -y` and rerun
`mamba install`.

Keep Python project dependencies out of `base` and manage them per project with
[`uv`](Python_with_uv.md) instead so projects cannot break each other's Python versions or
libraries. _(If two non-Python tools ever conflict in `base`, you can still isolate one in a named
environment with `mamba create -n <env_name> <package_name>`.)_

When you are finished installing, type `exit` to release the compute node and return to the login
node.

---

## Using your `base` environment in Slurm batch scripts

Because `conda init bash` activates `(base)` by default when you log in, and `sbatch` exports your
current shell environment to the compute node, any tools installed in `base` are automatically
available in your Slurm batch jobs with no extra activation lines needed.

---

## Keeping within your 50 GB home quota

Because your home directory has a strict 50 GB limit:

- Keep datasets, simulation outputs, and project folders in `/net/spaces/mduchin/dnd_shared`,
  **not** in `~`.
- Check how much space Miniforge and your home folder are using:

  ```bash
  du -sh ~/miniforge3 ~/*
  ```

- Clear unused downloaded package caches safely with:

  ```bash
  conda clean --all
  ```
