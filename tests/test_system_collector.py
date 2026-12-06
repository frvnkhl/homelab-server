from types import SimpleNamespace

from homelab_server.modules.system import cpu, identity, memory


def test_calculate_uptime(monkeypatch):
    monkeypatch.setattr(identity.psutil, "boot_time", lambda: 1000.0)
    monkeypatch.setattr(identity.time, "time", lambda: 1090.0)
    boot_time, uptime = identity.calculate_uptime()
    assert uptime == 90
    assert boot_time == 1000


def test_calculate_cpu_utilization():
    before = [
        cpu.CpuTimeReading(busy_seconds=10.0, idle_seconds=30.0),
        cpu.CpuTimeReading(busy_seconds=20.0, idle_seconds=40.0),
    ]

    after = [
        cpu.CpuTimeReading(busy_seconds=11.0, idle_seconds=30.0),
        cpu.CpuTimeReading(busy_seconds=21.0, idle_seconds=43.0),
    ]

    expected_result = [100.0, 25.0]
    actual_result = cpu.calculate_cpu_utilization(before, after)

    assert actual_result == expected_result

    old_cpu_totals = cpu.sum_cpu_times(before)
    new_cpu_totals = cpu.sum_cpu_times(after)

    overall_cpu_utilization = cpu.utilization_between(old_cpu_totals, new_cpu_totals)

    assert overall_cpu_utilization == 40.0

    none_result = cpu.calculate_cpu_utilization(before, before)
    assert none_result == [None, None]


def test_get_memory_snapshot(monkeypatch):
    fake_virtual_memory = SimpleNamespace(total=1000, used=550, available=400, percent=60.0)
    fake_swap = SimpleNamespace(total=512, used=128)

    monkeypatch.setattr(memory.psutil, "virtual_memory", lambda: fake_virtual_memory)
    monkeypatch.setattr(memory.psutil, "swap_memory", lambda: fake_swap)

    memory_snapshot = memory.get_memory_snapshot()

    assert memory_snapshot.total_bytes == 1000
    assert memory_snapshot.used_bytes == 550
    assert memory_snapshot.available_bytes == 400
    assert memory_snapshot.utilization_percent == 60.0
    assert memory_snapshot.swap_total_bytes == 512
    assert memory_snapshot.swap_used_bytes == 128
