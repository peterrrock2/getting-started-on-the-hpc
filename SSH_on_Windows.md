# Connecting to DSI on Windows

Make sure your [DSI account is active](README.md#1-get-a-dsi-account-and-lab-access) before you
start. Throughout this guide, replace `YOUR_CNETID` with your UChicago CNetID (for example, if
your email is `jdoe@uchicago.edu`, your CNetID is `jdoe`).

---

## 0. Connect to the UChicago VPN (off-campus only)

If you are **off campus**, you must connect to the **UChicago cVPN** before SSHing to the cluster.
If you are on campus Wi-Fi, you can skip this step.

1. Open your browser and go to [https://cvpn.uchicago.edu](https://cvpn.uchicago.edu).
2. Sign in with your **CNetID**, password, and two-factor authentication (Duo), then follow the
   prompts to download and install **Cisco Secure Client (AnyConnect)**.
3. Open **Cisco Secure Client (AnyConnect)**, connect to `cvpn.uchicago.edu`, and complete the
   sign-in.

For OS-specific installation instructions, search `cVPN` on the
[UChicago IT Services portal](https://uchicago.service-now.com/it).

---

## 1. Make sure the OpenSSH Client is installed

Open the **Start** menu, type **PowerShell**, and open **Windows PowerShell**. Type the following
command and press **Enter**:

```powershell
ssh -V
```

If it prints a line starting with `OpenSSH`, the client is already installed.

If PowerShell says `ssh` is not recognized:

1. Open **Windows Settings** and search for **Optional features**.
2. Click **View features** (or **Add a feature**), search for **OpenSSH Client**, and click
   **Install**.
3. Close and reopen PowerShell, then run `ssh -V` again to confirm.

For reference, Microsoft's official guide is here:
[Get started with OpenSSH for Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse).

---

## 2. Check for an existing SSH key

An SSH key lets you sign in securely without typing your CNet password every time. It comes as a
pair of files:

- A **public key** (ending in `.pub`) that you copy onto the cluster.
- A **private key** (no `.pub`) that stays on your local machine and is protected by a passphrase.
  Never share your private key.

In PowerShell, check whether you already have an `ed25519` key pair:

```powershell
Get-ChildItem -LiteralPath "$HOME\.ssh\id_ed25519", "$HOME\.ssh\id_ed25519.pub"
```

- If **both files** are listed, you can reuse your existing `ed25519` key (even if you created it
  for GitHub or another server) and skip straight to **Step 4**.
- If PowerShell says both paths do not exist, create a new key in **Step 3**.
- If only one of the two files exists, stop and check with your mentor before overwriting
  anything.

---

## 3. Generate a new SSH key (if needed)

Run the command below, replacing `your.email@uchicago.edu` with your own email address (this is
just a label to help you recognize the key later):

```powershell
ssh-keygen -t ed25519 -C "your.email@uchicago.edu"
```

When prompted:

1. **File location:** Press **Enter** to accept the default (`C:\Users\<you>\.ssh\id_ed25519`).
2. **Passphrase:** Type a memorable passphrase and press **Enter**, then type it again to confirm.
   Terminal password prompts hide what you type, so the cursor will not move.

This creates:

- `C:\Users\<you>\.ssh\id_ed25519` -> your **private** key (stays on your local machine)
- `C:\Users\<you>\.ssh\id_ed25519.pub` -> your **public** key (copied to DSI in Step 5)

---

## 4. Enable the SSH agent (recommended)

Enabling the Windows SSH agent lets your local machine remember your key's passphrase so you don't
have to type it every time you connect.

1. Open the **Start** menu, search for **PowerShell**, right-click it, and choose **Run as
   Administrator**. Run these two commands once:

   ```powershell
   Set-Service ssh-agent -StartupType Automatic
   Start-Service ssh-agent
   ```

2. Close the Administrator window. Back in your **regular PowerShell window**, add your key and
   enter the passphrase you chose in Step 3:

   ```powershell
   ssh-add "$HOME\.ssh\id_ed25519"
   ```

_(If you don't have administrator access on your local machine, you can skip Step 4 and enter your
key passphrase whenever you sign in.)_

---

## 5. Copy your public key to the DSI cluster

In your local PowerShell window, print the contents of your **public** key:

```powershell
Get-Content -LiteralPath "$HOME\.ssh\id_ed25519.pub"
```

Highlight and copy the **entire line** starting with `ssh-ed25519` (press **Ctrl + C** or
right-click to copy).

Now sign in to the DSI cluster for the first time, replacing `YOUR_CNETID` with your CNetID:

```powershell
ssh YOUR_CNETID@login.ds.uchicago.edu
```

- **First time only:** You will see a message asking
  `Are you sure you want to continue connecting (yes/no/[fingerprint])?`. Type `yes` and press
  **Enter** to trust the DSI server's host key.
- Enter your **CNet password** when prompted (nothing appears as you type).

You are now on a DSI **login node**. Run the commands below one at a time, replacing
`PASTE_PUBLIC_KEY_HERE` with the entire line you copied (keep the single quotes around it):

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
printf '\n%s\n' 'PASTE_PUBLIC_KEY_HERE' >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
exit
```

The `>>` operator appends your key to `~/.ssh/authorized_keys` without erasing any existing keys.
Typing `exit` returns you to your local PowerShell prompt.

---

## 6. Save the lab's SSH shortcuts and connect

Back in your local PowerShell window, follow [Save the lab's SSH shortcuts](SSH_shortcuts.md).

- If SSH asks for a passphrase, enter the **key passphrase** you chose in Step 3.
- If it still asks for your **CNet password**, double-check that your public key was pasted onto a
  single line inside `~/.ssh/authorized_keys` on the cluster.
  - If the key is there on a single line, the directory or file permissions may be too open for
    SSH to accept. On the cluster, run `chmod 700 ~/.ssh` and `chmod 600 ~/.ssh/authorized_keys`,
    then try again. If the problem persists, let me know.

For more details, see the [DSI SSH guide](https://cluster-policy.ds.uchicago.edu/quickstart/ssh/).
