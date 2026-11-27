import sys
import psutil
import shutil

class ResourceCheckFailed(Exception):
    """Raised when system resources are insufficient."""
    pass


def check_memory(threshold_mb=500):
    """Raise ResourceCheckFailed if available memory is below threshold (MB)."""
    mem = psutil.virtual_memory()
    available_mb = mem.available / (1024 * 1024)

    if available_mb < threshold_mb:
        raise ResourceCheckFailed(
            f"Available memory {available_mb:.2f} MB is below threshold {threshold_mb} MB"
        )


def check_load(threshold=None):
    """Raise ResourceCheckFailed if CPU load is too high."""
    load1, load5, load15 = psutil.getloadavg()
    cpu_count = psutil.cpu_count(logical=True)

    if threshold is None:
        threshold = cpu_count * 1.2

    if load1 > threshold:
        raise ResourceCheckFailed(
            f"Load too high! 1-min avg: {load1:.2f}, threshold: {threshold}"
        )


def check_disk_usage(threshold_percent=10.0, path="/"):
    """Raise ResourceCheckFailed if disk free space is below threshold percent."""
    usage = shutil.disk_usage(path)
    free_percent = (usage.free / usage.total) * 100

    if free_percent < threshold_percent:
        raise ResourceCheckFailed(
            f"Available disk space ({free_percent:.2f}%) is below threshold ({threshold_percent}%)"
        )


def check_resources(mem_threshold_mb=500, load_threshold=None, disk_threshold_percent=10.0, disk_path="/"):
    """Run all resource checks and raise ResourceCheckFailed if any fail."""
    check_memory(mem_threshold_mb)
    check_load(load_threshold)
    check_disk_usage(disk_threshold_percent, disk_path)
