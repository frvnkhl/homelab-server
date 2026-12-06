from unittest.mock import Mock

import pytest

from homelab_server.modules.storage import collector


def test_get_disk_capacity(monkeypatch):
    mock_disk_usage = Mock(side_effect=OSError("volume disconnected"))
    monkeypatch.setattr(collector.psutil, "disk_usage", mock_disk_usage)

    with pytest.raises(OSError, match="volume disconnected"):
        collector.get_disk_capacity("/")
