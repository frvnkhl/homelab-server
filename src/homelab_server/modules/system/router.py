import asyncio

from fastapi import APIRouter

from homelab_server.modules.system.cpu import calculate_cpu_utilization, read_cpu_times
from homelab_server.modules.system.identity import calculate_uptime, get_system_identity
from homelab_server.modules.system.schemas import SystemResponse

router = APIRouter(prefix="/system", tags=["system"])


@router.get("")
def get_system_info() -> SystemResponse:
    system_identity = get_system_identity()
    boot_time, uptime = calculate_uptime()

    return SystemResponse(
        hostname=system_identity.hostname,
        macos_version=system_identity.macos_version,
        architecture=system_identity.architecture,
        uptime_seconds=uptime,
        boot_time_epoch_seconds=boot_time,
    )


@router.get("/cpu")
async def get_cpu_utilization():
    cpu_before = read_cpu_times()
    await asyncio.sleep(1)
    cpu_after = read_cpu_times()

    return calculate_cpu_utilization(old_cpu_times=cpu_before, new_cpu_times=cpu_after)
