# External Sort Visualizer

External Sort Visualizer is a small educational app that demonstrates an external (k-way) merge
sort using a graphical animation. It includes an engine that performs external merge sort and a
Tkinter-based visualizer that renders the sort state (disk, RAM, runs, heap, and output) step-by-step.

**Quick summary:** open the GUI with `python main.py`, load a binary file of doubles, then press
`Start` to run the animated demo (small files) or let the engine run in performance mode for large files.

**Features**
- **Animated demo mode:** step-by-step visualization for small inputs (default demo limit: 20 elements).
- **Performance mode:** for large files the engine runs without animation and reports progress and timing.
- **K-way merge:** engine creates sorted runs on disk and performs a heap-backed k-way merge.
- **Interactive GUI:** controls for chunk size, animation speed, auto/step mode, progress, and logs.

**Requirements**
- **Python:** 3.8 or newer.
- **Standard library only:** uses `tkinter`, `heapq`, `struct`, etc. (no external pip packages required).

**Quick start**
1. Generate a sample binary file of doubles (example creates `sample.bin`):

```bash
python - <<'PY'
import struct, random
data = [random.random() * 100 for _ in range(15)]
with open("sample.bin", "wb") as f:
		for v in data:
				f.write(struct.pack("d", v))
print("Wrote sample.bin with", len(data), "numbers")
PY
```

2. Start the GUI:

```bash
python main.py
```

3. In the GUI: click `Browse` and select `sample.bin`, set `Chunk` (e.g. 5), then `Start`.

Notes:
- For inputs larger than the demo limit (default 20 elements) the app will run in performance mode
	(no animation) and write a sorted file named `sorted_output.bin`.

**Files / Project layout**
- `main.py`: application entry point and Tkinter GUI.
- `external_sort_engine.py`: external merge sort engine (demo & performance modes).
- `visualizer.py`: canvas-based animation and rendering helpers.
- `file_utils.py`: binary read/write helpers used by the engine.
- `ExternalSortVisualizer.spec`: PyInstaller spec used to build a standalone executable (optional).

**How it works (high-level)**
- Phase 1 — run generation: the engine reads `chunk_size` numbers into RAM, sorts them, and writes run files to
	a `temp/` directory.
- Phase 2 — k-way merge: the engine uses a heap to repeatedly extract the smallest element from the runs
	and writes them to the output. In demo mode every change is recorded as a frame in the timeline for
	animation; in performance mode only progress/timing/logs are reported.

**Configuration**
- Demo limit: adjustable in `main.py` where `ExternalSortEngine(demo_limit=20)` is constructed.

**Troubleshooting**
- If the GUI fails to start, ensure `tkinter` is available for your Python build (on some Linux/Python
	builds you may need to install a separate system package).
- If the animation seems slow, increase `Speed(ms)` or reduce the number of elements.
