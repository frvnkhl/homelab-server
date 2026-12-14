import getpass
import logging
import os
import time
from datetime import timedelta

from homelab_server.modules.network import collector as network_collector
from homelab_server.modules.processes import collector as processes_collector
from homelab_server.modules.storage import collector as storage_collector
from homelab_server.modules.system import cpu, identity, memory


def main() -> None:
    logger = logging.getLogger(__name__)
    logging.basicConfig(level=os.getenv("HOMELAB_LOG_LEVEL", "INFO"))

    print("Hello from homelab-server!")
    sys_identity = identity.get_system_identity()
    logger.info("System %s", sys_identity)

    logical_cpu_count = cpu.get_cpu_count()
    physical_cpu_count = cpu.get_cpu_count(logical=False)

    logger.info("Logical CPU count %s", logical_cpu_count)
    logger.info("Physical CPU count %s", physical_cpu_count)

    boot_time, uptime = identity.calculate_uptime()
    parsed_uptime = timedelta(seconds=uptime)
    parsed_boot_time = time.ctime(boot_time)
    logger.info("System boot time %s", parsed_boot_time)
    logger.info("System uptime %s", parsed_uptime)

    sample_interval_seconds = 1.0
    old_cpu_times = cpu.read_cpu_times()
    processes_before_at = time.monotonic()
    processes_before = processes_collector.get_processes()
    time.sleep(sample_interval_seconds)
    new_cpu_times = cpu.read_cpu_times()
    processes_after_at = time.monotonic()
    processes_after = processes_collector.get_processes()
    elapsed_seconds = processes_after_at - processes_before_at

    cpu_utilization = cpu.calculate_cpu_utilization(old_cpu_times, new_cpu_times)
    for i in range(len(cpu_utilization)):
        value = cpu_utilization[i]
        display = "unavailable" if value is None else f"{value:.1f}%"

        logger.info(f"CPU No {i + 1}\nUtilization: {display}")

    load_averages = cpu.get_load_averages()
    logger.info(
        f"Load averages: \n1m: {load_averages[0]} \n5m: {load_averages[1]} \n15m: {load_averages[2]}"
    )

    before = cpu.sum_cpu_times(old_cpu_times)
    after = cpu.sum_cpu_times(new_cpu_times)

    overall_cpu_utilization = cpu.utilization_between(before, after)
    display = (
        "unavailable"
        if overall_cpu_utilization is None
        else f"{overall_cpu_utilization:.1f}%"
    )

    logger.info(f"Overall cpu utilization: {display}")

    memory_snapshot = memory.get_memory_snapshot()
    logger.info(f"Memory snapshot {memory_snapshot}")

    disk_partitions = storage_collector.get_disk_partitions()
    logger.info(f"Disk partitions {disk_partitions}")

    media_disk_capacity = storage_collector.get_disk_capacity("/Volumes/Media")
    logger.info(f"/Media disk capacity: {media_disk_capacity}")

    disk_io_counters = storage_collector.get_disk_io_counters()
    logger.info(f"Disk I/O counters {disk_io_counters}")

    before_by_pid = {process.pid: process for process in processes_before}
    logger.info("Found %s processes", len(processes_after))
    user = getpass.getuser()

    def filter_process(process: processes_collector.ProcessSnapshot):
        return process.username == user

    filtered_processes = filter(filter_process, processes_after)
    top_processes = sorted(
        filtered_processes,
        key=lambda process: process.rss_bytes or 0,
        reverse=True,
    )[:5]

    for after in top_processes:
        before = before_by_pid.get(after.pid)
        percent = (
            None
            if before is None
            else processes_collector.calculate_process_cpu_percentage(
                before, after, elapsed_seconds
            )
        )
        display = "unavailable" if percent is None else f"{percent:.1f}%"
        logger.info("Process %s (%s) CPU: %s", after.pid, after.name, display)

        network_interface = network_collector.get_network_interface()
        logger.info(f"Network interface {network_interface}")

    listeners = network_collector.get_tcp_listeners_for_process(1242)
    logger.info(f"listener for 1242 {listeners}")

    tcp_listeners, skipped_pids = network_collector.get_tcp_listeners()
    logger.info(f"TCP listeners: {tcp_listeners}")
    logger.info(f"Skipped pids: {skipped_pids}")
