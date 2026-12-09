# HPC Folder Structure and Storage on DSI

On a cluster, different folders live on different storage systems with different size limits,
speeds, and backup policies. Knowing where to put your files prevents quota errors and keeps your
work safe.

---

## Overview of DSI storage locations

| Location                 | Path                               | Quota                                     | Backed up? | What belongs there                                                                                                                                                                                                     |
| ------------------------ | ---------------------------------- | ----------------------------------------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Home directory** (`~`) | `/home/<YOUR_CNETID>`              | **50 GB** (strict, cannot be increased)   | Yes        | Personal config files (`.ssh`, `.bashrc`), [`uv`](Python_with_uv.md) (`~/.local/`, `~/.cache/uv`), and optional [Miniforge](Miniforge.md) (`~/miniforge3`). **Do not** store large datasets or run heavy job I/O here. |
| **Lab project space**    | `/net/spaces/mduchin/dnd_shared`   | Shared group allocation                   | Yes        | **Your main workspace** for research code, scripts, shared datasets, and results, organized under `Collaborators/`, `Lab_Members/`, and `MSCAPP/`.                                                                     |
| **Shared scratch**       | `/net/spaces/scratch/...`          | Temporary shared space                    | **No**     | Temporary intermediate files shared across jobs. Files not accessed for **60 days** are automatically purged.                                                                                                          |
| **Node-local scratch**   | `/local/scratch/<CNetID>_<JOBID>/` | Requested per job (`--gres=local:<SIZE>`) | **No**     | Ultra-fast temporary SSD/NVMe on a single compute node. **Automatically wiped** when your job ends, so copy results back before it finishes.                                                                           |

---

## Lab working folders

For day-to-day lab work, keep your code, data, and Slurm outputs inside your personal directory
under the top-level group folder in `/net/spaces/mduchin/dnd_shared` that applies to you:

- **`Collaborators/`**: external collaborators
- **`Lab_Members/`**: lab members
- **`MSCAPP/`**: MSCAPP students

There is no strict naming convention for personal folders inside those directories (check `ls` in
your group folder or create one with your name or CNetID):

```text
/home/<YOUR_CNETID>/                     # Your home folder (50 GB limit)
├── .ssh/                                # SSH authorized_keys
├── .bashrc                              # Shell startup settings
├── .local/                              # uv binary and managed Python installs
├── .cache/uv/                           # uv package cache
└── miniforge3/                          # Optional Miniforge (Conda) installation

/net/spaces/mduchin/dnd_shared/          # Lab shared project space (Lustre)
├── Collaborators/
│   └── <YOUR_FOLDER>/
├── Lab_Members/
│   └── <YOUR_FOLDER>/
│       ├── first-job/                   # Practice Slurm job folder
│       └── <your_project>/              # Code, inputs, and results
└── MSCAPP/
    └── <YOUR_FOLDER>/
```

Both **login nodes** and **compute nodes** can see `/home/<YOUR_CNETID>` and
`/net/spaces/mduchin/dnd_shared`. That means when you submit a Slurm job from your folder in
`/net/spaces/mduchin/dnd_shared`, the compute node reads your scripts from there and writes its
output files right back to the same folder.

---

## Good habits for DSI's Lustre storage (`/net/spaces`)

DSI stores shared project and scratch directories on a high-performance parallel filesystem called
**Lustre** mounted at `/net/spaces`:

- Research projects follow `/net/spaces/<PI_CNETID>/<PROJECT>` (for the lab:
  `/net/spaces/mduchin/dnd_shared`).
- Clinic and course projects follow `/net/spaces/clinic/<PROJECT>`.
- Scratch spaces live under `/net/spaces/scratch/`.

Lustre is great for large datasets and parallel compute jobs, **but it slows down when someone
puts tens of thousands of tiny files on it** (such as huge package caches, Conda installations, or
unpacked archive trees). Keeping `uv` ([Python_with_uv.md](Python_with_uv.md)) and Miniforge
([Miniforge.md](Miniforge.md)) in your **home folder** avoids putting that churn on `/net/spaces`.
You should also keep your own backup copies (for example, on GitHub or your local machine) of
irreplaceable code and final results.

For more details, see:

- [DSI storage overview](https://cluster-policy.ds.uchicago.edu/using-the-cluster/storage-overview/)
- [Using Lustre on DSI](https://cluster-policy.ds.uchicago.edu/using-the-cluster/lustre/)
- [Node-local storage](https://cluster-policy.ds.uchicago.edu/using-the-cluster/node-local-storage/)
- [DSI general usage policy](https://cluster-policy.ds.uchicago.edu/policies/general/)

---

## Checking how much space you are using

On a DSI login node, you can check your storage allocations and usage with these commands:

```bash
# Show storage allocations associated with your DSI account
dsiquota

# Show your usage on the /net/spaces Lustre filesystem
lfs quota -h -u "$USER" /net/spaces

# See which folders inside your home directory are using the most space
du -sh ~/*
```

See [DSI checking usage](https://cluster-policy.ds.uchicago.edu/using-the-cluster/checking-usage/)
for more quota and monitoring commands.
