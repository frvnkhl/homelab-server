import logging
import os

from homelab_server.modules.system import collector


def main() -> None:
    logger = logging.getLogger(__name__)
    logging.basicConfig(level=os.getenv("HOMELAB_LOG_LEVEL", "INFO"))

    print("Hello from homelab-server!")
    machine = collector.get_platform_machine()
    logger.info("Machine %s", machine)
