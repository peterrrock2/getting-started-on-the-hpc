# Connecting to DSI on Mac and Linux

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

## 1. Open Terminal

- **Mac:** Press **Command + Space**, type `Terminal`, and press **Return**.
- **Linux:** Open **Terminal** from your applications menu (or press **Ctrl + Alt + T**).

In a terminal, you run a command by typing or pasting it and pressing **Enter/Return**.

---

## 2. Check for an existing SSH key

An SSH key lets you sign in securely without typing your CNet password every time. It comes as a
pair of files:

- A **public key** (ending in `.pub`) that you copy onto the cluster.
- A **private key** (no `.pub`) that stays on your local machine and is protected by a passphrase.
  Never share your private key.

Check whether you already have an `ed25519` key pair:

```bash
ls -l ~/.ssh/id_ed25519 ~/.ssh/id_ed25519.pub
```

- If **both files** appear, you can reuse your existing `ed25519` key (even if you created it for
  GitHub or another server) and skip straight to **Step 4**.
- If both are missing ("No such file or directory"), create a new key in **Step 3**.
- If only one of the two files exists, stop and check with your mentor before overwriting
  anything.

---

## 3. Generate a new SSH key (if needed)

Run the command below, replacing `your.email@uchicago.edu` with your own email address (this is
just a label to help you recognize the key later):

```bash
ssh-keygen -t ed25519 -C "your.email@uchicago.edu"
```

When prompted:

1. **File location:** Press **Enter** to accept the default (`~/.ssh/id_ed25519`).
2. **Passphrase:** Type a memorable passphrase and press **Enter**, then type it again to confirm.
   Terminal password prompts hide what you type, so the cursor will not move.

This creates:

- `~/.ssh/id_ed25519` → your **private** key (stays on your local machine)
- `~/.ssh/id_ed25519.pub` → your **public** key (copied to DSI in Step 5)

---

## 4. Load your key into the SSH agent

The SSH agent remembers your unlocked key so you do not have to retype your passphrase on every
connection.

First check whether the agent is running:

```bash
ssh-add -l
```

If it prints a list of keys or `The agent has no identities`, it is already running. If it says
`Could not open a connection to your authentication agent`, start it with:

```bash
eval "$(ssh-agent -s)"
```

Now add your private key to the agent:

- **On macOS** (stores your passphrase in Apple Keychain so you won't be asked again):

  ```bash
  /usr/bin/ssh-add --apple-use-keychain ~/.ssh/id_ed25519
  ```

- **On Linux:**

  ```bash
  ssh-add ~/.ssh/id_ed25519
  ```

Enter the passphrase you created in Step 3. When you run `ssh-add -l` again, your key's
fingerprint and email label should appear in the output.

---

## 5. Copy your public key to the DSI cluster

In your local Terminal window, print the contents of your **public** key:

```bash
cat ~/.ssh/id_ed25519.pub
```

Highlight and copy the **entire line** starting with `ssh-ed25519`.

Now sign in to the DSI cluster for the first time, replacing `YOUR_CNETID` with your CNetID:

```bash
ssh YOUR_CNETID@login.ds.uchicago.edu
```

- **First time only:** SSH will ask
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
Typing `exit` returns you to your local Terminal prompt.

---

## 6. Save the lab's SSH shortcuts and connect

Back in your local Terminal window, follow [Save the lab's SSH shortcuts](SSH_shortcuts.md). Once
that is saved, you can connect anytime with `ssh hpc` (or `ssh hpc-fe01` if the load balancer is
offline).

- If SSH asks for a passphrase, enter the **key passphrase** you chose in Step 3.
- If it still asks for your **CNet password**, double-check that your public key was pasted onto a
  single line inside `~/.ssh/authorized_keys` on the cluster.
  - If the key is there on a single line, the directory or file permissions may be too open for
    SSH to accept. On the cluster, run `chmod 700 ~/.ssh` and `chmod 600 ~/.ssh/authorized_keys`,
    then try again. If the problem persists, let me know.

For more details, see the [DSI SSH guide](https://cluster-policy.ds.uchicago.edu/quickstart/ssh/).
