import logging
import os
import time
from datetime import timedelta

from homelab_server.modules.system import collector


def main() -> None:
    logger = logging.getLogger(__name__)
    logging.basicConfig(level=os.getenv("HOMELAB_LOG_LEVEL", "INFO"))

    print("Hello from homelab-server!")
    sys_identity = collector.get_system_identity()
    logger.info("System %s", sys_identity)

    logical_cpu_count = collector.get_cpu_count()
    physical_cpu_count = collector.get_cpu_count(logical=False)

    logger.info("Logical CPU count %s", logical_cpu_count)
    logger.info("Physical CPU count %s", physical_cpu_count)

    boot_time, uptime = collector.calculate_uptime()
    parsed_uptime = timedelta(seconds=uptime)
    parsed_boot_time = time.ctime(boot_time)
    logger.info("System boot time %s", parsed_boot_time)
    logger.info("System uptime %s", parsed_uptime)

    cpu_utilization = collector.calculate_cpu_utilization()
    for i in range(len(cpu_utilization)):
        logger.info(f"CPU No {i + 1}\nUtilization: {cpu_utilization[i]}%")
