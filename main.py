"""
main.py

Graphical User Interface for External Merge Sort Visualization.

Features
--------
- Step-by-step animation mode
- Auto animation mode with speed control
- Performance mode for large files
- Progress bar display
- GUI log panel
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from external_sort_engine import ExternalSortEngine
from visualizer import ExternalSortVisualizer


class ExternalSortApp:
    """
    Main GUI application class.
    Manages user interaction and connects Engine with Visualizer.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("External Merge Sort Animation")
        self.root.geometry("1200x750")

        self.engine = ExternalSortEngine(demo_limit=20)
        self.timeline = []
        self.index = 0
        self.running = False

        self._setup_ui()

    # =====================================================
    # UI SETUP
    # =====================================================

    def _setup_ui(self):

        top = tk.Frame(self.root)
        top.pack()

        # File input
        self.file_entry = tk.Entry(top, width=60)
        self.file_entry.pack(side="left")

        tk.Button(top, text="Browse", command=self._browse).pack(side="left")

        # Chunk size
        tk.Label(top, text="Chunk:").pack(side="left")
        self.chunk_entry = tk.Entry(top, width=5)
        self.chunk_entry.insert(0, "5")
        self.chunk_entry.pack(side="left")

        # Controls
        tk.Button(top, text="Start", command=self.start).pack(side="left")
        tk.Button(top, text="Next", command=self.next_step).pack(side="left")
        tk.Button(top, text="Auto", command=self.auto).pack(side="left")
        tk.Button(top, text="Stop", command=self.stop).pack(side="left")

        # Speed
        tk.Label(top, text="Speed(ms):").pack(side="left")
        self.speed_entry = tk.Entry(top, width=5)
        self.speed_entry.insert(0, "800")
        self.speed_entry.pack(side="left")

        # ===== Visualization Area =====
        container = tk.Frame(self.root)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, bg="white")

        scrollbar = tk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.visualizer = ExternalSortVisualizer(self.canvas)

        # ===== Log Panel =====
        log_frame = tk.Frame(self.root)
        log_frame.pack(fill="x")

        tk.Label(log_frame, text="Log:").pack(anchor="w")

        self.log_text = tk.Text(
            log_frame,
            height=6,
            bg="#111",
            fg="#0f0"
        )
        self.log_text.pack(fill="x")

        # ===== Progress Bar =====
        self.progress = ttk.Progressbar(
            self.root,
            orient="horizontal",
            length=400,
            mode="determinate"
        )
        self.progress.pack(pady=5)

    # =====================================================
    # Logging & Progress
    # =====================================================

    def add_log(self, message):
        """Append message to GUI log panel."""
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")

    def update_progress(self, value):
        """Update progress bar (0–100)."""
        self.progress["value"] = value
        self.root.update_idletasks()

    # =====================================================
    # File Handling
    # =====================================================

    def _browse(self):
        file = filedialog.askopenfilename(
            filetypes=[("Binary files", "*.bin")]
        )
        if file:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, file)

    # =====================================================
    # Execution Control
    # =====================================================

    def start(self):
        """Start sorting process."""

        if not self.file_entry.get():
            messagebox.showerror("Error", "Select input file")
            return

        self.log_text.delete("1.0", tk.END)
        self.progress["value"] = 0

        chunk_size = int(self.chunk_entry.get())

        self.timeline = self.engine.run(
            self.file_entry.get(),
            chunk_size,
            log_callback=self.add_log,
            progress_callback=self.update_progress
        )

        # Performance mode
        if self.timeline is None:
            self.add_log("Sorting completed (performance mode).")
            messagebox.showinfo("Info", "File too large. Animation disabled.")
            return

        # Demo mode
        self.index = 0
        self.add_log("Animation ready.")
        self.next_step()

    def next_step(self):
        """Render next animation frame."""
        if self.index < len(self.timeline):
            state = self.timeline[self.index]
            self.visualizer.render(state)
            self.index += 1

    def auto(self):
        """Start automatic animation."""
        self.running = True
        self._loop()

    def _loop(self):
        if self.running and self.index < len(self.timeline):
            self.next_step()
            delay = int(self.speed_entry.get())
            self.root.after(delay, self._loop)

    def stop(self):
        """Stop automatic animation."""
        self.running = False


if __name__ == "__main__":
    root = tk.Tk()
    app = ExternalSortApp(root)
    root.mainloop()