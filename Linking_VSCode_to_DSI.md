# Connecting VS Code to an Interactive DDRI Session

Sometimes you want to work **live** on a compute node instead of submitting a background batch
job, such as when editing scripts directly in **VS Code**, testing code interactively, or
debugging a problem.

To do this on DSI, you request an **interactive session** through Slurm on the `DDRI` partition.
Make sure you have already set up the [lab SSH shortcuts](SSH_shortcuts.md), and if you are off
campus, make sure **UChicago cVPN** is connected.

> **Be considerate with interactive sessions:** On `--partition=DDRI`, the lab owns the node so
> you do not need a `--qos` flag, though you should still **exit your session as soon as you
> finish** so the resources are free for labmates. If you run an interactive session on the shared
> `--partition=general` queue instead, add `--qos=interactive` (limited to **1 active session**
> for up to **4 hours**, 32 CPUs, 256 GB RAM, and 2 GPUs). See
> [DSI interactive sessions](https://cluster-policy.ds.uchicago.edu/using-the-cluster/interactive-sessions/).

---

## Before you start: VS Code extensions

VS Code separates extensions into two places when working over SSH: extensions that manage the
connection install **locally** on your machine whereas language extensions install **on the
cluster** (inside `~/.vscode-server/extensions/`, so you only need to install them once and they
stay available across future sessions on any compute node).

| Extension        | Publisher / ID                            | Where it installs              | Why you need it                                                                                                   |
| ---------------- | ----------------------------------------- | ------------------------------ | ----------------------------------------------------------------------------------------------------------------- |
| **Remote - SSH** | Microsoft (`ms-vscode-remote.remote-ssh`) | **Local machine** (required)   | Connects VS Code to `q001`, `g010`, and other DSI nodes over SSH. Also installs the **Remote Explorer** sidebar.  |
| **Python**       | Microsoft (`ms-python.python`)            | **Remote (SSH)** (recommended) | Syntax highlighting, running and debugging `.py` files, and selecting your project's `.venv` interpreter.         |
| **Pylance**      | Microsoft (`ms-python.vscode-pylance`)    | **Remote (SSH)** (recommended) | Autocomplete, type checking, and jump-to-definition for Python (usually installed automatically with **Python**). |
| **Ruff**         | Astral (`charliermarsh.ruff`)             | **Remote (SSH)** (recommended) | Fast Python linting and formatting that pairs cleanly with [`uv`](Python_with_uv.md).                             |

To install **Remote - SSH** locally before connecting:

1. Open VS Code on your local machine and click the **Extensions** icon in the left sidebar (or
   press **Ctrl + Shift + X** on Windows/Linux, **Command + Shift + X** on Mac).
2. Search for `Remote - SSH` (by **Microsoft**) and click **Install**.

![Install Remote - SSH in VS Code](./images/VSCode_install_remote_ssh.png)

---

## Step 1: Request a compute node

Keep this terminal window open for your entire session since it holds your Slurm allocation. If
you only need a command-line terminal on a compute node, you can stop after Step 1.

1. On your **local machine**, open Terminal (Mac/Linux) or PowerShell (Windows) and sign in to the
   lab directory:

   ```bash
   ssh hpc   # or ssh hpc-fe01 if the load balancer is offline
   ```

2. At the login-node prompt, request an interactive compute node on the `DDRI` partition:

   ```bash
   srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=04:00:00 bash -l
   ```

   This asks Slurm for **2 CPUs** and **8 GB of RAM** for up to **4 hours**. _(If your code needs
   more memory or CPUs, you can adjust `--mem` or `--cpus-per-task`. If it needs a GPU, add
   `--gres=gpu:1`.)_

   If Slurm says the job is queued, leave the window open and wait until a new prompt appears.

3. Once you are on the compute node, run these three commands:

   ```bash
   hostname
   echo "$SLURM_JOB_ID"
   pwd
   ```

   **Write down the `hostname`** (for example, `q001` or `g010`; always use the actual node name
   printed for your session) and your **Job ID**. Your `pwd` should be
   `/net/spaces/mduchin/dnd_shared`.

4. Move into your personal directory under `Collaborators/`, `Lab_Members/`, or `MSCAPP/` (see
   [HPC_folder_structure.md](HPC_folder_structure.md)) and create or enter a working subfolder,
   replacing `<GROUP>` and `<YOUR_FOLDER>` with your actual folder names:

   ```bash
   mkdir -p "<GROUP>/<YOUR_FOLDER>/work" && cd "<GROUP>/<YOUR_FOLDER>/work"
   pwd
   ```

You now have a live Bash shell on a compute node. If you installed [`uv`](Python_with_uv.md), you
can run `uv run python ...` directly from your project folder here.

---

## Step 2: Connect VS Code (Remote-SSH) to your compute node

This setup lets you open, edit, and run files directly on your allocated compute node from VS Code
on your local machine without manually uploading files or opening a second tunnel terminal. VS Code
routes the connection through `login.ds.uchicago.edu` (or directly through `fe01`..`fe03` with the
`-fe0?` suffix on Mac/Linux) automatically using the wildcard compute-node blocks in
[SSH_shortcuts.md](SSH_shortcuts.md).

1. Keep your terminal window from Step 1 running so your Slurm allocation stays active.
2. In VS Code on your local machine, click the **`><`** (**Open a Remote Window**) button in the
   very **bottom-left corner** of the window (or press **Ctrl + Shift + P** / **Command + Shift +
   P**) and choose **Connect to Host…** (or **Remote-SSH: Connect to Host…**).

   ![Click >< in the bottom-left corner and choose Connect to Host...](./images/VSCode_open_remote_window.png)

3. Type the exact `hostname` from Step 1 (for example, `q001`, `g010`, or `g002`) and press
   **Enter**.

   - If the `login.ds.uchicago.edu` load balancer is offline on Mac/Linux, append the same login
     node you signed in with: `<NODE>-fe0?` (for example, `g002-fe01` if you ran `ssh hpc-fe01`,
     or `q001-fe02` if you ran `ssh hpc-fe02`).
   - Wildcard host patterns do not appear automatically in the **Remote Explorer** sidebar list;
     that is normal, and typing the node name in **Connect to Host…** still matches them.

   ![Type your assigned compute node name in Connect to Host...](./images/VSCode_connect_to_host.png)

4. Watch the prompt bar at the top of VS Code as it connects: you will be asked to **enter your
   SSH key passphrase (or CNet password)**, and on your first connection to a node you may also
   need to **confirm the platform (`Linux`)** and **click Continue or type `yes` to add the node's
   SSH fingerprint**.
5. Once connected, check the bottom-left corner of VS Code: it should show **`SSH: q001`** (or
   your assigned node name). Choose **File → Open Folder…** and paste the full path from `pwd` in
   Step 1 (for example, `/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/work`).

   ![Connected VS Code window with cluster folder open](./images/VSCode_connected_folder.png)

6. **First time only (install remote Python extensions):** While connected to the compute node,
   open the **Extensions** sidebar (**Ctrl + Shift + X** / **Command + Shift + X**), search for
   **Python** (Microsoft) and **Ruff** (Astral), and click **Install** (if you already have the
   extension installed locally, the button will say **Install in SSH: q001** instead). **Pylance**
   installs automatically alongside **Python**.

   ![Install Python and Ruff extensions on the remote node](./images/VSCode_remote_extensions.png)

Any file you edit and save in that VS Code window is saved directly on the cluster. You can open
VS Code's integrated terminal (**Ctrl + \`**) to run `uv run python ...` directly on the compute
node, and use the Command Palette (**Python: Select Interpreter**) to point VS Code at your
project's `.venv` interpreter. See
[VS Code Remote-SSH docs](https://code.visualstudio.com/docs/remote/ssh) for more tips.

---

## Step 3: Finish your session

When you are done working, clean up in this order so you don't leave idle resources reserved:

1. **Save your work** in VS Code.
2. Close the remote VS Code window.
3. In your terminal window (the compute-node shell from Step 1), type `exit` to release your Slurm
   allocation and return to the login node.
4. Back at the login-node prompt, run `squeue -u "$USER"` to confirm no interactive job is still
   running.

_(If your local machine went to sleep or your SSH connection dropped and you lost the terminal
window, sign back in with `ssh hpc` (or `ssh hpc-fe01`) and cancel the session using
`scancel JOBID` with the Job ID you wrote down.)_
