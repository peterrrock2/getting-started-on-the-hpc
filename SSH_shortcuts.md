# Save the Lab's SSH Shortcuts

Instead of typing `ssh YOUR_CNETID@login.ds.uchicago.edu` every time, you can save short nicknames
in an SSH config file on your computer.

This guide sets up shortcuts for the DSI login service (`login.ds.uchicago.edu`) and for jumping
directly to compute nodes in VS Code:

- **`hpc`:** Your everyday interactive login. It drops you straight into the lab's shared project
  folder (`/net/spaces/mduchin/dnd_shared`).
- **`hpc-fe01`, `hpc-fe02`, `hpc-fe03`:** Fallback interactive logins that connect directly to an
  individual login node if the `login.ds.uchicago.edu` load balancer is offline.
- **`hpc-transfer` (and `hpc-transfer-fe01`..`hpc-transfer-fe03`):** Plain connections without the
  automatic `cd` command. Use `hpc-transfer` for file transfers (`sftp`, `scp`, `rsync`),
  `ProxyJump` connections, or when you need a login in your home directory (or `hpc-transfer-fe01`
  if the load balancer is offline).
- **Compute-node wildcards (`<NODE>` and `<NODE>-fe01`..`03`):** Automatically hop through
  `hpc-transfer` (or directly through `fe01`..`fe03` on Mac/Linux if the load balancer is offline;
  match the `fe0?` node you signed in with) so VS Code can connect straight to any active Slurm
  node without opening a separate tunnel window.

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

- **Windows:** Open a local **PowerShell** window and run these commands to create the file (if it
  doesn't exist yet) and open it in Notepad:

  ```powershell
  $configPath = "$HOME\.ssh\config"
  if (!(Test-Path -LiteralPath $configPath)) {
      New-Item -Path $configPath -ItemType File -Force
  }
  notepad $configPath
  ```

---

## 2. Add the DSI shortcuts

Paste the following block into the file, replacing `YOUR_CNETID` (once, at the bottom) with your
actual UChicago CNetID. If you already have entries in this file, add these **above** any `Host *`
section, and make sure you don't have duplicate `Host hpc` entries.

```ssh-config
Host hpc hpc-transfer
    HostName login.ds.uchicago.edu

# Direct login-node fallbacks when the login.ds.uchicago.edu load balancer is offline
Host hpc-fe01 hpc-transfer-fe01
    HostName fe01.ds.uchicago.edu

Host hpc-fe02 hpc-transfer-fe02
    HostName fe02.ds.uchicago.edu

Host hpc-fe03 hpc-transfer-fe03
    HostName fe03.ds.uchicago.edu

Host hpc hpc-fe0?
    RequestTTY yes
    RemoteCommand cd /net/spaces/mduchin/dnd_shared && exec bash -l

# Any DSI compute node via a specific login node (e.g., g002-fe01, q001-fe02; Mac/Linux only)
Host q???-fe0? g???-fe0? o???-fe0? k???-fe0? l???-fe0? p???-fe0? sn*-fe0?
    ProxyCommand sh -c 'fe="${1##*-}"; node="${1%%-"$fe"}"; exec ssh -W "${node}:%p" "%r@${fe}.ds.uchicago.edu"' _ %h

# Any DSI compute node via the load balancer (e.g., q001, g010, g002)
Host q??? g??? o??? k??? l??? p??? sn* !*-fe0?
    ProxyJump hpc-transfer

# Shared settings for all DSI hosts above
Host hpc hpc-transfer hpc-fe0? hpc-transfer-fe0? *.ds.uchicago.edu q??? g??? o??? k??? l??? p??? sn* q???-fe0? g???-fe0? o???-fe0? k???-fe0? l???-fe0? p???-fe0? sn*-fe0?
    User YOUR_CNETID
    IdentityFile ~/.ssh/id_ed25519
    AddKeysToAgent yes
    ForwardAgent yes
```

`ForwardAgent yes` lets tools like `git` on the cluster authenticate with GitHub using the SSH key
loaded in your local SSH agent, without copying your private key onto the cluster.

_(Note: On macOS, you can also add `UseKeychain yes` to the shared settings block at the bottom if
you want macOS to automatically unlock your key from Keychain. On Windows, native OpenSSH does not
include `sh`, so if the load balancer is offline, temporarily change `HostName
login.ds.uchicago.edu` to `HostName fe01.ds.uchicago.edu` under `Host hpc hpc-transfer` instead of
using the `-fe0?` compute-node suffix.)_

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
