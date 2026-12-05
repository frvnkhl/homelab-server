from homelab_server.modules.system import collector


def test_calculate_uptime(monkeypatch):
    monkeypatch.setattr(collector.psutil, "boot_time", lambda: 1000.0)
    monkeypatch.setattr(collector.time, "time", lambda: 1090.0)
    boot_time, uptime = collector.calculate_uptime()
    assert uptime == 90
    assert boot_time == 1000
