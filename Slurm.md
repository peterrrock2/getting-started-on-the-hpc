# Running Jobs with Slurm (SLURM)

**Slurm** (Simple Linux Utility for Resource Management) is the scheduling system that manages all
the CPUs, GPUs, and memory on the DSI cluster. Instead of running heavy programs directly on the
login node, you hand them to Slurm, which runs them on a compute node even after you disconnect or
shut down your local machine.

There is a lot Slurm can do, but to get started you only need **four commands**:

- `sbatch`: submit a batch job to run in the background
- `squeue`: check jobs currently waiting or running in the queue
- `sacct`: check the status, runtime, and memory used by finished jobs
- `scancel`: stop a waiting or running job

> **Be a good neighbor:** DSI limits users to **24 concurrent jobs** and **200 submitted jobs** in
> the default `general` tier. If you ever plan to run a large sweep (more than ~50–100 jobs), talk
> to your mentor first about using **Slurm job arrays** with concurrency limits.

---

## Part 1: Run your first Slurm job

Start in your SSH window signed in to a DSI **login node** (if you are currently inside an
interactive compute-node session, type `exit` first).

### 1. Make a practice folder

Move to your personal directory under `Collaborators/`, `Lab_Members/`, or `MSCAPP/` in the shared
lab directory (replacing `<GROUP>` and `<YOUR_FOLDER>` with your actual folder names; see
[HPC_folder_structure.md](HPC_folder_structure.md)) and create a practice folder:

```bash
cd /net/spaces/mduchin/dnd_shared
mkdir -p "<GROUP>/<YOUR_FOLDER>/first-job" && cd "<GROUP>/<YOUR_FOLDER>/first-job"
pwd
```

The last line should print `/net/spaces/mduchin/dnd_shared/<GROUP>/<YOUR_FOLDER>/first-job`. Save
that path so you can easily find your files again. _(If `cd` prints `No such file or directory` or
`Permission denied`, check your lab access with your mentor first.)_

### 2. Submit a one-line job

Ask a compute node to run `hostname` and save the answer to a file:

```bash
sbatch --partition=DDRI --cpus-per-task=1 --mem=1G --time=00:05:00 --wrap=hostname
```

Slurm will reply with something like:

```text
Submitted batch job 12345
```

Write down **your** job number. Here is what each option requests:

- `--partition=DDRI`: use the lab's `DDRI` partition.
- `--cpus-per-task=1 --mem=1G --time=00:05:00`: reserve 1 CPU and 1 GB of RAM for up to 5 minutes.
- `--wrap=hostname`: run the `hostname` command on the compute node.

### 3. Check your job and read the output

Check the queue:

```bash
squeue -u "$USER"
```

In the `ST` (state) column, `PD` means **pending** (waiting in line) and `R` means **running**.
Because `hostname` finishes in a second, the job may already be gone from `squeue`. Check its
completion history with `sacct` (replacing `12345` with your job ID):

```bash
sacct -j 12345 --format=JobID,State,ExitCode,Elapsed
```

Once the row for your job ID shows `COMPLETED` and `0:0`, read the output file Slurm created in
your folder:

```bash
cat slurm-12345.out
```

Compare the machine name printed inside `slurm-12345.out` (the **compute node**) with the output
of running `hostname` right now in your terminal (the **login node**) to confirm they are
different machines. You can now try
[downloading `slurm-12345.out` to your local machine](Moving_files_to_and_from_the_cluster.md).

---

## Part 2: DSI partitions and Quality of Service (QoS) tiers

Every job on the DSI cluster runs on a **partition** (a pool of machines):

- **`--partition=DDRI` (lab partition):** Because the lab owns the `DDRI` node, DSI's QoS tiers do
  not apply to lab jobs here; omit `--qos` when submitting to `DDRI`.
- **`--partition=general` (shared cluster queue):** When submitting to the shared `general`
  partition, DSI uses three **QoS tiers** to control priority, preemption, and limits:

| QoS Tier (`general` partition) | Flag                        | Fairshare | Preemption behavior                                     | Limits per user                                                                       | Best for                                                                                     |
| ------------------------------ | --------------------------- | --------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| **`general`** _(default)_      | `--qos=general` _(or omit)_ | 1x        | Preemptable by `interactive` (5-min `SIGUSR1`, requeues) | Up to **24 running / 200 submitted**; 12 hr default wall time                         | Normal batch jobs, sweeps, running multiple scripts at once. Save checkpoints for long runs. |
| **`protected`**                | `--qos=protected`           | 4x        | Non-preemptable (does not preempt others)               | **1 running / 1 submitted** (`DenyOnLimit`); max **2 hr** wall time                   | Learning the cluster, short tests, or short critical runs that must not be interrupted.      |
| **`interactive`**              | `--qos=interactive`         | 8x        | Highest priority; **preempts `general`** jobs           | **1 session at a time** (`DenyOnLimit`); max **4 hr**; max 32 CPUs / 256 GB / 2 GPUs | Live terminal work and VS Code on the `general` partition.                                   |

> **Tip:** On the `general` partition, submitting a second job with `--qos=protected` while one is
> already running or pending is immediately rejected (`DenyOnLimit`). Omit `--qos` whenever you
> want to submit multiple batch jobs to `general` at once.

See
[DSI scheduling policy and limits](https://cluster-policy.ds.uchicago.edu/policies/scheduling/)
and [DSI batch jobs guide](https://cluster-policy.ds.uchicago.edu/using-the-cluster/batch-jobs/).

---

## Part 3: Command reference

### `sbatch`: Submit a script

For real work, you put your commands into a Bash script (like `my_script.sh`) and submit it with:

```bash
sbatch my_script.sh
```

You can pass resource options either on the command line or as `#SBATCH` lines at the top of your
script. Here are the most common flags:

| Flag                      | Meaning                                                                                                            |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `-J`, `--job-name=NAME`   | Friendly name for your job (makes `squeue` and `sacct` easier to read)                                             |
| `-p`, `--partition=PART`  | Partition to run on (`DDRI` for the lab, or `general`)                                                             |
| `--qos=TIER`              | Quality of Service tier for `--partition=general` (`general`, `protected`, or `interactive`; not needed on `DDRI`) |
| `-c`, `--cpus-per-task=N` | Number of CPU cores per task (for multiprocessing)                                                                 |
| `--mem=SIZE`              | Memory requested per node (e.g., `2G`, `16G`, `64G`)                                                               |
| `--gres=gpu:N`            | Request GPUs (e.g., `--gres=gpu:1`); use `--gres=local:50G` for node-local scratch                                 |
| `-t`, `--time=TIME`       | Maximum runtime (`HH:MM:SS` or `D-HH:MM:SS`)                                                                       |
| `-o`, `--output=FILE`     | File for standard output (`%j` is replaced with the job ID)                                                        |
| `-e`, `--error=FILE`      | File for standard error (`%j` is replaced with the job ID)                                                         |
| `--mail-user=EMAIL`       | Email address for notifications (pair with `--mail-type=END,FAIL`)                                                 |
| `--wrap="CMD"`            | Submit a quick one-line command without writing a script file                                                      |

Putting those options inside `my_script.sh` looks like this:

```bash
#!/bin/bash

# IMPORTANT: There must be NO SPACE between # and SBATCH!
# If you write "# SBATCH", Slurm treats it as an ordinary comment and ignores it.
# All #SBATCH lines must appear BEFORE your first shell command.

#SBATCH --partition=DDRI
#SBATCH --job-name=my_job
#SBATCH --cpus-per-task=4
#SBATCH --mem=4G
#SBATCH --time=01:00:00
#SBATCH --output=my_job-%j.out
#SBATCH --error=my_job-%j.err

# Your actual commands go below here:
echo "Running on $(hostname)"
```

### `squeue`: Check running and waiting jobs

See all of your own jobs in the queue:

```bash
squeue -u "$USER"
```

For wider job names and a cleaner table layout, you can specify a custom format:

```bash
squeue -o "%10i %10P %30j %8T %10M %5D %R" -u "$USER"
```

### `sacct`: Inspect finished jobs and memory usage

`sacct` shows whether a finished job succeeded and how many resources it actually used, which is
helpful for debugging and tuning `--mem` and `--time` for future runs:

```bash
sacct --format=JobID,JobName,Partition,AllocCPUS,State,MaxRSS,ExitCode,Elapsed -j 12345
```

Example output:

```text
JobID           JobName  Partition  AllocCPUS      State     MaxRSS ExitCode    Elapsed
------------ ---------- ---------- ---------- ---------- ---------- -------- ----------
12345         my_job          DDRI          4  COMPLETED                 0:0   00:12:41
12345.batch       batch                     4  COMPLETED   1727032K      0:0   00:12:41
12345.extern     extern                     4  COMPLETED       580K      0:0   00:12:41
```

Key columns to read:

- **`State`:** `COMPLETED` means it finished; `FAILED`, `TIMEOUT`, or `OUT_OF_MEMORY` tell you why
  it stopped.
- **`MaxRSS`:** peak memory actually used (shown on the `.batch` row, e.g., `1727032K` ≈ 1.7 GB).
- **`ExitCode`:** `0:0` means success whereas any non-zero number means your program returned an
  error (check your `.err` log file).
- **`Elapsed`:** how long the job ran.

### `scancel`: Cancel a job

```bash
scancel 12345          # Cancel one specific job by ID
scancel -u "$USER"     # Cancel ALL of your pending and running jobs (use with caution)
```

---

## Part 4: Running hundreds or thousands of jobs

Never submit thousands of individual `sbatch` calls in a loop. On the `general` partition, DSI caps
each user at **24 running jobs** and **200 submitted jobs** at once, and **each task in a Slurm
job array counts as one submitted job** toward that 200-job ceiling. Submitting `#SBATCH
--array=0-4999` directly will be rejected.

To run thousands of jobs within a 200-job queue cap and a concurrency limit, use **self-chaining
job-array waves** (optionally combined with packing multiple short runs into each task):

1. **List all runs in one file** (for example, a `params.csv` with 5,000 rows).
2. **Submit one bounded wave at a time:** Choose a `WAVE_SIZE` safely below the queue cap (for
   example, `150` when the cap is `200`) and a concurrency throttle (`%24` on `general`). Wave 1
   submits `--array=0-149%24`.
3. **Chain the next wave with `--dependency=afterany`:** Along with Wave 1, submit a tiny 1-CPU
   controller job that waits until Wave 1 finishes and leaves the queue, then automatically
   submits Wave 2 (`--array=150-299%24`) and queues the next controller. At most `WAVE_SIZE + 1`
   jobs ever exist in the queue at once, and the entire 5,000-job sweep runs unattended after you
   disconnect.
4. **Pack very short runs when helpful:** If each individual run takes only seconds or a few
   minutes, set `ROWS_PER_TASK` above `1` (for example, `10` or `50`) so each Slurm job processes
   a small batch of rows instead of paying Slurm scheduling overhead thousands of times.
5. **Make each run resumable:** Write each result atomically (to a `.tmp` file, then rename) and
   skip rows whose output file already exists so preempted `general`-tier jobs resume cleanly.

See
[Example 5 in Slurm_examples](Slurm_examples/README.md#example-5-run-many-jobs-in-self-chaining-waves-ex5_submit_wavesh)
for a small, runnable wave framework you can adapt directly to 5,000 jobs.

---

## Next step: Worked Slurm examples

Ready to submit real scripts and run Python jobs? Head to
[Slurm_examples/README.md](Slurm_examples/README.md) for five step-by-step examples that build
from a simple Bash script up to a self-chaining job-array wave framework.
