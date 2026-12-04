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

## Step 1: Request a compute node

Keep this terminal window open for your entire session since it holds your Slurm allocation. If
you only need a command-line terminal on a compute node, you can stop after Step 1.

1. On your **local machine**, open Terminal (Mac/Linux) or PowerShell (Windows) and sign in to the
   lab directory:

   ```bash
   ssh hpc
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

4. Create or enter your personal working folder so your files stay organized separately from other
   lab members:

   ```bash
   mkdir -p "$USER/work" && cd "$USER/work"
   pwd
   ```

You now have a live Bash shell on a compute node. If you installed [`uv`](Python_with_uv.md), you
can run `uv run python ...` directly from your project folder here.

---

## Step 2: Connect VS Code (Remote-SSH) to your compute node

This setup lets you open, edit, and run files directly on your allocated compute node from VS Code
on your local machine without manually uploading files or opening a second tunnel terminal.
Because [SSH_shortcuts.md](SSH_shortcuts.md) configures `ProxyJump hpc-transfer` for `q001`,
`g010`, and other DSI compute nodes, VS Code routes the connection through `login.ds.uchicago.edu`
automatically.

1. Keep your terminal window from Step 1 running so your Slurm allocation stays active.
2. In VS Code on your local machine, install Microsoft's **Remote - SSH** extension (from the
   Extensions sidebar).
3. Open the Command Palette (**Ctrl + Shift + P** on Windows/Linux, **Command + Shift + P** on
   Mac, or press **F1**).
4. Type and select **Remote-SSH: Connect to Host…**, then choose **`q001`** or **`g010`** to match
   the `hostname` printed in Step 1. If Slurm assigned a different node (for example, `g003`),
   type that hostname directly and press **Enter**; the wildcard `ProxyJump` block handles it
   automatically.
5. On your first connection to a node, VS Code may prompt you to confirm the platform (**Linux**)
   and trust the node's host key.
6. Once connected, choose **File → Open Folder…** and paste the full path from `pwd` in Step 1
   (for example, `/net/spaces/mduchin/dnd_shared/<YOUR_CNETID>/work`).

Any file you edit and save in that VS Code window is saved directly on the cluster. You can also
open VS Code's integrated terminal (**Ctrl + \`**) to run `uv run python ...` directly on the
compute node (and select your project's `.venv` under **Python: Select Interpreter** so VS Code
uses the same environment). See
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
window, sign back in with `ssh hpc` and cancel the session using `scancel JOBID` with the Job ID
you wrote down.)_
