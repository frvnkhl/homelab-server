from dataclasses import dataclass

import psutil


@dataclass
class ProcessSnapshot:
    username: str | None
    ppid: int | None
    name: str | None
    pid: int | None
    status: str | None
    rss_bytes: int | None
    created_at_epoch_seconds: float | None
    cpu_time_seconds: float | None


def get_processes():
    processes = psutil.process_iter(
        attrs=[
            "ppid",
            "name",
            "username",
            "status",
            "memory_info",
            "create_time",
            "cpu_times",
        ],
        ad_value=None,
    )

    return [
        ProcessSnapshot(
            username=process.info["username"],
            name=process.info["name"],
            ppid=process.info["ppid"],
            pid=process.pid,
            status=process.info["status"],
            rss_bytes=process.info["memory_info"].rss
            if process.info["memory_info"] is not None
            else None,
            created_at_epoch_seconds=process.info["create_time"],
            cpu_time_seconds=process.info["cpu_times"].user
            + process.info["cpu_times"].system
            if process.info["cpu_times"] is not None
            else None,
        )
        for process in processes
    ]


def calculate_process_cpu_percentage(
    before: ProcessSnapshot, after: ProcessSnapshot, elapsed_seconds: float
) -> float | None:
    if (
        elapsed_seconds <= 0
        or before.pid is None
        or before.pid != after.pid
        or before.created_at_epoch_seconds is None
        or before.created_at_epoch_seconds != after.created_at_epoch_seconds
    ):
        return None

    if after.cpu_time_seconds is None or before.cpu_time_seconds is None:
        return None

    return 100 * (after.cpu_time_seconds - before.cpu_time_seconds) / elapsed_seconds
