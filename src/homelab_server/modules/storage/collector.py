from dataclasses import dataclass

import psutil


@dataclass
class MountedFileSystem:
    device: str
    mount_path: str
    filesystem_type: str


@dataclass
class DiskCapacity:
    total_bytes: int
    used_bytes: int
    available_bytes: int


@dataclass
class DiskIoCounter:
    disk_id: str
    read_bytes: int
    write_bytes: int


def get_disk_partitions():
    partitions = psutil.disk_partitions(all=True)

    return [
        MountedFileSystem(
            device=partition.device,
            mount_path=partition.mountpoint,
            filesystem_type=partition.fstype,
        )
        for partition in partitions
    ]


def get_disk_capacity(mount_path: str):
    disk = psutil.disk_usage(mount_path)

    return DiskCapacity(
        total_bytes=disk.total, used_bytes=disk.used, available_bytes=disk.free
    )


def get_disk_io_counters():
    io_counters = psutil.disk_io_counters(perdisk=True)

    if io_counters is None or io_counters == {}:
        return []

    return [
        DiskIoCounter(
            disk_id=key, read_bytes=value.read_bytes, write_bytes=value.write_bytes
        )
        for key, value in io_counters.items()
    ]
