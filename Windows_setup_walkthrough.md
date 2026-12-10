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

Open **PowerShell** (press the **Windows** key, search for `PowerShell`, and press **Enter**),
then follow [SSH on Windows](SSH_on_Windows.md) to:

1. Verify OpenSSH is available and check whether you already have an `ed25519` SSH key pair:

   ```powershell
   ssh -V
   Get-ChildItem -LiteralPath "$HOME\.ssh\id_ed25519", "$HOME\.ssh\id_ed25519.pub"
   ```

   If **both files** appear (for example, from GitHub or another server), reuse that key and skip
   to step 2. If PowerShell says both paths do not exist, generate a new one (press **Enter** for
   the default file location and enter a passphrase):

   ```powershell
   ssh-keygen -t ed25519 -C "your_cnetid@uchicago.edu"
   ```

2. To have Windows remember your key passphrase, enable the optional SSH agent once in
   **PowerShell as Administrator**:

   ```powershell
   Set-Service ssh-agent -StartupType Automatic
   Start-Service ssh-agent
   ```

   Close that window and add your key in your **regular PowerShell window**:

   ```powershell
   ssh-add "$HOME\.ssh\id_ed25519"
   ```

   If you cannot enable the service, skip the agent setup and enter your passphrase when SSH asks.

3. Copy your **public** key to your Windows clipboard:

   ```powershell
   Get-Content -LiteralPath "$HOME\.ssh\id_ed25519.pub" | Set-Clipboard
   ```

   To copy the key manually, run `Get-Content -LiteralPath "$HOME\.ssh\id_ed25519.pub"` and copy
   the entire line starting with `ssh-ed25519`.

4. Sign in to the cluster once with your CNet password, replacing `YOUR_CNETID` with your CNetID
   (type `yes` if asked to trust the server's fingerprint):

   ```powershell
   ssh YOUR_CNETID@login.ds.uchicago.edu
   ```

   _(If you get `No route to host` even though you are on campus or connected to cVPN, DSI's
   `login.ds.uchicago.edu` load balancer may be temporarily down; replace `login.ds.uchicago.edu`
   with `fe01.ds.uchicago.edu`, or `fe02`/`fe03`.)_

5. You are now typing into Bash on the DSI login node. Create `~/.ssh`, set its permissions, and
   open `authorized_keys` in `nano` (`-w` keeps the pasted key on one line):

   ```bash
   mkdir -p ~/.ssh
   chmod 700 ~/.ssh
   nano -w ~/.ssh/authorized_keys
   ```

   Inside `nano`:

   - If the file already has lines in it, use the arrow keys to move to a new blank line at the
     bottom so you do not overwrite any existing keys.
   - Right-click in the PowerShell window (or press **Ctrl + Shift + V**) to paste your public key
     onto a **single unbroken line**.
   - Save and exit `nano`: press **Ctrl + O**, press **Enter** to confirm the filename, then press
     **Ctrl + X** to close `nano`.

   Lock down the file permissions and sign out back to PowerShell:

   ```bash
   chmod 600 ~/.ssh/authorized_keys
   exit
   ```

6. Save the lab's SSH aliases (`hpc`, `hpc-transfer`, fallback login nodes, and the compute-node
   wildcards) in `$HOME\.ssh\config` by following
   [Save the lab's SSH shortcuts](SSH_shortcuts.md). You can create and open the file in Notepad
   from PowerShell:

   ```powershell
   $configPath = "$HOME\.ssh\config"
   if (!(Test-Path -LiteralPath $configPath)) {
       New-Item -Path $configPath -ItemType File -Force
   }
   notepad $configPath
   ```

   _(If the `login.ds.uchicago.edu` load balancer is down, temporarily change `HostName
login.ds.uchicago.edu` to `HostName fe01.ds.uchicago.edu` under `Host hpc hpc-transfer` so
   `ssh hpc`, `scp`, and VS Code Remote-SSH all work until it recovers; see
   [Troubleshooting](Troubleshooting.md).)_

**Checkpoint:** In PowerShell on your local machine, run:

```powershell
ssh hpc
```

You should sign in without being asked for your CNet password, and running `pwd` should print
`/net/spaces/mduchin/dnd_shared`. _(If `ssh hpc` returns `No route to host` because the load
balancer is down, run `ssh hpc-fe01` instead, or `hpc-fe02`/`hpc-fe03`.)_

---

## 2. Install `uv` and Miniforge (`mamba`)

You will use **`uv`** for isolated per-project Python environments and **Miniforge** (`mamba`) for
a global `base` Conda environment holding general CLI and non-Python tools. Both live in your
cluster home directory (`~`) so they stay available on every login and compute node.

Stay signed in to the login node (`ssh hpc` or `ssh hpc-fe01`) and run the steps below:

1. **Start a short compute-node session:** Grab a compute node on `DDRI` before installing
   anything so tool, Python, and Conda installs do not exceed login-node CPU and memory limits:

   ```bash
   srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=01:00:00 bash -l
   ```

   Wait until the prompt switches from `fe01`/`fe02`/`fe03` to a compute node (such as `q001` or
   `g010`).

2. **Install `uv` and Python 3.12** from your home directory (see
   [Managing Python environments with `uv`](Python_with_uv.md) for creating projects and using
   `uv` inside Slurm batch jobs):

   ```bash
   cd ~
   curl -LsSf https://astral.sh/uv/install.sh | sh
   echo 'export UV_LINK_MODE=copy' >> ~/.bashrc
   source ~/.bashrc
   uv python install 3.12
   ```

   Setting `UV_LINK_MODE=copy` tells `uv` to copy packages cleanly from your home directory onto
   `/net/spaces` without hardlink warnings.

3. **Download, install, and initialize Miniforge** in `~/miniforge3` (see
   [Installing Miniforge](Miniforge.md) for adding tools with `mamba install` and keeping within
   your 50 GB home quota):

   ```bash
   cd ~
   curl -fLO https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
   bash Miniforge3-Linux-x86_64.sh -b -p "$HOME/miniforge3"
   rm Miniforge3-Linux-x86_64.sh
   "$HOME/miniforge3/bin/conda" init bash
   ```

   `-b` installs without interactive prompts, and `-p "$HOME/miniforge3"` places Miniforge in your
   home directory.

4. **Exit the compute node and reconnect** so your updated `~/.bashrc` loads cleanly on a fresh
   login:

   ```bash
   exit   # leave the compute node
   exit   # disconnect from the login node
   ```

   Then run `ssh hpc` (or `ssh hpc-fe01`) again from PowerShell.

**Checkpoint:** On the login node, verify both tools and Python are ready:

```bash
uv --version
uv python list --only-installed
mamba --version
```

Both `uv` and `mamba` should print version numbers, `uv python list --only-installed` should show
Python 3.12, and your prompt should show `(base)`.

---

## 3. Put `Slurm_examples` in your lab folder

Keep project files and job outputs inside `/net/spaces/mduchin/dnd_shared` rather than your 50 GB
home directory (see [HPC folder structure and quotas](HPC_folder_structure.md)).

1. On the cluster (`ssh hpc` or `ssh hpc-fe01`), create and enter a practice directory inside your
   personal folder under `Collaborators/`, `Lab_Members/`, or `MSCAPP/` (replace `<GROUP>` and
   `<YOUR_FOLDER>` with your actual folder names):

   ```bash
   mkdir -p "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job"
   cd "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job"
   ```

2. Download just the `Slurm_examples/` folder directly onto the cluster (this also preserves Unix
   `LF` line endings automatically):

   ```bash
   curl -fsSL https://github.com/peterrrock2/getting-started-on-the-hpc/archive/refs/heads/main.tar.gz \
     | tar -xz --strip-components=1 "getting-started-on-the-hpc-main/Slurm_examples"
   ```

   _(Alternatively, you can download the repository on your local machine and upload
   `Slurm_examples/` with `scp` or FileZilla; see
   [Moving files to and from the cluster](Moving_files_to_and_from_the_cluster.md).)_

**Checkpoint:** On the cluster, confirm `ex1_simple_slurm.sh` is in place:

```bash
ls Slurm_examples
```

You should see `ex1_simple_slurm.sh` along with the `ex2_*` through `ex4_*` files.

---

## 4. Attach VS Code on Windows to an interactive `DDRI` node

First, make sure **Remote - SSH** (Microsoft) is installed in VS Code on your local machine: open
VS Code, open the **Extensions** sidebar (**Ctrl + Shift + X**), search for `Remote - SSH`, and
click **Install**.

![Install Remote - SSH in VS Code](./images/VSCode_install_remote_ssh.png)

_(See [Connecting VS Code to an interactive DDRI session](Linking_VSCode_to_DSI.md) for the full
extension reference and troubleshooting tips.)_

1. In your `ssh hpc` (or `ssh hpc-fe01`) PowerShell window (keep this window open for the entire
   session), request a compute node on the lab's `DDRI` partition:

   ```bash
   srun --pty --partition=DDRI --mem=8G --cpus-per-task=2 --time=04:00:00 bash -l
   ```

2. Once the compute-node prompt appears, print and write down the node name and Job ID:

   ```bash
   hostname
   echo "$SLURM_JOB_ID"
   ```

3. In VS Code on your local machine, click the **`><`** (**Open a Remote Window**) button in the
   very **bottom-left corner** (or press **Ctrl + Shift + P**) and choose **Connect to Host…**.

   ![Click >< in the bottom-left corner and choose Connect to Host...](./images/VSCode_open_remote_window.png)

4. Type the exact `hostname` from step 2 (for example, `q001`, `g010`, or `g002`) and press
   **Enter**. _(Wildcard host patterns do not show up automatically in the **Remote Explorer**
   sidebar, so **Connect to Host…** is the fastest way to reach any assigned node.)_

   ![Type your assigned compute node name in Connect to Host...](./images/VSCode_connect_to_host.png)

5. Watch the prompt bar at the top of VS Code as it connects: enter your **SSH key passphrase (or
   CNet password)** if prompted, and on your first connection to a node, confirm **Linux** and
   click **Continue** or type **`yes`** to add the node's SSH fingerprint. Once connected, check
   that the bottom-left corner shows **`SSH: q001`** (or your assigned node), then choose **File →
   Open Folder…** and paste:

   ```text
   /net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job/Slurm_examples
   ```

   ![Connected VS Code window with cluster folder open](./images/VSCode_connected_folder.png)

6. **First time only (install remote Python extensions):** Open the **Extensions** sidebar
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

5. Once `sacct` reports `COMPLETED` with exit code `0:0`, click `ex1-JOBID.out` and
   `ex1-JOBID.err` in VS Code's Explorer sidebar (or read them with
   `cat ex1-JOBID.out ex1-JOBID.err`).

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

- Work through Examples 2 through 4 (launcher scripts, Bash arguments, and Python CLIs with `uv`)
  in [Slurm Worked Examples](Slurm_examples/README.md).
- Read [Running Jobs with Slurm](Slurm.md) for the `general` partition QoS tiers, queue limits,
  and full command reference.
- Check [Troubleshooting](Troubleshooting.md) if you run into `No route to host`, SSH key issues,
  VS Code errors, or quota warnings.
