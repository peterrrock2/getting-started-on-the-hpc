import argparse
import csv
import os
import socket
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

REQUIRED_PARAM_COLUMNS = frozenset({"run_id", "region", "seed"})


@dataclass(frozen=True)
class SweepCase:
    """One parameter row from the sweep CSV table."""

    run_id: str
    region: str
    seed: str


@dataclass(frozen=True)
class BatchWorkerConfig:
    """Validated CLI settings for one batched Slurm array task."""

    params_path: Path
    output_directory: Path
    task_index: int
    task_count: int
    worker_count: int


def parse_worker_config() -> BatchWorkerConfig:
    """Parse and validate command-line arguments for one Slurm array task.

    Returns:
        BatchWorkerConfig: Validated paths, array task partition, and worker concurrency.

    Raises:
        ValueError: If task bounds or worker count are invalid.
    """
    parser = argparse.ArgumentParser(
        description="Run this Slurm array task's share of CSV parameter rows in parallel."
    )
    parser.add_argument("--params", type=Path, required=True, help="Path to parameter CSV file.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Folder for result files.")
    parser.add_argument(
        "--task-index",
        type=int,
        required=True,
        help="Zero-based Slurm array task index ($SLURM_ARRAY_TASK_ID).",
    )
    parser.add_argument(
        "--task-count",
        type=int,
        required=True,
        help="Total number of Slurm array tasks ($SLURM_ARRAY_TASK_COUNT).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Parallel worker processes inside this task ($SLURM_CPUS_PER_TASK). Defaults to 1.",
    )

    args = parser.parse_args()

    if args.task_count <= 0:
        raise ValueError(f"task_count must be positive, got {args.task_count}")

    if not 0 <= args.task_index < args.task_count:
        raise ValueError(
            f"task_index must be in [0, {args.task_count}), got {args.task_index}"
        )

    if args.workers <= 0:
        raise ValueError(f"workers must be positive, got {args.workers}")

    return BatchWorkerConfig(
        params_path=args.params,
        output_directory=args.output_dir,
        task_index=args.task_index,
        task_count=args.task_count,
        worker_count=args.workers,
    )


def load_assigned_cases(
    params_path: Path,
    *,
    task_index: int,
    task_count: int,
) -> list[SweepCase]:
    """Load the CSV rows assigned to ``task_index`` by round-robin striding.

    Row ``i`` (zero-based, excluding the header) belongs to task ``i % task_count``. Round-robin
    striding spreads sorted or clustered parameters evenly across array tasks so one task does not
    absorb every slow row.

    Args:
        params_path (Path): Path to the parameter CSV containing ``run_id``, ``region``, and
            ``seed`` columns.
        task_index (int): Zero-based index of this Slurm array task.
        task_count (int): Total number of tasks in the Slurm array.

    Returns:
        list[SweepCase]: Cases assigned to this task, preserving ``run_id`` and ``seed`` as
            strings.

    Raises:
        ValueError: If task bounds are invalid, required columns are missing, or an assigned row
            has a blank ``run_id`` or missing field.
    """
    if task_count <= 0:
        raise ValueError(f"task_count must be positive, got {task_count}")

    if not 0 <= task_index < task_count:
        raise ValueError(f"task_index must be in [0, {task_count}), got {task_index}")

    assigned_cases: list[SweepCase] = []

    with params_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing_columns = sorted(REQUIRED_PARAM_COLUMNS - fieldnames)

        if missing_columns:
            raise ValueError(
                f"Parameter CSV {params_path} is missing required columns: {missing_columns}"
            )

        for row_index, row in enumerate(reader):
            if row_index % task_count != task_index:
                continue

            run_id = (row["run_id"] or "").strip()
            region = row["region"]
            seed = row["seed"]

            if not run_id:
                raise ValueError(
                    f"Parameter CSV {params_path} row {row_index + 2} has an empty run_id"
                )

            if region is None or seed is None:
                raise ValueError(
                    f"Parameter CSV {params_path} row {row_index + 2} is missing region or seed"
                )

            assigned_cases.append(SweepCase(run_id=run_id, region=region, seed=seed))

    return assigned_cases


def write_case_result_if_missing(
    case: SweepCase,
    output_directory: Path,
    task_index: int,
) -> str:
    """Write ``result_<run_id>.txt`` atomically unless that result already exists.

    Existing result files are treated as completed and skipped without overwriting. Each new
    result is written to a PID-qualified sibling ``.tmp`` file and renamed into place so an
    interrupted or preempted worker never leaves a partial file at the final path.

    Args:
        case (SweepCase): Parameter record to execute and record.
        output_directory (Path): Existing directory where result files are written.
        task_index (int): Zero-based array task index recorded in the output and log message.

    Returns:
        str: Log line describing whether the case was skipped or finished.
    """
    output_path = output_directory / f"result_{case.run_id}.txt"

    if output_path.exists():
        return f"[task {task_index}] Skipping run_id={case.run_id} (already finished)"

    worker_pid = os.getpid()
    summary = (
        f"run_id={case.run_id}\n"
        f"region={case.region}\n"
        f"seed={case.seed}\n"
        f"task_index={task_index}\n"
        f"pid={worker_pid}\n"
        f"host={socket.gethostname()}\n"
    )

    temporary_path = output_path.with_name(f"{output_path.name}.{worker_pid}.tmp")

    try:
        temporary_path.write_text(summary, encoding="utf-8")
        temporary_path.replace(output_path)
    except BaseException:
        temporary_path.unlink(missing_ok=True)
        raise

    return (
        f"[task {task_index} pid {worker_pid}] Finished run_id={case.run_id} "
        f"(region={case.region}, seed={case.seed})"
    )


def run_assigned_cases(
    cases: list[SweepCase],
    *,
    output_directory: Path,
    task_index: int,
    worker_count: int,
) -> None:
    """Execute ``cases`` sequentially or across a process pool of size ``worker_count``.

    Args:
        cases (list[SweepCase]): Cases assigned to this Slurm array task.
        output_directory (Path): Existing directory where result files are written.
        task_index (int): Zero-based Slurm array task index.
        worker_count (int): Maximum number of parallel worker processes to run.
    """
    if worker_count == 1 or len(cases) <= 1:
        for case in cases:
            print(write_case_result_if_missing(case, output_directory, task_index))
        return

    with ProcessPoolExecutor(max_workers=min(worker_count, len(cases))) as executor:
        futures = [
            executor.submit(write_case_result_if_missing, case, output_directory, task_index)
            for case in cases
        ]

        for future in as_completed(futures):
            print(future.result())


def main() -> None:
    config = parse_worker_config()

    assigned_cases = load_assigned_cases(
        config.params_path,
        task_index=config.task_index,
        task_count=config.task_count,
    )

    config.output_directory.mkdir(parents=True, exist_ok=True)
    print(
        f"[task {config.task_index}/{config.task_count}] "
        f"Assigned {len(assigned_cases)} case(s) across {config.worker_count} worker(s)"
    )

    run_assigned_cases(
        assigned_cases,
        output_directory=config.output_directory,
        task_index=config.task_index,
        worker_count=config.worker_count,
    )


if __name__ == "__main__":
    main()
