import os
from dataclasses import dataclass

import psutil


@dataclass
class CpuTimeReading:
    busy_seconds: float
    idle_seconds: float


def get_cpu_count(logical: bool = True) -> int | None:
    return psutil.cpu_count(logical=logical)


def read_cpu_times() -> list[CpuTimeReading]:
    return [
        CpuTimeReading(
            busy_seconds=reading.user + reading.nice + reading.system,
            idle_seconds=reading.idle,
        )
        for reading in psutil.cpu_times(percpu=True)
    ]


def utilization_between(before: CpuTimeReading, after: CpuTimeReading) -> float | None:
    if (
        before.busy_seconds == after.busy_seconds
        and before.idle_seconds == after.idle_seconds
    ):
        return None

    busy_change = after.busy_seconds - before.busy_seconds
    idle_change = after.idle_seconds - before.idle_seconds
    return 100 * busy_change / (busy_change + idle_change)


def calculate_cpu_utilization(
    old_cpu_times: list[CpuTimeReading], new_cpu_times: list[CpuTimeReading]
):
    return [
        utilization_between(before, after)
        for before, after in zip(old_cpu_times, new_cpu_times, strict=True)
    ]


def sum_cpu_times(readings: list[CpuTimeReading]) -> CpuTimeReading:
    busy_seconds = sum([r.busy_seconds for r in readings])
    idle_seconds = sum([r.idle_seconds for r in readings])

    return CpuTimeReading(busy_seconds, idle_seconds)


def get_load_averages():
    return os.getloadavg()
