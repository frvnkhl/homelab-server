import dataclasses
from types import SimpleNamespace

from homelab_server.modules.processes import collector

process_snapshot = collector.ProcessSnapshot(
    pid=42,
    cpu_time_seconds=0.5,
    username='tonystark',
    name='process',
    ppid=40,
    status='running',
    rss_bytes=18399232,
    created_at_epoch_seconds=1796488648.688305
)

def test_calculate_process_cpu_percentage():
    process_before = process_snapshot
    process_after = dataclasses.replace(process_snapshot, cpu_time_seconds = 0.75)

    process_cpu_percentage = collector.calculate_process_cpu_percentage(process_before, process_after, 1)

    assert process_cpu_percentage == 25.0

def test_get_processes(monkeypatch):
    fake_process = SimpleNamespace(
        pid=42,
        info={
            "ppid": 1,
            "name": "example",
            "username": "frank",
            "status": "sleeping",
            "memory_info": None,
            "create_time": 1000.0,
            "cpu_times": None,
        },
    )
    monkeypatch.setattr(
        collector.psutil, "process_iter", lambda **kwargs: iter([fake_process])
    )

    processes = collector.get_processes()

    assert len(processes) == 1
    assert processes[0].pid == 42
