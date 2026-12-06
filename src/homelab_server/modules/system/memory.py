from dataclasses import dataclass

import psutil


@dataclass
class MemorySnapshot:
    total_bytes: int
    used_bytes: int
    available_bytes: int
    utilization_percent: float
    swap_total_bytes: int
    swap_used_bytes: int


def get_memory_snapshot():
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    return MemorySnapshot(
        total_bytes=memory.total,
        used_bytes=memory.used,
        available_bytes=memory.available,
        utilization_percent=memory.percent,
        swap_total_bytes=swap.total,
        swap_used_bytes=swap.used,
    )
