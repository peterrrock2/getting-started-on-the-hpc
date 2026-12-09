import argparse
import csv
import socket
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
class WorkerConfig:
    """Validated CLI settings for one Slurm array task."""

    params_path: Path
    output_directory: Path
    task_index: int
    rows_per_task: int


def parse_worker_config() -> WorkerConfig:
    """Parse and validate command-line arguments for one array task.

    Returns:
        WorkerConfig: Validated paths, zero-based task index, and rows per task.

    Raises:
        ValueError: If ``task_index`` is negative or ``rows_per_task`` is not positive.
    """
    parser = argparse.ArgumentParser(
        description="Run one row (or a fixed batch of rows) from a CSV parameter table."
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
        "--rows-per-task",
        type=int,
        default=1,
        help="Number of consecutive CSV rows processed by each Slurm task. Defaults to 1.",
    )

    args = parser.parse_args()

    if args.task_index < 0:
        raise ValueError(f"task_index must be non-negative, got {args.task_index}")

    if args.rows_per_task <= 0:
        raise ValueError(f"rows_per_task must be positive, got {args.rows_per_task}")

    return WorkerConfig(
        params_path=args.params,
        output_directory=args.output_dir,
        task_index=args.task_index,
        rows_per_task=args.rows_per_task,
    )


def load_task_cases(
    params_path: Path,
    *,
    task_index: int,
    rows_per_task: int = 1,
) -> list[SweepCase]:
    """Load the consecutive CSV rows assigned to ``task_index``.

    Task ``k`` processes rows ``[k * rows_per_task, (k + 1) * rows_per_task)``. If the final
    task extends past the end of the CSV, only the remaining rows are returned.

    Args:
        params_path (Path): Path to the parameter CSV containing ``run_id``, ``region``,
            and ``seed`` columns.
        task_index (int): Zero-based index of this Slurm array task.
        rows_per_task (int, optional): Number of consecutive rows per task. Defaults to 1.

    Returns:
        list[SweepCase]: Cases assigned to this task, preserving ``run_id`` and ``seed`` as
            strings.

    Raises:
        ValueError: If task arguments are out of range, required columns are missing, or an
            assigned row has a blank ``run_id`` or missing field.
    """
    if task_index < 0:
        raise ValueError(f"task_index must be non-negative, got {task_index}")

    if rows_per_task <= 0:
        raise ValueError(f"rows_per_task must be positive, got {rows_per_task}")

    with params_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or ())
        missing_columns = sorted(REQUIRED_PARAM_COLUMNS - fieldnames)

        if missing_columns:
            raise ValueError(
                f"Parameter CSV {params_path} is missing required columns: {missing_columns}"
            )

        raw_rows = list(reader)

    start_row = task_index * rows_per_task
    end_row = min(start_row + rows_per_task, len(raw_rows))
    assigned_cases: list[SweepCase] = []

    for row_index in range(start_row, end_row):
        row = raw_rows[row_index]
        run_id = (row["run_id"] or "").strip()
        region = row["region"]
        seed = row["seed"]

        if not run_id:
            raise ValueError(f"Parameter CSV {params_path} row {row_index + 2} has an empty run_id")

        if region is None or seed is None:
            raise ValueError(
                f"Parameter CSV {params_path} row {row_index + 2} is missing region or seed"
            )

        assigned_cases.append(SweepCase(run_id=run_id, region=region, seed=seed))

    return assigned_cases


def write_case_result_if_missing(
    case: SweepCase,
    *,
    output_directory: Path,
    task_index: int,
) -> None:
    """Write ``result_<run_id>.txt`` atomically unless that result already exists.

    Existing result files are treated as completed and skipped without overwriting. Each new
    result is written to a sibling ``.tmp`` file and renamed into place so an interrupted or
    preempted task does not leave a partial file at the final path.

    Args:
        case (SweepCase): Parameter record to execute and record.
        output_directory (Path): Existing directory where result files are written.
        task_index (int): Zero-based array task index recorded in the output and logs.
    """
    output_path = output_directory / f"result_{case.run_id}.txt"

    if output_path.exists():
        print(f"[task {task_index}] Skipping run_id={case.run_id} (already finished)")
        return

    summary = (
        f"run_id={case.run_id}\n"
        f"region={case.region}\n"
        f"seed={case.seed}\n"
        f"task_index={task_index}\n"
        f"host={socket.gethostname()}\n"
    )

    temporary_path = output_path.with_name(f"{output_path.name}.tmp")

    try:
        temporary_path.write_text(summary, encoding="utf-8")
        temporary_path.replace(output_path)
    except BaseException:
        temporary_path.unlink(missing_ok=True)
        raise

    print(
        f"[task {task_index}] Finished run_id={case.run_id} "
        f"(region={case.region}, seed={case.seed})"
    )


def main() -> None:
    config = parse_worker_config()

    assigned_cases = load_task_cases(
        config.params_path,
        task_index=config.task_index,
        rows_per_task=config.rows_per_task,
    )

    config.output_directory.mkdir(parents=True, exist_ok=True)
    print(f"[task {config.task_index}] Assigned {len(assigned_cases)} case(s)")

    for case in assigned_cases:
        write_case_result_if_missing(
            case,
            output_directory=config.output_directory,
            task_index=config.task_index,
        )


if __name__ == "__main__":
    main()
