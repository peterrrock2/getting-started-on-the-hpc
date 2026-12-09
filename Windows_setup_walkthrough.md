# Setup Walkthrough (Windows)

This end-to-end walkthrough is written for **Windows** users setting up the UChicago DSI cluster
for the first time. It takes you from a fresh PowerShell window all the way through configuring
SSH, installing `uv` and Miniforge (`mamba`), attaching VS Code to an interactive `DDRI` compute
node, and running Example 1 from the Slurm worked examples.

Each stage includes a short **Checkpoint** so you can verify that step before moving on, and links
to the dedicated guides whenever you want extra details.

---

## Before you start

- Confirm your DSI cluster account and lab access are active (check with me if you have not heard
  back yet).
- If you are **off campus**, download and install the **Cisco Secure Client (AnyConnect)** by
  signing in at [https://cvpn.uchicago.edu](https://cvpn.uchicago.edu) with your CNetID and 2FA
  (for OS-specific instructions, search `cVPN` on the
  [UChicago IT Services portal](https://uchicago.service-now.com/it)). Then open the Cisco client
  and connect to `cvpn.uchicago.edu` before running any SSH command. (If the browser sign-in page
  stalls in Brave, disable Brave Shields for `cvpn.uchicago.edu` or use Edge/Chrome.)

---

## 1. Set up SSH keys and lab shortcuts on Windows

Open **PowerShell** (press the **Windows** key, search for `PowerShell`, and press **Enter**), then
follow [SSH on Windows](SSH_on_Windows.md) to:

1. Verify OpenSSH is available (`ssh -V`). If you already have an `ed25519` SSH key pair
   (`$HOME\.ssh\id_ed25519` and `$HOME\.ssh\id_ed25519.pub`, for example from GitHub or another
   server), reuse that key and skip to step 2. Otherwise, generate a new one
   (`ssh-keygen -t ed25519 -C "your_cnetid@uchicago.edu"`).
2. Enable the Windows SSH agent (optional, requires an Administrator PowerShell window once) and
   add your key from a regular PowerShell window so Windows remembers your passphrase:

   ```powershell
   ssh-add "$HOME\.ssh\id_ed25519"
   ```

3. Print and copy your public key (`Get-Content "$HOME\.ssh\id_ed25519.pub"`), sign in once with
   `ssh YOUR_CNETID@login.ds.uchicago.edu`, append it to `~/.ssh/authorized_keys` with
   `chmod 700 ~/.ssh` and `chmod 600 ~/.ssh/authorized_keys`, and `exit`.
4. Save the lab's SSH aliases (`hpc`, `hpc-transfer`, `q001`, `g010`, and the compute-node wildcard
   block) in `$HOME\.ssh\config` by following [Save the lab's SSH shortcuts](SSH_shortcuts.md). You
   can create and open the file in Notepad from PowerShell:

   ```powershell
   if (!(Test-Path "$HOME\.ssh\config")) { New-Item "$HOME\.ssh\config" -ItemType File -Force }
   notepad "$HOME\.ssh\config"
   ```

**Checkpoint:** In PowerShell on your local machine, run:

```powershell
ssh hpc
```

You should sign in without being asked for your CNet password, and running `pwd` should print
`/net/spaces/mduchin/dnd_shared`.

---

## 2. Install `uv` and Miniforge (`mamba`)

Stay signed in to the login node (`ssh hpc`) and install both tools into your cluster home
directory:

1. **Install `uv` for per-project Python environments:** Follow
   [Managing Python environments with `uv`](Python_with_uv.md) to install `uv` into `~/.local/bin`,
   add `export UV_LINK_MODE=copy` to `~/.bashrc`, and install a default Python version
   (`uv python install 3.12`).
2. **Install Miniforge for global CLI and non-Python tools:** Follow
   [Installing Miniforge](Miniforge.md) to install Miniforge into `~/miniforge3` so you have a
   global `base` Conda environment managed with `mamba install`.

Disconnect and reconnect so your updated `~/.bashrc` loads cleanly:

```bash
exit
```

Then run `ssh hpc` again from PowerShell.

**Checkpoint:** On the login node, verify both tools are ready:

```bash
uv --version
mamba --version
```

Both commands should print version numbers, and your prompt should show `(base)`.

---

## 3. Put `Slurm_examples` in your lab folder

Keep project files and job outputs inside `/net/spaces/mduchin/dnd_shared` rather than your 50 GB
home directory (see [HPC folder structure and quotas](HPC_folder_structure.md)).

1. On the cluster (`ssh hpc`), create a practice directory inside your personal folder under
   `Collaborators/`, `Lab_Members/`, or `MSCAPP/` (replace `<GROUP>` and `<YOUR_FOLDER>` with your
   actual folder names):

   ```bash
   mkdir -p "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job"
   ```

2. Copy `Slurm_examples/` from this repository into that `first-job` directory. From a **local
   PowerShell** window (after downloading and extracting the repository ZIP on your local machine),
   you can upload the folder in one command via `hpc-transfer`:

   ```powershell
   scp -r "$HOME\Downloads\getting-started-on-the-hpc-main\Slurm_examples" "hpc-transfer:/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job/"
   ```

   _(Alternatively, use FileZilla as shown in
   [Moving files to and from the cluster](Moving_files_to_and_from_the_cluster.md), or clone the
   repository on the cluster and copy `Slurm_examples/` over.)_

**Checkpoint:** On the cluster, confirm `ex1_simple_slurm.sh` is in place:

```bash
ls "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job/Slurm_examples"
```

You should see `ex1_simple_slurm.sh` along with the `ex2_*` through `ex5_*` files.

---

## 4. Attach VS Code on Windows to an interactive `DDRI` node

First, make sure **Remote - SSH** (Microsoft) is installed in VS Code on your local machine: open
VS Code, open the **Extensions** sidebar (**Ctrl + Shift + X**), search for `Remote - SSH`, and
click **Install**.

![Install Remote - SSH in VS Code](./images/VSCode_install_remote_ssh.png)

_(See [Connecting VS Code to an interactive DDRI session](Linking_VSCode_to_DSI.md) for the full
extension reference and troubleshooting tips.)_

1. In your `ssh hpc` PowerShell window (keep this window open for the entire session), request a
   compute node on the lab's `DDRI` partition:

   ```bash
   srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=04:00:00 bash -l
   ```

2. Once the compute-node prompt appears, print and write down the node name and Job ID:

   ```bash
   hostname
   echo "$SLURM_JOB_ID"
   ```

3. In VS Code on your local machine, click the **Remote Explorer** icon in the left sidebar. Under
   **SSH**, you should see **`q001`** and **`g010`**. Hover over the node matching `hostname` and
   click the arrow icon (**Connect in Current Window** or **Connect in New Window**).

   ![Select q001 or g010 in Remote Explorer](./images/VSCode_remote_explorer.png)

   _(If Slurm assigned a different node, press **Ctrl + Shift + P**, choose **Remote-SSH: Connect
   to Host…**, and type that node name.)_

4. On your first connection to a node, confirm **Linux** if prompted and trust the node's host key.
   Once connected, check that the bottom-left corner shows **`SSH: q001`** (or your assigned node),
   then choose **File → Open Folder…** and paste:

   ```text
   /net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job/Slurm_examples
   ```

   ![Connected VS Code window with cluster folder open](./images/VSCode_connected_folder.png)

5. **First time only (install remote Python extensions):** Open the **Extensions** sidebar
   (**Ctrl + Shift + X**) in that remote VS Code window, search for **Python** (Microsoft) and
   **Ruff** (Astral), and click **Install** (or **Install in SSH: q001** if already installed
   locally). **Pylance** installs automatically alongside **Python**.

   ![Install Python and Ruff extensions on the remote node](./images/VSCode_remote_extensions.png)

**Checkpoint:** The bottom-left corner of VS Code reads `SSH: q001` (or your assigned node), and
`ex1_simple_slurm.sh` appears in VS Code's Explorer sidebar.

---

## 5. Run Example 1 from VS Code

Now inspect, submit, and verify your first Slurm batch script directly inside VS Code:

1. Click `ex1_simple_slurm.sh` in the VS Code Explorer sidebar to read it. Notice the `#SBATCH`
   lines at the top: it requests `--partition=DDRI`, 1 CPU, 1 GB of RAM, and 5 minutes, and writes
   logs to `ex1-%j.out` and `ex1-%j.err` (where `%j` becomes the Slurm Job ID). _(Check the
   bottom-right status bar in VS Code to confirm line endings are **LF**, not **CRLF**, before
   editing any `.sh` script on Windows.)_
2. Open VS Code's integrated terminal (**Ctrl + \`**) and confirm you are inside `Slurm_examples`:

   ```bash
   pwd
   ```

3. Submit the job:

   ```bash
   sbatch ex1_simple_slurm.sh
   ```

   Write down the Job ID printed in `Submitted batch job JOBID`. _(If `sbatch` reports
   `DOS line breaks`, run `sed -i 's/\r$//' *.sh` and submit again.)_

4. Watch the queue and confirm the exit status (replace `JOBID` with your actual number):

   ```bash
   squeue -u "$USER"
   sacct -j JOBID --format=JobID,JobName,State,ExitCode,Elapsed
   ```

5. Once `sacct` reports `COMPLETED` with exit code `0:0`, click `ex1-JOBID.out` and `ex1-JOBID.err`
   in VS Code's Explorer sidebar (or read them with `cat ex1-JOBID.out ex1-JOBID.err`).

**Checkpoint:** `ex1-JOBID.out` contains the greeting message, `ex1-JOBID.err` contains the
demonstration `stderr` line, and `sacct` shows `State = COMPLETED` and `ExitCode = 0:0`.

---

## 6. Clean up your interactive session

When you finish, release the interactive compute node so it is available for others:

1. Save any edited files and close the remote VS Code window.
2. Switch back to the PowerShell window running your `srun` shell and type `exit`.
3. Back at the login node, run `squeue -u "$USER"` to confirm no interactive job is still running.

---

## Where to go next

- Work through Examples 2 through 5 (launcher scripts, Bash arguments, Python CLIs with `uv`, and
  self-chaining job-array waves) in [Slurm Worked Examples](Slurm_examples/README.md).
- Read [Running Jobs with Slurm](Slurm.md) for the `general` partition QoS tiers, queue limits, and
  full command reference.
- Check [Troubleshooting](Troubleshooting.md) if you run into `No route to host`, SSH key issues,
  VS Code errors, or quota warnings.
