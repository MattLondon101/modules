import time
import psutil
import pynvml
from rich.console import Console
from rich.table import Table
from rich.live import Live

'''
monitors CPU, RAM, Disk, GPU
'''

# Initialize NVIDIA
pynvml.nvmlInit()
gpu_count = pynvml.nvmlDeviceGetCount()

console = Console()

def get_system_stats():
    cpu = psutil.cpu_percent(interval=None)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    gpu_stats = []
    for i in range(gpu_count):
        handle = pynvml.nvmlDeviceGetHandleByIndex(i)
        mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        gpu_stats.append({
            "id": i,
            "gpu": util.gpu,
            "mem_used": mem.used / 1e9,
            "mem_total": mem.total / 1e9,
            "mem_percent": mem.used / mem.total * 100
        })
    
    return cpu, ram, disk, gpu_stats

def create_table():
    cpu, ram, disk, gpu_stats = get_system_stats()
    
    table = Table(title="System & GPU Monitor")
    
    table.add_column("Resource", style="cyan", no_wrap=True)
    table.add_column("Usage", style="magenta")
    table.add_column("Percent", style="green", justify="right")
    
    # Add rows with percentages in the rightmost column
    table.add_row("CPU", f"{cpu:.2f}%", f"{cpu:>6.1f}%")
    table.add_row("RAM", f"{ram.used/1e9:.2f}/{ram.total/1e9:.2f} GB", f"{ram.percent:>6.1f}%")
    table.add_row("Disk", f"{disk.used/1e9:.2f}/{disk.total/1e9:.2f} GB", f"{disk.percent:>6.1f}%")
    
    for gpu in gpu_stats:
        table.add_row(f"GPU {gpu['id']}", f"{gpu['mem_used']:.2f}/{gpu['mem_total']:.2f} GB", f"{gpu['gpu']:>6.1f}%")
    
    return table

# Live dashboard
with Live(console=console, refresh_per_second=1) as live:
    while True:
        table = create_table()
        live.update(table)
        time.sleep(1)
