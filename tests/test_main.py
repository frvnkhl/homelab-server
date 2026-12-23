from fastapi.testclient import TestClient

from homelab_server.main import app
from homelab_server.modules.system import router
from homelab_server.modules.system.identity import SystemIdentity


def test_get_system_info(monkeypatch):
    identity = SystemIdentity(
        hostname="test-machine",
        macos_version="15.0",
        architecture="arm64",
    )

    monkeypatch.setattr(router, "get_system_identity", lambda: identity)
    monkeypatch.setattr(router, "calculate_uptime", lambda: (1000.0, 3600.0))

    with TestClient(app) as client:
        response = client.get("/api/v1/system")

    assert response.status_code == 200
    assert response.json() == {
        "hostname": "test-machine",
        "macos_version": "15.0",
        "architecture": "arm64",
        "uptime_seconds": 3600.0,
        "boot_time_epoch_seconds": 1000.0,
    }
