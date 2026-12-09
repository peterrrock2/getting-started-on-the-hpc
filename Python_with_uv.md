# Managing Python Environments with `uv`

The DSI cluster provides only a minimal system Python, so each user manages their own Python
versions and packages. For Python projects, I recommend using
**[`uv`](https://docs.astral.sh/uv/)**, a single fast tool that installs Python and gives every
project its own isolated `.venv` without installing Python packages globally. _(For general
non-Python tools or system libraries in a global Conda `base` environment, see
[Miniforge.md](Miniforge.md).)_

Keeping `uv` and its cache in your home folder works well on DSI:

- **Persistent everywhere:** Your home folder (`/home/<YOUR_CNETID>`) is visible from every login
  node and compute node, so `uv` and its managed Python versions stay available across interactive
  sessions and Slurm batch jobs.
- **Plenty of room:** Your home folder has a **50 GB** quota, which is more than enough for `uv`,
  Python interpreters, and package caches (keep large datasets in
  `/net/spaces/mduchin/dnd_shared`, not in `~`).
- **Reproducible projects:** Each project tracks its exact dependencies in `pyproject.toml` and
  `uv.lock`, so collaborators can recreate the same environment with one command.

See
[DSI environment management](https://cluster-policy.ds.uchicago.edu/using-the-cluster/environments/)
for cluster-level background.

---

## 1. Install `uv` in your home folder

Start a short interactive session on a `DDRI` compute node before installing tools or Python
versions so you stay under DSI's login-node limits. Sign in with `ssh hpc` (or `ssh hpc-fe01`),
then request a compute node:

```bash
srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=01:00:00 bash -l
```

Wait until a compute-node prompt appears (such as `q001` or `g010`), move into your home folder,
and run the official installer:

```bash
cd ~
curl -LsSf https://astral.sh/uv/install.sh | sh
```

This installs `uv` into `~/.local/bin` and updates your shell startup files so `uv` is on your
`PATH`. Reload your Bash configuration and verify the install:

```bash
source ~/.bashrc
uv --version
```

Next, add one line to `~/.bashrc` so `uv` copies packages cleanly across filesystems instead of
printing hardlink warnings when working inside `/net/spaces`:

```bash
echo 'export UV_LINK_MODE=copy' >> ~/.bashrc
source ~/.bashrc
```

---

## 2. Install Python with `uv`

Ask `uv` to install a managed Python version (for example, Python 3.12):

```bash
uv python install 3.12
```

`uv` stores managed Python installations in `~/.local/share/uv/python`. Whenever a project needs a
different Python version, `uv` downloads and manages it automatically.

---

## 3. Start a project and manage packages

Installing large scientific packages (such as PyTorch, NumPy, or GeoPandas) can exceed DSI's
login-node CPU and memory limits, so run package installs inside a short interactive compute
session rather than on a login node:

```bash
srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=01:00:00 bash -l
```

### Creating a new project

Move into your personal folder under `Collaborators/`, `Lab_Members/`, or `MSCAPP/` in the shared
lab directory (see [HPC_folder_structure.md](HPC_folder_structure.md)) and initialize a project:

```bash
cd /net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>
mkdir my_project && cd my_project
uv init
```

Add packages to the project with `uv add`:

```bash
uv add numpy pandas
```

`uv add` automatically creates a `.venv` virtual environment for the project, installs the
packages, and records them in `pyproject.toml` and `uv.lock`.

Run scripts inside that project environment with `uv run` (you do not need to manually activate
the virtual environment):

```bash
uv run python main.py
```

### Working with an existing project

If you clone a repository that already contains `pyproject.toml` and `uv.lock`, enter the folder
and run:

```bash
uv sync
```

This creates the local `.venv` matching the exact locked versions. When you finish installing
packages in your interactive session, type `exit` to release the compute node.

---

## 4. Using `uv` in Slurm batch scripts

Inside a `uv` project, run `uv sync` once beforehand (on an interactive node) so `.venv` is ready,
then call `uv run --no-sync` in your Slurm script:

```bash
uv run --no-sync python my_script.py --arg1="$1"
```

Passing `--no-sync` tells `uv` to use the existing `.venv` without trying to update it, which
prevents multiple Slurm jobs launched at the same time from modifying `.venv` concurrently.

For a standalone script outside a project folder that only uses Python's standard library (with no
`pyproject.toml`), call `uv run python` directly:

```bash
uv run python ex4_cli_example.py --arg1="Hello" --arg2="World"
```

You can see this pattern in
[ex4_example_python_run_script_with_arguments.sh](https://github.com/peterrrock2/getting-started-on-the-hpc/blob/main/Slurm_examples/ex4_example_python_run_script_with_arguments.sh).

---

## 5. Keeping within your 50 GB home quota

Your home directory has a strict 50 GB limit, so keep these habits in mind:

- Keep datasets, simulation outputs, and project folders in `/net/spaces/mduchin/dnd_shared`,
  **not** in `~`.
- Check how much space `uv` and your home folder are using:

  ```bash
  du -sh ~/.cache/uv ~/.local/share/uv ~/*
  ```

- If `uv`'s package cache grows large over time, clear unused cached files safely with:

  ```bash
  uv cache clean
  ```
