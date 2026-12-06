import socket
from dataclasses import dataclass

import psutil


@dataclass
class NetworkInterface:
    name: str
    ipv4_addresses: list[str]
    ipv6_addresses: list[str]


def get_network_interface():
    interfaces = []
    for name, addresses in psutil.net_if_addrs().items():
        ipv4 = [entry.address for entry in addresses if entry.family == socket.AF_INET]
        ipv6 = [entry.address for entry in addresses if entry.family == socket.AF_INET6]

        interfaces.append(
            NetworkInterface(name=name, ipv4_addresses=ipv4, ipv6_addresses=ipv6)
        )

    return interfaces
