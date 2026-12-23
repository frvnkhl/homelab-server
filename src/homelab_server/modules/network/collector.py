import socket
from dataclasses import dataclass
from ipaddress import ip_address, ip_network

import psutil

CGNAT_NETWORK = ip_network("100.64.0.0/10")

@dataclass
class NetworkInterface:
    name: str
    ipv4_addresses: list[str]
    ipv6_addresses: list[str]
    is_up: bool | None
    bytes_sent: int | None
    bytes_received: int | None
    is_tailscale_candidate: bool


@dataclass
class Listener:
    pid: int
    address_family: socket.AddressFamily
    local_address: str
    local_port: int
    process_name: str | None
    bind_scope: str


def get_network_interface():
    interfaces = []

    stats = psutil.net_if_stats()
    counters = psutil.net_io_counters(pernic=True)

    for name, addresses in psutil.net_if_addrs().items():
        ipv4 = [entry.address for entry in addresses if entry.family == socket.AF_INET]
        ipv6 = [entry.address for entry in addresses if entry.family == socket.AF_INET6]
        counter = counters.get(name)
        stat = stats.get(name)

        interfaces.append(
            NetworkInterface(
                name=name,
                ipv4_addresses=ipv4,
                ipv6_addresses=ipv6,
                bytes_sent=counter.bytes_sent if counter else None,
                bytes_received=counter.bytes_recv if counter else None,
                is_up=stat.isup if stat else None,
                is_tailscale_candidate=is_tailscale_candidate(ipv4)
            )
        )

    return interfaces


def get_tcp_listeners_for_process(pid: int):
    process = psutil.Process(pid)

    connections = process.net_connections(kind="tcp")

    listeners = [c for c in connections if c.status == psutil.CONN_LISTEN]

    if not listeners:
        return []

    def get_process_name() -> str | None:
        try:
            return process.name()
        except psutil.NoSuchProcess:
            return None
        except psutil.AccessDenied:
            return None

    name = get_process_name()

    return [
        Listener(
            pid=pid,
            address_family=listener.family,
            local_address=listener.laddr.ip,
            local_port=listener.laddr.port,
            process_name=name,
            bind_scope=classify_bind_address(listener.laddr.ip),
        )
        for listener in listeners
    ]


def classify_bind_address(ip: str):
    parsed_ip = ip_address(ip)

    if parsed_ip.is_loopback:
        return "loopback"

    return "wildcard" if parsed_ip.is_unspecified else "specific"


def get_tcp_listeners():
    pids = psutil.pids()

    tcp_listeners: list[Listener] = []
    skipped_pids: dict[int, str] = {}
    for pid in pids:
        try:
            listener = get_tcp_listeners_for_process(pid)
            tcp_listeners += listener
        except psutil.AccessDenied:
            skipped_pids[pid] = "access_denied"
        except psutil.NoSuchProcess:
            skipped_pids[pid] = "no_such_process"

    return tcp_listeners, skipped_pids

def is_tailscale_candidate(addresses: list[str]) -> bool:
    return any(ip_address(address) in CGNAT_NETWORK for address in addresses)
