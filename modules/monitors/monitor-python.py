from textual.app import App
from textual.widgets import DataTable
import psutil

class PythonProcessMonitor(App):
    TITLE = "Live Python Processes"

    async def on_mount(self):
        # Create a scrollable DataTable
        self.table = DataTable()
        self.table.add_columns("PID", "User", "CPU %", "RAM %", "Command")
        await self.mount(self.table)

        # Refresh every second
        self.set_interval(1, self.refresh_table)

    def get_python_processes(self):
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'username', 'cmdline', 'cpu_percent', 'memory_percent']):
            try:
                if 'python' in proc.info['name'].lower() or any('python' in str(arg).lower() for arg in proc.info['cmdline']):
                    processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return processes

    def refresh_table(self):
        self.table.clear()
        for proc in self.get_python_processes():
            cmd = ' '.join(proc['cmdline']) if proc['cmdline'] else proc['name']
            self.table.add_row(
                str(proc['pid']),
                proc['username'],
                f"{proc['cpu_percent']:.1f}",
                f"{proc['memory_percent']:.1f}",
                cmd
            )

if __name__ == "__main__":
    app = PythonProcessMonitor()
    app.run()
