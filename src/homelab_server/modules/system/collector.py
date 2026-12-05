import platform


def get_platform_machine():
    return platform.machine()


def get_mac_version():
    return platform.mac_ver()


def get_uname():
    return platform.uname()
