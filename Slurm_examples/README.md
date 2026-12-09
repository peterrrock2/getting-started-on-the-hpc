# Slurm Worked Examples

Once you have [run your first one-line job](../Slurm.md), this folder walks you through five
increasingly useful examples:

1. Submitting a standalone Bash script and reading its output and error logs
2. Submitting a child job from a launcher script
3. Launching multiple jobs with different Bash arguments
4. Launching multiple jobs that pass arguments to a Python script
5. Batching and parallelizing many runs in a bounded Slurm job array

---

## Getting these examples onto the cluster

In your **SSH window** on a DSI login node, create and enter your practice folder (replacing
`<GROUP>` with `Collaborators`, `Lab_Members`, or `MSCAPP`, and `<YOUR_FOLDER>` with your personal
folder name), then download just `Slurm_examples/` directly onto the cluster:

```bash
mkdir -p "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job"
cd "/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job"
curl -fsSL https://github.com/peterrrock2/getting-started-on-the-hpc/archive/refs/heads/main.tar.gz \
  | tar -xz --strip-components=1 "getting-started-on-the-hpc-main/Slurm_examples"
cd Slurm_examples
ls
```

Always run the examples from inside `Slurm_examples` so the scripts can find each other.
_(Alternatively, you can download the repository on your local machine and upload
`Slurm_examples/` using the [file transfer guide](../Moving_files_to_and_from_the_cluster.md).)_

---

## Quick intro to Bash scripts and `#SBATCH`

Each `.sh` file in this folder is a **Bash script**. Its very first line is:

```bash
#!/bin/bash
```

This special line (called a _shebang_) tells Linux and Slurm to execute the file using the Bash
shell. Right underneath it, lines starting with `#SBATCH` tell Slurm what resources to reserve:

| Directive                      | Description                                                                                   |
| ------------------------------ | --------------------------------------------------------------------------------------------- |
| `#SBATCH --partition=DDRI`     | Partition/queue to run on (`DDRI` for the lab, or `general`)                                  |
| `#SBATCH --qos=general`        | QoS tier for `--partition=general` (`general`, `protected`, or `interactive`; omit on `DDRI`) |
| `#SBATCH --job-name=NAME`      | Name of the job (useful for `squeue` and `sacct`)                                             |
| `#SBATCH --array=0-2%2`        | Job array indices (`0-2`) and max concurrent tasks (`%2`)                                     |
| `#SBATCH --output=file-%j.out` | Standard output log (`%j` is job ID; for arrays use `%A_%a` for array ID + task ID)           |
| `#SBATCH --error=file-%j.err`  | Standard error log (`%j` is job ID; for arrays use `%A_%a` for array ID + task ID)            |
| `#SBATCH --time=HH:MM:SS`      | Maximum runtime (wall time, also `D-HH:MM:SS`)                                                |
| `#SBATCH --cpus-per-task=N`    | Number of CPUs per task                                                                       |
| `#SBATCH --mem=SIZE`           | Memory per node (e.g., `1G`, `8G`, `32G`)                                                     |
| `#SBATCH --gres=gpu:N`         | Request GPUs if needed (e.g., `gpu:1`)                                                        |
| `#SBATCH --mail-user=EMAIL`    | Email address for job notifications                                                           |

### Some small quirks of Bash to be aware of

Bash has a few syntax rules that often trip up beginners:

**1. No spaces around `=` when assigning variables:**

```bash
my_variable="Hello"    # Valid
my_variable = "Hello"  # Syntax error
```

**2. Use `$` (and `${...}` inside strings) to read a variable:**

```bash
my_variable="Hello"
echo $my_variable
echo "The value of my_variable is ${my_variable}"
```

**3. Arrays use parentheses and spaces (no commas), and indexing uses `${array[i]}`:**

```bash
array1=("Hello" "World")
echo "First item: ${array1[0]}"
echo "Second item: ${array1[1]}"
```

**4. Numeric range loops `{0..2}` are inclusive of both endpoints:**

```bash
for i in {0..2}
do
    echo $i
done
# Prints: 0, 1, 2
```

**5. Looping over all items in an array uses `"${array[@]}"`:**

```bash
array1=("Hello" "World")
for item in "${array1[@]}"
do
    echo "$item"
done
# Prints: Hello, World
```

### Running scripts and fixing Windows line endings

- You can run a launcher script with `bash script.sh`. To run it directly as `./script.sh`, first
  give it execute permission with `chmod +x script.sh`.
- **Windows users:** If `sbatch` complains about `DOS line breaks` (`\r\n`), either run
  `sed -i 's/\r$//' *.sh` on the cluster, or in VS Code click **CRLF** in the bottom-right status
  bar, switch it to **LF**, save, and re-upload.

### Standard output (`stdout`) vs. standard error (`stderr`)

When a program prints text, Linux splits it into two streams:

- **Standard output (`stdout`):** normal program output (goes to `#SBATCH --output=...`).
- **Standard error (`stderr`):** warnings, progress bars, and error messages (goes to
  `#SBATCH --error=...`). In Bash, `>&2` sends a line to standard error.

Seeing text in a `.err` or `.log` file does **not** automatically mean your job crashed since many
tools write normal diagnostic messages to `stderr`. Always check `sacct` (`ExitCode 0:0`) to
confirm whether a job succeeded.

---

## Example 1: Submit a simple Bash script (`ex1_simple_slurm.sh`)

Inspect the `#SBATCH` lines and commands in `ex1_simple_slurm.sh`, then submit it:

```bash
sbatch ex1_simple_slurm.sh
```

Slurm prints a job ID (for example, `Submitted batch job 12345`). The script uses `%j` in its
output and error filenames, so each run gets its own files: `ex1-12345.out` and `ex1-12345.err`.

Once `sacct -j 12345` shows `COMPLETED`, read both files (substituting your job ID):

```bash
cat ex1-12345.out
cat ex1-12345.err
```

You should see the greeting in `.out` and the demonstration `stderr` line in `.err`.

---

## Example 2: Submit a job from a launcher script (`ex2_running_subscripts.sh`)

When you want to launch jobs programmatically, it is common to have a small **launcher script**
that runs on the login node and calls `sbatch` on a **child script**
(`ex2_example_child_script.sh`).

Run the launcher:

```bash
bash ex2_running_subscripts.sh
```

Once the submitted job completes, check `ex2-JOBID.out` (using the job ID printed to the screen)
to see the greeting from the child script.

---

## Example 3: Launch multiple jobs with Bash arguments (`ex3_running_subscripts_with_arguments.sh`)

A child script can read command-line arguments passed after its filename using `$1` (first
argument), `$2` (second argument), and so on.

First, try running the tiny standalone script `ex3_example_argument_script.sh` directly to see how
`$1` and `$2` work:

```bash
bash ex3_example_argument_script.sh "Hello" "World"
```

It prints:

```text
Argument 1: Hello
Argument 2: World
```

Now run the Slurm launcher `ex3_running_subscripts_with_arguments.sh`:

```bash
bash ex3_running_subscripts_with_arguments.sh
```

Look at what it does:

1. Creates `slurm_outputs/` and `slurm_logs/` first (Slurm opens log files _before_ the child
   script starts, so those folders must already exist).
2. Loops over two Bash arrays and submits **two** jobs to
   `ex3_example_child_script_with_arguments.sh`: one with `"Goodbye" "Mars"` and one with `"Hello"
"World"`.

After both jobs finish, check the files created inside `slurm_outputs/` and `slurm_logs/`.

---

## Example 4: Pass arguments to a Python CLI (`ex4_running_subscripts_with_python_clis.sh`)

Most of the time you will want to run Python code with different parameters. A clean way to do
this is to turn your Python script into a command-line interface (CLI) using Python's built-in
`argparse` module, as shown in `ex4_cli_example.py`.

### Prerequisite: `uv`

Make sure you have installed [`uv` in your home folder](../Python_with_uv.md). No extra packages
are needed since `argparse` is part of Python's standard library.

You can test the Python script quickly by itself (or inside an interactive session):

```bash
uv run python ex4_cli_example.py --arg1="Hello" --arg2="World"
```

Now submit the two Python batch jobs with the launcher:

```bash
bash ex4_running_subscripts_with_python_clis.sh
```

Check `ex4_example_python_run_script_with_arguments.sh` to see how it calls
`uv run python ex4_cli_example.py --arg1="$1" --arg2="$2"`. (For a real project with a
`pyproject.toml`, run `uv sync` once beforehand and use `uv run --no-sync` in your Slurm script.)

Once the jobs finish, inspect the new `ex4_*` files in `slurm_outputs/` (you should see
`Python Argument 1` and `Python Argument 2`) and `slurm_logs/` (which contains the simulated error
message printed to `sys.stderr`). Use `sacct` to confirm both jobs completed with exit code `0:0`.

---

## Example 5: Batch and parallelize many runs in a Slurm job array (`ex5_batch_array.sh`)

Suppose you need to run 5,000 parameter combinations, while the queue caps you at **200 submitted
jobs** and **24 running jobs**. Submitting `--array=0-4999` directly is rejected since every array
task counts toward the 200-job submission limit.

Instead of scheduling 5,000 tiny Slurm jobs, submit a **bounded Slurm job array** where each task
processes a slice of rows from `ex5_params.csv` and runs multiple rows concurrently across its
allocated CPUs (`--cpus-per-task`). To keep the demo small and safe to run verbatim on the cluster,
`ex5_params.csv` has **12 rows** and `ex5_batch_array.sh` uses tiny defaults:

- `--array=0-2%2` (3 array tasks total, at most 2 running at once)
- `--cpus-per-task=2` (2 parallel worker processes inside each Slurm task)
- 4 CSV rows per task, assigned by round-robin striding (`row_index % task_count == task_index`)

You can test one array task locally before submitting:

```bash
uv run python ex5_batch_worker.py \
    --params ex5_params.csv \
    --output-dir ex5_outputs \
    --task-index 0 \
    --task-count 3 \
    --workers 2
```

To submit the full 3-task demo array:

```bash
mkdir -p slurm_outputs slurm_logs
sbatch ex5_batch_array.sh
```

How the files work together:

1. `ex5_batch_array.sh` submits one bounded array (`0-2%2`) with 2 CPUs per task and passes Slurm's
   `$SLURM_ARRAY_TASK_ID`, `$SLURM_ARRAY_TASK_COUNT`, and `$SLURM_CPUS_PER_TASK` into
   `ex5_batch_worker.py`.
2. `ex5_batch_worker.py` selects every `task_count`-th row of `ex5_params.csv` (`row_index %
   task_count == task_index`) so slow or clustered parameter rows spread evenly across tasks rather
   than piling onto one worker, then executes those rows in parallel with `ProcessPoolExecutor`.
3. Each case writes `ex5_outputs/result_<run_id>.txt` atomically via a `.tmp` file and skips any
   row whose output already exists, so a preempted or requeued task resumes cleanly without redoing
   finished work.
4. Stopping the entire sweep takes a single command: `scancel ARRAY_JOB_ID`.

**Adapting this framework to 5,000 runs:**

1. Replace `ex5_params.csv` with your 5,000-row parameter table and swap the computation inside
   `ex5_batch_worker.py`.
2. Update the `#SBATCH` directives in `ex5_batch_array.sh` to match your queue limits: for example,
   on `--partition=general` (`--qos=general`), `#SBATCH --array=0-99%24` and
   `#SBATCH --cpus-per-task=4` runs 100 tasks (50 rows each) with 4 rows executing concurrently per
   task, giving up to 96 runs in flight at once while staying well under the 200-submitted /
   24-running cap.
3. Size `#SBATCH --mem` for all parallel workers inside one task (for example, 4 workers needing
   2 GB each → `--mem=8G`) and `#SBATCH --time` for that task's batch of rows.

See [DSI batch jobs guide](https://cluster-policy.ds.uchicago.edu/using-the-cluster/batch-jobs/)
and
[DSI environment management](https://cluster-policy.ds.uchicago.edu/using-the-cluster/environments/).
