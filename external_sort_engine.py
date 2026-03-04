"""
external_sort_engine.py

External Merge Sort Engine supporting:

1. Demo Mode (Animated)
   - Used for small files (<= demo_limit)
   - Records full timeline for visualization
   - Stores metadata for UI display

2. Performance Mode (No animation)
   - Used for large files
   - Reports progress
   - Measures runtime
   - Reports complexity

Binary format:
Each number stored as 8-byte double (struct 'd').
"""

import os
import heapq
import struct
import copy
import time
from file_utils import read_chunk, write_numbers


class ExternalSortEngine:
    """
    External Merge Sort engine.

    Parameters
    ----------
    demo_limit : int
        Maximum number of elements allowed for animation.
        Files larger than this switch to performance mode.
    """

    TEMP_FOLDER = "temp"

    def __init__(self, demo_limit=20):
        self.timeline = []
        self.demo_limit = demo_limit
        self.demo_mode = True

    # =====================================================
    # =============== Utility =============================
    # =====================================================

    def record(self, state):
        """Store deep copy of state for animation timeline."""
        self.timeline.append(copy.deepcopy(state))

    # =====================================================
    # =============== MAIN ENTRY ==========================
    # =====================================================

    def run(self,
            input_file,
            chunk_size,
            output_file="sorted_output.bin",
            log_callback=None,
            progress_callback=None):
        """
        Execute external merge sort.

        Parameters
        ----------
        input_file : str
            Path to input binary file.
        chunk_size : int
            Number of elements loaded into RAM at once.
        output_file : str
            Output sorted file path.
        log_callback : callable
            Function to display logs in GUI.
        progress_callback : callable
            Function to update progress bar.

        Returns
        -------
        list[dict] or None
            Timeline if demo mode else None.
        """

        self.timeline.clear()

        if not os.path.exists(self.TEMP_FOLDER):
            os.makedirs(self.TEMP_FOLDER)

        # ===== Load entire file (for demo decision + metadata) =====
        disk_data = []
        with open(input_file, "rb") as f:
            while True:
                b = f.read(8)
                if not b:
                    break
                disk_data.append(struct.unpack("d", b)[0])

        total_elements = len(disk_data)

        self.demo_mode = total_elements <= self.demo_limit

        if not self.demo_mode:
            return self._run_no_demo(
                input_file,
                chunk_size,
                output_file,
                total_elements,
                log_callback,
                progress_callback
            )

        # =====================================================
        # =================== DEMO MODE =======================
        # =====================================================

        state = {
            "phase": 1,
            "disk_data": disk_data,
            "ram": [],
            "runs": [],
            "heap": [],
            "output": [],
            "run_pointers": [],
            "highlight": None,
            "move": None,
            "meta": {
                "total_elements": total_elements,
                "chunk_size": chunk_size,
                "num_runs": 0
            }
        }

        self.record(state)

        run_files = []
        run_index = 0

        # ===== Phase 1: Run generation =====
        with open(input_file, "rb") as f:
            while True:
                chunk = read_chunk(f, chunk_size)
                if not chunk:
                    break

                # Load to RAM
                state["ram"] = chunk.copy()
                self.record(state)

                # Sort in RAM
                chunk.sort()
                state["ram"] = chunk.copy()
                self.record(state)

                # Write run to disk
                run_path = os.path.join(self.TEMP_FOLDER, f"run_{run_index}.bin")
                write_numbers(run_path, chunk)
                run_files.append(run_path)

                state["runs"].append(chunk.copy())
                state["ram"] = []
                run_index += 1
                state["meta"]["num_runs"] = run_index
                self.record(state)

        # ===== Phase 2: K-way merge =====
        state["phase"] = 2
        state["run_pointers"] = [0] * len(state["runs"])

        files = [open(r, "rb") for r in run_files]
        heap = []

        # Initialize heap
        for i, f in enumerate(files):
            b = f.read(8)
            if b:
                heapq.heappush(heap, (struct.unpack("d", b)[0], i))

        state["heap"] = [x[0] for x in heap]
        self.record(state)

        with open(output_file, "wb") as out:
            while heap:
                smallest, idx = heapq.heappop(heap)

                state["highlight"] = {"run": idx, "value": smallest}
                state["move"] = {"from_run": idx, "value": smallest}

                state["output"].append(smallest)
                state["run_pointers"][idx] += 1
                state["heap"] = [x[0] for x in heap]

                self.record(state)

                out.write(struct.pack("d", smallest))

                b = files[idx].read(8)
                if b:
                    heapq.heappush(heap, (struct.unpack("d", b)[0], idx))

                state["heap"] = [x[0] for x in heap]
                state["move"] = None
                self.record(state)

        # Cleanup
        for f in files:
            f.close()

        for r in run_files:
            os.remove(r)

        return self.timeline

    # =====================================================
    # ============== PERFORMANCE MODE =====================
    # =====================================================

    def _run_no_demo(self,
                     input_file,
                     chunk_size,
                     output_file,
                     total_elements,
                     log_callback,
                     progress_callback):
        """
        Execute external sort without animation.
        Used for large files.
        """

        start_time = time.perf_counter()
        run_files = []
        processed = 0

        if log_callback:
            log_callback("Mode: PERFORMANCE MODE")
            log_callback(f"Total elements: {total_elements}")
            log_callback(f"Chunk size: {chunk_size}")
            log_callback("Generating runs...")

        # ===== Phase 1: Run generation =====
        with open(input_file, "rb") as f:
            idx = 0
            while True:
                chunk = read_chunk(f, chunk_size)
                if not chunk:
                    break

                chunk.sort()
                path = os.path.join(self.TEMP_FOLDER, f"run_{idx}.bin")
                write_numbers(path, chunk)
                run_files.append(path)

                processed += len(chunk)
                idx += 1

                if progress_callback:
                    progress_callback(processed / total_elements * 50)

        num_runs = len(run_files)

        if log_callback:
            log_callback(f"{num_runs} runs created.")
            log_callback("Merging runs...")

        # ===== Phase 2: K-way merge =====
        files = [open(r, "rb") for r in run_files]
        heap = []

        for i, f in enumerate(files):
            b = f.read(8)
            if b:
                heapq.heappush(heap, (struct.unpack("d", b)[0], i))

        merged = 0

        with open(output_file, "wb") as out:
            while heap:
                smallest, idx = heapq.heappop(heap)
                out.write(struct.pack("d", smallest))
                merged += 1

                if progress_callback:
                    progress_callback(50 + merged / total_elements * 50)

                b = files[idx].read(8)
                if b:
                    heapq.heappush(heap, (struct.unpack("d", b)[0], idx))

        # Cleanup
        for f in files:
            f.close()

        for r in run_files:
            os.remove(r)

        end_time = time.perf_counter()
        elapsed = end_time - start_time

        if log_callback:
            log_callback(f"Merged {merged} elements.")
            log_callback(f"Execution time: {elapsed:.4f} seconds")
            log_callback(f"Complexity: O(n log k), k = {num_runs}")
            log_callback("Sorting finished successfully.")

        return None