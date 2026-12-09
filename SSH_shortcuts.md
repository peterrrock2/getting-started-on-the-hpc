# Save the Lab's SSH Shortcuts

Instead of typing `ssh YOUR_CNETID@login.ds.uchicago.edu` every time, you can save short nicknames
in an SSH config file on your computer.

This guide sets up shortcuts for the DSI login service (`login.ds.uchicago.edu`) and for jumping
directly to compute nodes in VS Code:

- **`hpc`:** Your everyday interactive login. It drops you straight into the lab's shared project
  folder (`/net/spaces/mduchin/dnd_shared`).
- **`hpc-fe01`, `hpc-fe02`, `hpc-fe03`:** Fallback interactive logins that connect directly to an
  individual login node if the `login.ds.uchicago.edu` load balancer is offline.
- **`hpc-transfer` (and `hpc-fe01-transfer`..`hpc-fe03-transfer`):** Plain connections without the
  automatic `cd` command. Use `hpc-transfer` for file transfers (`sftp`, `scp`, `rsync`),
  `ProxyJump` connections, or when you need a login in your home directory (or `hpc-fe01-transfer`
  if the load balancer is offline).
- **`q001` and `g010` (plus a catch-all for other DSI nodes):** Compute-node shortcuts that hop
  through `hpc-transfer` automatically via `ProxyJump` so VS Code can connect straight to your
  active Slurm node without opening a separate tunnel window.

---

## 1. Open your local SSH config file

Run this **on your local machine** (not on the cluster):

- **Mac or Linux:** Open a local **Terminal** and open `~/.ssh/config` in the `nano` text editor
  (or any text editor you like, such as VS Code):

  ```bash
  mkdir -p ~/.ssh
  nano ~/.ssh/config
  ```

  _(On a Mac, if you prefer a graphical editor, you can run
  `touch ~/.ssh/config && open -e ~/.ssh/config` to open it in TextEdit instead.)_

- **Windows:** Open a local **PowerShell** window and run these two commands to create the file
  (if it doesn't exist yet) and open it in Notepad:

  ```powershell
  if (!(Test-Path "$HOME\.ssh\config")) { New-Item "$HOME\.ssh\config" -ItemType File -Force }
  notepad "$HOME\.ssh\config"
  ```

---

## 2. Add the DSI shortcuts

Paste the following block into the file, replacing `YOUR_CNETID` with your actual UChicago CNetID.
If you already have entries in this file, add these **above** any `Host *` section, and make sure
you don't have duplicate `Host hpc` entries.

```ssh-config
Host hpc hpc-transfer
    HostName login.ds.uchicago.edu

# Sometimes the login load balancer is offline, so you can connect directly to a specific login
# node instead of the load balancer.
Host hpc-fe01 hpc-fe01-transfer
    HostName fe01.ds.uchicago.edu

Host hpc-fe02 hpc-fe02-transfer
    HostName fe02.ds.uchicago.edu

Host hpc-fe03 hpc-fe03-transfer
    HostName fe03.ds.uchicago.edu

Host hpc hpc-transfer hpc-fe?? hpc-fe??-transfer
    User YOUR_CNETID
    IdentityFile ~/.ssh/id_ed25519
    AddKeysToAgent yes
    ForwardAgent yes

Host hpc hpc-fe??
    RequestTTY yes
    RemoteCommand cd /net/spaces/mduchin/dnd_shared && exec bash -l

# Common DDRI compute nodes (clickable in VS Code Remote-SSH)
Host q001 g010
    ProxyJump hpc-transfer

# Catch-all for any other DSI compute node
Host q??? g??? o??? k??? l??? p??? sn*
    ProxyJump hpc-transfer
    User YOUR_CNETID
    IdentityFile ~/.ssh/id_ed25519
    AddKeysToAgent yes
    ForwardAgent yes
```

`ForwardAgent yes` lets tools like `git` on the cluster authenticate with GitHub using the SSH key
loaded in your local SSH agent, without copying your private key onto the cluster.

_(Note: On macOS, you can also add `UseKeychain yes` under
`Host hpc hpc-transfer hpc-fe?? hpc-fe??-transfer` and the compute-node wildcard block if you want
macOS to automatically unlock your key from Keychain.)_

Save and close the file:

- In **nano**: press **Ctrl + O**, press **Enter** to confirm the filename, then press **Ctrl +
  X** to exit.
- In **Notepad** or **TextEdit**: press **Ctrl + S** (or **Command + S**) and close the window.

---

## 3. Test your shortcut

In a **local** Terminal or PowerShell window, run:

```bash
ssh hpc   # or ssh hpc-fe01 if the load balancer is offline
```

Once you are signed in, verify where you are:

```bash
whoami
hostname
pwd
```

You should see your CNetID, a login node name (such as `fe01`, `fe02`, or `fe03`), and
`/net/spaces/mduchin/dnd_shared`.

- If you get a `Permission denied` or `No such file or directory` error when trying to enter
  `/net/spaces/mduchin/dnd_shared`, try `ssh hpc-transfer` instead (which opens your home
  directory) and check with your mentor that your CNetID has been added to the lab's project
  space.
- If you are off campus and the connection times out, make sure **UChicago cVPN**
  (`cvpn.uchicago.edu`) is connected.

You are ready for the next step: [Set up Python with `uv`](Python_with_uv.md),
[run your first Slurm job](Slurm.md), or
[connect VS Code to an interactive DDRI session](Linking_VSCode_to_DSI.md).
