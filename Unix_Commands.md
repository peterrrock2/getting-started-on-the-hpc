# Unix Commands Cheat Sheet

The DSI cluster runs Linux. When you connect over SSH, you interact with the cluster by typing
commands at a **terminal prompt**. Many commands succeed silently (they print nothing and simply
give you a new prompt). Whenever you feel lost, running `pwd` and `ls` will show you where you are
and what is around you.

---

## Navigation

For a breakdown of where your files live on the DSI cluster, see
[HPC_folder_structure.md](HPC_folder_structure.md).

### Directory shortcuts

| Symbol | Meaning                                                  |
| ------ | -------------------------------------------------------- |
| `~`    | Your home folder (`/home/<YOUR_CNETID>`).                |
| `.`    | The current directory you are in right now.              |
| `..`   | The parent directory (one folder up from where you are). |

- A path starting with `/` (like `/net/spaces/mduchin/dnd_shared`) is an **absolute path**: it
  starts from the top of the filesystem and works from anywhere.
- A path without a leading `/` (like `practice` or `first-job`) is a **relative path**, meaning it
  starts from your current directory.
- If a folder or file name has spaces in it, wrap it in quotes: `cd "my project"`. (In general,
  it's easier to use underscores `_` or hyphens `-` instead of spaces in cluster filenames.)

### Useful orientation commands

```bash
whoami                    # Print your username (CNetID)
hostname                  # Print which machine you are on (login node vs compute node)
pwd                       # Print working directory (full path to your current folder)
```

### Changing directories (`cd`)

`cd` stands for **change directory**:

```bash
cd ..                     # Move one folder up
cd ~                      # Jump back to your home folder
cd /net/spaces/mduchin/dnd_shared  # Jump directly to an absolute path
cd practice               # Move into a subfolder named "practice" inside the current folder
```

### Creating and removing folders (`mkdir`, `rmdir`)

```bash
mkdir practice            # Create a folder named "practice"
mkdir -p my_work/run1     # Create nested folders at once (no error if they already exist)
rmdir practice            # Remove an EMPTY folder (leave it first with cd ..)
```

---

## Listing files (`ls`)

```bash
ls                        # List files and folders in the current directory
ls -l                     # Long format: permissions, owner, size, last modified date
ls -a                     # Include hidden files (names starting with a dot, like .ssh or .bashrc)
ls -lh                    # Long format with human-readable sizes (K, M, G)
ls -la                    # Combine flags: long format + hidden files
ls -R                     # Recursive listing (shows contents of subfolders too)
```

---

## Copying, moving, and deleting files

Many Unix commands take **flags** (letters with a dash, like `-r` or `-i`) to adjust how they
behave. For both `cp` and `mv`, the **source** comes first and the **destination** comes second.

### Copy (`cp`)

```bash
cp source_file.txt destination_file.txt      # Make a copy with a new name
cp -i source_file.txt destination_file.txt   # Ask before overwriting an existing file
cp file1.txt file2.txt /path/to/folder/      # Copy multiple files into a folder
cp -r my_folder/ backup_folder/              # Copy a folder and everything inside it
```

Common `cp` flags:

- `-r` or `-R`: recursive (required when copying folders)
- `-i`: interactive (prompts before overwriting an existing file)
- `-v`: verbose (prints each file as it is copied)

### Move or rename (`mv`)

```bash
mv old_name.txt new_name.txt                 # Rename a file
mv -i old_name.txt new_name.txt              # Rename, asking before overwriting
mv file.txt /path/to/other_folder/           # Move a file into another folder
```

### Remove (`rm`)

> **Warning:** Files deleted with `rm` do **not** go to a Recycle Bin or Trash; they are removed
> immediately. When starting out, use `-i` so the terminal asks you to confirm (`y`/`n`).

```bash
rm -i file.txt            # Ask before deleting a file
rm file.txt               # Delete a file immediately
rm -r old_folder/         # Delete a folder and everything inside it
rm -rf old_folder/        # Force-delete a folder with no prompts (use with caution)
```

---

## Viewing file contents

These commands are especially handy for inspecting Slurm job output files (like `slurm-12345.out`)
without opening an editor:

```bash
cat slurm-12345.out        # Print the entire file to the screen
head -n 20 slurm-12345.out # Print the first 20 lines
tail -n 20 slurm-12345.out # Print the last 20 lines
tail -f slurm-12345.out    # Watch new lines appear live as a running job writes output
```

Press **Ctrl + C** to stop `tail -f` (or to cancel a command that is stuck) and return to your
prompt.

---

## File permissions and running scripts

When you run `ls -l`, the first column shows file permissions, like:

```text
-rwxr-x--- 1 jdoe dnd 4096 Dec  4 12:34 script.sh
```

- The first character tells you the type: `-` = regular file, `d` = directory, `l` = link.
- The next nine characters show read (`r`), write (`w`), and execute (`x`) permissions in three
  groups: **owner** (`rwx`), **group** (`r-x`), and **others/anonymous users** (`---`).

### Numeric (`chmod`) permissions

Commands like `chmod 700 ~/.ssh` or `chmod 600 ~/.ssh/authorized_keys` set all three groups at
once using three digits (**owner**, **group**, **others**). Each digit is the sum of its enabled
permissions: read (`r` = `4`), write (`w` = `2`), and execute (`x` = `1`):

| Digit | Symbols | Meaning                        |
| ----- | ------- | ------------------------------ |
| `0`   | `---`   | No permissions                 |
| `1`   | `--x`   | Execute only                   |
| `2`   | `-w-`   | Write only                     |
| `3`   | `-wx`   | Write and execute              |
| `4`   | `r--`   | Read only                      |
| `5`   | `r-x`   | Read and execute               |
| `6`   | `rw-`   | Read and write                 |
| `7`   | `rwx`   | Read, write, and execute (all) |

Common examples on the cluster:

- `chmod 700 ~/.ssh` (`rwx------`): only you can enter, list, and modify `~/.ssh`.
- `chmod 600 ~/.ssh/authorized_keys` (`rw-------`): only you can read and edit your key file.
- `chmod 750 script.sh` (`rwxr-x---`): you can edit and run it, your group can read and run it,
  and others have no access.

### Running scripts

- `bash script.sh`: runs the script using Bash (works even without execute permission).
- `chmod +x script.sh`: adds execute (`x`) permission so you can run the script directly with
  `./script.sh`.
- `sbatch script.sh`: submits the script to **Slurm** to run on a compute node (see
  [Slurm.md](Slurm.md)).

---

## Quick tip: Tab completion and command history

- Press **Tab** while typing a filename or folder path to auto-complete it (press **Tab** twice to
  see all matching options).
- Press the **Up arrow** key to cycle through commands you previously ran.
