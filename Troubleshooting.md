# Troubleshooting Common DSI Cluster Errors

When something fails on the cluster, search this page (`Ctrl+F` / `Cmd+F`) for the error message
you saw. If the issue is not listed here, check the
[DSI Grafana Dashboard](https://grafana.ds.uchicago.edu/) or `#dsi-cluster-information` on Slack
before emailing `dsisupport@uchicago.edu`.

---

## SSH, VPN, and connection errors

### `ssh: connect to host login.ds.uchicago.edu port 22: No route to host` (or connection timed out)

```text
ssh: connect to host login.ds.uchicago.edu port 22: No route to host
```

This usually has one of two causes:

1. **You are off campus and UChicago cVPN is disconnected.** Cisco AnyConnect often drops silently
   after your local machine sleeps. Open Cisco AnyConnect, reconnect to `cvpn.uchicago.edu`, and
   try `ssh hpc` again.
2. **DSI's `login.ds.uchicago.edu` load balancer is temporarily offline.** Check the
   [DSI Grafana Dashboard](https://grafana.ds.uchicago.edu/) or `#dsi-cluster-information` on
   Slack. If the load balancer is down, connect directly to an individual login node using the
   fallback shortcuts from [SSH_shortcuts.md](SSH_shortcuts.md):

   ```bash
   ssh hpc-fe01        # or hpc-fe02 / hpc-fe03
   ```

   For `sftp` or `rsync` during a load-balancer outage, use `hpc-transfer-fe01` (or `fe02`/`fe03`)
   instead of `hpc-transfer`. For VS Code Remote-SSH on Mac/Linux, connect to `<NODE>-fe0?`
   matching the login node you signed in with (for example, `g002-fe01` if you used `ssh hpc-fe01`,
   or `q001-fe02` if you used `ssh hpc-fe02`) via **`><` → Connect to Host…**; on Windows,
   temporarily change `HostName login.ds.uchicago.edu` to `HostName fe01.ds.uchicago.edu` under
   `Host hpc hpc-transfer` in `$HOME\.ssh\config` and switch it back once the load balancer
   recovers.

### `Cannot execute command-line and remote command.` (when running `sftp` or `rsync`)

You used `hpc` (or `hpc-fe01`) instead of `hpc-transfer` (or `hpc-transfer-fe01`). OpenSSH refuses
to run `sftp` or `rsync` through `hpc` since it sets `RemoteCommand` to `cd` into the shared lab
directory. Re-run the command with `hpc-transfer`:

```bash
sftp hpc-transfer
rsync -avzP /local/folder/ hpc-transfer:/net/spaces/mduchin/dnd_shared/GROUP/YOUR_FOLDER/target/
```

### SSH keeps asking for your CNet password after setting up an SSH key

1. Sign in with your password and verify that your public key (`ssh-ed25519 ...`) is on a **single
   unbroken line** in `~/.ssh/authorized_keys` on the cluster.
2. Fix overly open permissions (OpenSSH silently ignores `authorized_keys` if group/other write
   bits are set):

   ```bash
   chmod 700 ~/.ssh
   chmod 600 ~/.ssh/authorized_keys
   ```

3. On your local machine, confirm that `IdentityFile ~/.ssh/id_ed25519` in `~/.ssh/config` matches
   the private key file you generated.

### `Permission denied` or `No such file or directory` on `/net/spaces/mduchin/dnd_shared`

Connect with `ssh hpc-transfer` (which lands in your home directory instead of running `cd` into
the shared folder) and check with your mentor that your CNetID has been added to the lab project
space.

### The `cvpn.uchicago.edu` sign-in page fails or loops in your browser

Privacy shields and ad blockers (such as Brave Shields) can break the UChicago SSO/Duo redirect.
Disable shields or ad blockers for `cvpn.uchicago.edu`, or open the link in Chrome, Firefox, or
Safari.

### Pasting or arrow keys produce garbled characters over SSH (for example, `\n` or `~`)

Your local terminal emulator (such as Ghostty or Kitty) sent a `$TERM` value whose terminfo entry
is not installed on DSI. Either add `SetEnv TERM=xterm-256color` under your DSI host block in
`~/.ssh/config`, or copy your terminal's terminfo into `~/.terminfo` on the cluster once:

```bash
# Example for Ghostty (run on your local machine)
infocmp -x xterm-ghostty | ssh hpc-transfer -- tic -x -
```

---

## VS Code Remote-SSH errors

### `Could not establish connection to "q001": OfflineError (No route to host)` or `(Could not resolve hostname)`

1. Check that **UChicago cVPN** is connected (if off campus).
2. Check whether `login.ds.uchicago.edu` is offline (see the `No route to host` section above). If
   it is, connect to `<NODE>-fe0?` on Mac/Linux matching the login node you signed in with (for
   example, `g002-fe01` if you used `ssh hpc-fe01`), or temporarily change
   `HostName login.ds.uchicago.edu` under `Host hpc hpc-transfer` in `~/.ssh/config` to
   `fe01.ds.uchicago.edu`.
3. Confirm that your `~/.ssh/config` contains the compute-node wildcard blocks from
   [SSH_shortcuts.md](SSH_shortcuts.md).

### VS Code connects briefly and disconnects, or says `Permission denied` on `q001` / `g010`

Compute nodes only accept SSH connections while you have an **active Slurm allocation on that
exact node**. Check `squeue -u "$USER"` on a login node to confirm your interactive `srun` session
is still running and that its `NODELIST` matches the node you clicked in VS Code (for example,
`q001` vs. `g010`).

---

## Slurm job errors

### `sbatch: error: Batch script contains DOS line breaks (\r\n)`

This happens when a `.sh` script was saved with Windows CRLF line endings. Strip the `\r`
characters on the cluster:

```bash
sed -i 's/\r$//' my_script.sh
```

In VS Code, you can prevent this permanently by clicking **CRLF** in the bottom-right status bar
and switching it to **LF**.

### `Job violates accounting/QOS policy` / `QOSMaxJobsPerUserLimit` / `DenyOnLimit`

On `--partition=general`, DSI enforces strict per-user limits:

- `--qos=protected` and `--qos=interactive` allow only **1 active job or session** at a time.
- `--qos=general` allows at most **24 running** and **200 submitted** jobs at once (and every task
  in a Slurm job array counts toward the 200-submitted limit).

For lab work on `--partition=DDRI`, omit `--qos` altogether. For large sweeps on `general`, use
the bounded self-chaining wave pattern in
[Slurm_examples/README.md](Slurm_examples/README.md#example-5-run-many-jobs-in-self-chaining-waves-ex5_submit_wavesh).

### Job fails immediately with no `.out` or `.err` file

If your `#SBATCH --output` or `#SBATCH --error` directive points inside a folder (such as
`slurm_outputs/job_%j.out`), Slurm tries to open that file **before** your script runs. If the
folder does not exist yet, the job fails immediately. Create the directories first:

```bash
mkdir -p slurm_outputs slurm_logs
```

### `sacct` shows `OUT_OF_MEMORY` or `TIMEOUT`

Inspect what the job actually used:

```bash
sacct --format=JobID,JobName,State,MaxRSS,ExitCode,Elapsed -j JOBID
```

- **`OUT_OF_MEMORY`:** Check `MaxRSS` on the `.batch` row and raise `#SBATCH --mem=...` above it.
- **`TIMEOUT`:** Raise `#SBATCH --time=...` (and checkpoint or skip finished outputs so restarted
  runs do not repeat completed work).

### Cancelling a wave sweep (`ex5_submit_wave.sh`) still launches the next wave

Always cancel the pending `ex5_wave_controller` job **first**, then cancel the running worker
array (`scancel CTRL_JOB_ID WAVE_JOB_ID`). Cancelling only the worker array satisfies
`--dependency=afterany` and triggers the controller to submit the next wave.

---

## Storage, `uv`, and Miniforge errors

### `Disk quota exceeded` (home folder 50 GB limit)

Your home directory (`/home/<YOUR_CNETID>`) has a strict 50 GB limit. Check where space is going:

```bash
df -h ~
du -sh ~/* ~/.cache/uv ~/miniforge3 2>/dev/null
```

Move datasets and job outputs into your personal folder under `/net/spaces/mduchin/dnd_shared/`
(`Collaborators/`, `Lab_Members/`, or `MSCAPP/`), and clear package caches safely:

```bash
uv cache clean
conda clean --all -y
```

### `warning: Failed to hardlink files; falling back to full copy` (from `uv`)

`uv`'s cache (`~/.cache/uv`) lives on your home filesystem while your project `.venv` lives on
Lustre (`/net/spaces`), and Linux hardlinks cannot cross filesystems. Silence the warning
permanently by adding this to `~/.bashrc`:

```bash
echo 'export UV_LINK_MODE=copy' >> ~/.bashrc
source ~/.bashrc
```

### `CondaVerificationError: The package ... appears to be corrupted`

An interrupted install (or a full home disk/inode quota) left a half-extracted folder in
`~/miniforge3/pkgs/`. Check `df -h ~` and `df -ih ~`, clear the package cache, and retry:

```bash
conda clean --all -y
mamba install <package_name>
```

### A command gets killed unexpectedly on a login node (`Killed`)

DSI caps login-node processes at **1 CPU, 8 GB RAM, and 12 hours**. Run package installs,
compilations, and computations inside an interactive `srun` session or an `sbatch` job instead.
