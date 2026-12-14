from ipaddress import ip_address
import socket
from types import SimpleNamespace
from unittest.mock import Mock

import psutil

from homelab_server.modules.network import collector


def test_get_listeners_for_processes(monkeypatch):
    fake_process = Mock(spec=psutil.Process)
    fake_process.net_connections.return_value = [
        SimpleNamespace(
            status=psutil.CONN_LISTEN,
            family=socket.AF_INET,
            laddr=SimpleNamespace(ip="127.0.0.1", port=27017),
        ),
        SimpleNamespace(
            status=psutil.CONN_LISTEN,
            family=socket.AF_INET6,
            laddr=SimpleNamespace(ip="::1", port=27017),
        ),
    ]
    fake_process.name.side_effect = psutil.AccessDenied(pid=42)

    monkeypatch.setattr(collector.psutil, "Process", Mock(return_value=fake_process))

    result = collector.get_tcp_listeners_for_process(42)

    fake_process.name.assert_called_once()

    assert [listener.process_name for listener in result] == [None, None]
    assert [listener.bind_scope for listener in result] == ["loopback", "loopback"]

assert collector.classify_bind_address("0.0.0.0") == "wildcard"
