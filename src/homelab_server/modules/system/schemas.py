from pydantic import BaseModel

class SystemResponse(BaseModel):
    hostname: str
    macos_version: str
    architecture: str
    uptime_seconds: float
    boot_time_epoch_seconds: float
