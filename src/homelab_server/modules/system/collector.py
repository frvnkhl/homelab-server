import platform
import time
from dataclasses import dataclass

import psutil


@dataclass
class SystemIdentity:
    hostname: str
    macos_version: str
    architecture: str


@dataclass
class CpuTimeReading:
    busy_seconds: float
    idle_seconds: float


def get_system_identity() -> SystemIdentity:
    version = platform.mac_ver()[0]
    hostname = platform.node()
    architecture = platform.machine()

    sys_identity = SystemIdentity(hostname, version, architecture)
    return sys_identity


def get_cpu_count(logical: bool = True) -> int | None:
    return psutil.cpu_count(logical=logical)


def calculate_uptime():
    boot_time = psutil.boot_time()
    uptime = time.time() - boot_time
    return boot_time, uptime


def read_cpu_times() -> list[CpuTimeReading]:
    return [
        CpuTimeReading(
            busy_seconds=reading.user + reading.nice + reading.system,
            idle_seconds=reading.idle,
        )
        for reading in psutil.cpu_times(percpu=True)
    ]


def utilization_between(before: CpuTimeReading, after: CpuTimeReading) -> float:
    busy_change = after.busy_seconds - before.busy_seconds
    idle_change = after.idle_seconds - before.idle_seconds
    return 100 * busy_change / (busy_change + idle_change)


def calculate_cpu_utilization():
    old_cpu_times = read_cpu_times()
    time.sleep(1)
    new_cpu_times = read_cpu_times()

    return [
        utilization_between(before, after)
        for before, after in zip(old_cpu_times, new_cpu_times, strict=True)
    ]
