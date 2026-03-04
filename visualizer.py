"""
visualizer.py

Dynamic canvas-based visualization module
for External Merge Sort.

Features
--------
- Automatically adjusts layout based on number of runs
- Output always positioned below the last run
- Smooth animation for value movement (run → output)
- Heap rendered as binary tree on right side
- Scrollable canvas support
"""

import math


class ExternalSortVisualizer:
    """
    Responsible for rendering and animating
    the External Merge Sort state on a Tkinter Canvas.

    Layout Structure
    ----------------
    DISK
    RAM
    RUN 0
    RUN 1
    ...
    RUN N
    OUTPUT
    HEAP (right side)
    """

    BOX_WIDTH = 40
    BOX_HEIGHT = 40
    BOX_GAP = 10
    RUN_GAP_Y = 100

    def __init__(self, canvas):
        self.canvas = canvas

        # Enable mouse wheel scrolling
        self.canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(
                int(-1 * (e.delta / 120)),
                "units"
            )
        )

        self.run_positions = []
        self.last_output_y = 0

    # =====================================================
    # DRAW ARRAY
    # =====================================================

    def draw_array(self, data, x, y, title,
                   pointer=None,
                   highlight=None):
        """
        Draw a horizontal array of boxes.

        Parameters
        ----------
        data : list
            Array values.
        x, y : int
            Starting coordinates.
        title : str
            Label displayed above array.
        pointer : int
            Index pointer (for run pointer).
        highlight : float
            Highlight value (during merge).
        """

        # Title
        self.canvas.create_text(
            x, y - 25,
            text=title,
            font=("Arial", 12, "bold"),
            anchor="w"
        )

        for i, val in enumerate(data):

            box_x = x + i * (self.BOX_WIDTH + self.BOX_GAP)
            color = "lightblue"

            if highlight is not None and val == highlight:
                color = "red"

            # Box
            self.canvas.create_rectangle(
                box_x, y,
                box_x + self.BOX_WIDTH,
                y + self.BOX_HEIGHT,
                fill=color
            )

            # Value
            self.canvas.create_text(
                box_x + self.BOX_WIDTH / 2,
                y + self.BOX_HEIGHT / 2,
                text=f"{val:.1f}"
            )

            # Pointer arrow
            if pointer is not None and i == pointer:
                self.canvas.create_text(
                    box_x + self.BOX_WIDTH / 2,
                    y - 15,
                    text="▼",
                    fill="green"
                )

    # =====================================================
    # DRAW HEAP
    # =====================================================

    def draw_heap(self, heap, x, y):
        """
        Render heap as binary tree.
        """

        if not heap:
            return

        level_gap = 70
        node_gap = 60
        positions = {}

        for i, val in enumerate(heap):

            level = int(math.log2(i + 1))
            pos_level = i - (2**level - 1)
            nodes = 2**level
            offset = (nodes - 1) * node_gap / 2

            nx = x + pos_level * node_gap - offset
            ny = y + level * level_gap

            positions[i] = (nx, ny)

            # Node
            self.canvas.create_oval(
                nx - 20, ny - 20,
                nx + 20, ny + 20,
                fill="orange"
            )

            self.canvas.create_text(nx, ny, text=f"{val:.1f}")

            # Edge to parent
            if i > 0:
                px, py = positions[(i - 1) // 2]
                self.canvas.create_line(
                    px, py + 20,
                    nx, ny - 20
                )

    # =====================================================
    # ANIMATION
    # =====================================================

    def animate_move(self, start, end, value):
        """
        Animate value movement from run to output.
        """

        steps = 25
        dx = (end[0] - start[0]) / steps
        dy = (end[1] - start[1]) / steps

        circle = self.canvas.create_oval(
            start[0] - 15, start[1] - 15,
            start[0] + 15, start[1] + 15,
            fill="yellow"
        )

        text = self.canvas.create_text(
            start[0], start[1],
            text=f"{value:.1f}"
        )

        def step(i):
            if i < steps:
                self.canvas.move(circle, dx, dy)
                self.canvas.move(text, dx, dy)
                self.canvas.after(15, lambda: step(i + 1))
            else:
                self.canvas.delete(circle)
                self.canvas.delete(text)

        step(0)

    # =====================================================
    # MAIN RENDER
    # =====================================================

    def render(self, state):
        """
        Render a single animation frame.
        """

        # Clear canvas FIRST
        self.canvas.delete("all")
        self.run_positions.clear()

        base_x = 50
        current_y = 40

        # ======================
        # Metadata
        # ======================
        meta = state.get("meta", {})
        if meta:
            self.canvas.create_text(
                600, 20,
                text=f"Total: {meta['total_elements']} | "
                     f"Chunk: {meta['chunk_size']} | "
                     f"Runs: {meta['num_runs']}",
                font=("Arial", 12, "bold")
            )

        # ======================
        # DISK
        # ======================
        self.draw_array(
            state["disk_data"],
            base_x,
            current_y,
            "DISK"
        )

        current_y += self.RUN_GAP_Y

        # ======================
        # RAM
        # ======================
        self.draw_array(
            state["ram"],
            base_x,
            current_y,
            "RAM"
        )

        current_y += self.RUN_GAP_Y

        # ======================
        # RUNS
        # ======================
        for i, run in enumerate(state["runs"]):

            pointer = None
            highlight = None

            if state["run_pointers"]:
                pointer = state["run_pointers"][i]

            if state["highlight"] and state["highlight"]["run"] == i:
                highlight = state["highlight"]["value"]

            self.draw_array(
                run,
                base_x,
                current_y,
                f"RUN {i}",
                pointer,
                highlight
            )

            self.run_positions.append(current_y)
            current_y += self.RUN_GAP_Y

        # ======================
        # OUTPUT
        # ======================
        output_y = current_y + 20
        self.last_output_y = output_y

        self.draw_array(
            state["output"],
            base_x,
            output_y,
            "OUTPUT"
        )

        # ======================
        # HEAP
        # ======================
        self.draw_heap(
            state["heap"],
            900,
            150
        )

        # ======================
        # Animation Trigger
        # ======================
        if state["move"]:

            run_idx = state["move"]["from_run"]
            value = state["move"]["value"]

            if run_idx < len(self.run_positions):

                start_y = self.run_positions[run_idx]

                start = (
                    base_x + 100,
                    start_y + self.BOX_HEIGHT / 2
                )

                end = (
                    base_x + len(state["output"]) *
                    (self.BOX_WIDTH + self.BOX_GAP),
                    output_y + self.BOX_HEIGHT / 2
                )

                self.animate_move(start, end, value)

        # Update scroll region
        self.canvas.update_idletasks()
        self.canvas.config(scrollregion=self.canvas.bbox("all"))