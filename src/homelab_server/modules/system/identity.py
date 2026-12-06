import platform
import time
from dataclasses import dataclass

import psutil


@dataclass
class SystemIdentity:
    hostname: str
    macos_version: str
    architecture: str


def get_system_identity() -> SystemIdentity:
    version = platform.mac_ver()[0]
    hostname = platform.node()
    architecture = platform.machine()

    sys_identity = SystemIdentity(hostname, version, architecture)
    return sys_identity


def calculate_uptime():
    boot_time = psutil.boot_time()
    uptime = time.time() - boot_time
    return boot_time, uptime
