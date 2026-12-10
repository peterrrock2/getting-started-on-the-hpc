# Moving Files to and from the Cluster

There are two main ways to transfer files between your local machine and the DSI cluster:

1. **In the terminal** using `sftp`, `scp`, or `rsync` (fast command-line transfers once your SSH
   shortcuts are set up).
2. **With a graphical app** like **FileZilla** (drag-and-drop between two panels, no terminal
   commands required).

> **Important:** Run all terminal transfer commands (`sftp`, `scp`, `rsync`) from your **local
> machine** (not inside an SSH session on the cluster) and use **`hpc-transfer`** rather than
> `hpc` because `hpc` runs a remote shell command on login that interferes with file transfers.
>
> On Windows, PowerShell can run `sftp` and `scp` once the OpenSSH Client is installed. For
> `rsync`, follow the WSL instructions below. If you are off campus, make sure **UChicago cVPN**
> is connected first.

Before you start, keep your SSH window open on the login node and run `pwd` and `ls` in your
cluster folder so you can copy the exact remote path and filenames (for example,
`/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job`, where `<GROUP>` is
`Collaborators`, `Lab_Members`, or `MSCAPP`, and `slurm-12345.out`).

---

## Option 1: Using the terminal

### SFTP (interactive uploads and downloads)

Open a **second Terminal or PowerShell window on your local machine** and connect with `sftp`:

```bash
sftp hpc-transfer
```

You will see an `sftp>` prompt. Inside SFTP:

- Normal commands (`pwd`, `cd`, `ls`) operate on the **cluster**.
- Commands starting with `l` (`lpwd`, `lcd`, `lls`) operate on your **local machine**.

#### Download a file from the cluster to your local machine (`get`)

```text
sftp> lpwd
sftp> cd /net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/first-job
sftp> ls
sftp> get slurm-12345.out
sftp> quit
```

After `quit`, run `ls` in your local terminal. You will see `slurm-12345.out` in the local folder
shown by `lpwd`, ready to open on your local machine.

#### Upload a file or folder from your local machine to the cluster (`put`)

```text
sftp> lcd /path/to/local/folder
sftp> cd /net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/first-job
sftp> put my_script.sh
sftp> put -r Slurm_examples
sftp> quit
```

The `-r` flag copies an entire folder and everything inside it. Note that `get` and `put` will
overwrite a file with the same name at the destination.

### Quick one-line copies (`scp`)

If you already know both paths, `scp` copies a file in a single command (still run from your
**local machine**). Replace the folder placeholders and example paths with your own:

```bash
# Download one file from cluster to your current local folder (.)
scp "hpc-transfer:/net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/first-job/slurm-12345.out" .

# Upload a whole folder from your local machine to the cluster
scp -r Slurm_examples "hpc-transfer:/net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/first-job/"
```

### Large or resumable transfers (`rsync`)

When transferring many files or large datasets, `rsync` is better than `sftp` or `scp` because it
only sends changes and can **resume where it left off** if your connection drops. On Mac and Linux
it runs directly in Terminal; on Windows, run it in a WSL shell with `rsync` installed and your
SSH key and `hpc-transfer` shortcut configured in WSL's `~/.ssh`:

```bash
# Upload the contents of a local folder to the cluster
rsync -avzP /path/to/local/folder/ "hpc-transfer:/net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/target_folder/"

# Download the contents of a cluster folder to your local machine
rsync -avzP "hpc-transfer:/net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/target_folder/" /path/to/local/folder/
```

What the flags mean:

- `-a`: archive mode (copies folders recursively and preserves permissions and timestamps)
- `-v`: verbose (shows which files are being copied)
- `-z`: compresses data during transfer
- `-P`: shows progress and keeps partial files so you can rerun the same command to resume after
  an interruption

_(Pay attention to trailing slashes `/` on folder paths: a trailing slash copies the **contents**
of the folder rather than creating an extra nested folder.)_

For more examples, see
[DSI's rsync & scp guide](https://cluster-policy.ds.uchicago.edu/advanced-topics/rsync-scp/).

---

## Option 2: Using FileZilla (graphical drag-and-drop)

**FileZilla Client** is a free desktop app that uses SFTP under the hood and lets you drag and
drop files between your local machine and the cluster.

1. Download and install **FileZilla Client** (not Server) from the
   [FileZilla website](https://filezilla-project.org/download.php?type=client).
2. Open FileZilla. You will see a window split into a local side (left) and a remote side (right):

   ![FileZilla Main Window](./images/Filezilla_blank.png)

3. Open **File → Site Manager → New site** (name it `UChicago DSI`) and enter:
   - **Protocol:** `SFTP - SSH File Transfer Protocol`
   - **Host:** `login.ds.uchicago.edu` _(or `fe01.ds.uchicago.edu` if the load balancer is
     offline)_
   - **Port:** `22`
   - **Logon Type:** `Interactive`
   - **User:** your UChicago CNetID

   Using **`Interactive`** avoids saving your CNet password to disk: on macOS and Linux it
   automatically uses your SSH key if loaded in `ssh-agent`, and on Windows (or whenever no key is
   loaded) it prompts cleanly for your CNet password. _(If you prefer key-based login in FileZilla
   on Windows without entering a password, add your key under **Edit → Settings → Connection →
   SFTP → Add key file…**, which converts `~/.ssh/id_ed25519` into a local `.ppk` copy.)_

4. Click **Connect**. If prompted about an unknown host key on your first connection, click **OK**
   to trust `login.ds.uchicago.edu`.
5. Once connected:
   - The **left pane** is your **local machine**.
   - The **right pane** is the **DSI cluster**.
   - Paste your cluster folder path (for example,
     `/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job`) into the **Remote site**
     box on the right and press **Enter**.
   - **Drag and drop** files from right to left to download, or from left to right to upload.

_(Tip: If you already have [VS Code connected to a compute node](Linking_VSCode_to_DSI.md), you
can also drag and drop smaller project files directly into VS Code's Explorer sidebar to upload,
or right-click a remote file and choose **Download…**.)_

For more help configuring SSH keys in FileZilla, see
[FileZilla SSH private key setup](https://filezillapro.com/docs/v3/basic-usage-instructions/ssh-private-keys-for-sftp/).
