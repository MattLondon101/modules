import psutil
import shutil

'''
python ./utils/check_for_memory_checks.py
'''

print("CPU cores:", psutil.cpu_count(logical=True))
print("Load avg (1,5,15):", psutil.getloadavg())

mem = psutil.virtual_memory()
print(f"Total RAM: {mem.total / 1024**3:.1f} GB")
print(f"Available RAM: {mem.available / 1024**3:.1f} GB")

disk = shutil.disk_usage("/")
print(f"Disk free: {disk.free / 1024**3:.1f} GB")
print(f"Disk free %: {(disk.free / disk.total)*100:.1f}%")
