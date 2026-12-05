from homelab_server.modules.system import collector


def main() -> None:
    print("Hello from homelab-server!")
    machine = collector.get_platform_machine()
    print("Machine " + machine)
