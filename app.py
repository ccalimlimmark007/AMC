import tkinter as tk
from tkinter import messagebox, ttk
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import euler
import bisection
import newton
import secant




class SolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Numerical Methods Solver with Visual Graph")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)

        # Track the active user math expression for infinite line zoom updates
        self.current_f = None
        self.euler_f   = None   # f(x, y) for Euler — separate from root-finder f(x)

        # --- Layout Frames ---
        # Left Panel: Fixed width just for inputs
        self.left_panel = tk.Frame(root, padx=15, pady=15, width=280)
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)  # Prevents text/buttons from stretching the panel

        # Right Panel: Will hold Graph (Top) and Iterations (Bottom)
        self.right_panel = tk.Frame(root, padx=15, pady=15)
        self.right_panel.pack(side="right", fill="both", expand=True)

        # ------------------------------------------------------------------ #
        #  Method Selector                                                     #
        # ------------------------------------------------------------------ #
        method_frame = tk.LabelFrame(self.left_panel, text=" Method ", padx=10, pady=8)
        method_frame.pack(fill="x", pady=(0, 8))

        self.method_var = tk.StringVar(value="Bisection")
        method_options = ["Bisection", "Newton's", "Secant", "Euler's"]
        self.method_menu = ttk.Combobox(
            method_frame,
            textvariable=self.method_var,
            values=method_options,
            state="readonly",
            font=("Helvetica", 10)
        )
        self.method_menu.pack(fill="x")
        # Rebuild the dynamic input section whenever the selection changes
        self.method_menu.bind("<<ComboboxSelected>>", lambda e: self._refresh_inputs())

        # ------------------------------------------------------------------ #
        #  Parameters LabelFrame — contents are rebuilt dynamically           #
        # ------------------------------------------------------------------ #
        self.input_frame = tk.LabelFrame(self.left_panel, text=" Parameters ", padx=10, pady=10)
        self.input_frame.pack(fill="x", pady=(0, 10))

        # All individual entry widgets are created once and stored here.
        # _refresh_inputs() shows/hides the right ones per method.
        self._build_all_inputs()

        # Show the correct set for the default method (Bisection)
        self._refresh_inputs()

        # ------------------------------------------------------------------ #
        #  Calculate button                                                    #
        # ------------------------------------------------------------------ #
        self.solve_btn = tk.Button(
            self.left_panel,
            text="Calculate & Plot",
            command=self.calculate,
            bg="#4CAF50",
            fg="white",
            font=('Helvetica', 11, 'bold'),
            cursor="hand2",
            pady=6
        )
        self.solve_btn.pack(fill="x", pady=5)

        # ------------------------------------------------------------------ #
        #  Right Panel — Graph (top) + Iteration table (bottom)               #
        # ------------------------------------------------------------------ #
        graph_frame = tk.LabelFrame(
            self.right_panel,
            text=" Visualization (Scroll to Zoom) ",
            padx=5, pady=5
        )
        graph_frame.pack(side="top", fill="both", expand=True, pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 4.5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Connect the mouse scroll wheel event to our zoom function
        self.canvas.mpl_connect('scroll_event', self.zoom_market_plane)

        table_frame = tk.LabelFrame(
            self.right_panel,
            text=" Iteration History ",
            padx=5, pady=5
        )
        table_frame.pack(side="bottom", fill="both", expand=True)

        # Added a single scrollbar because text output can easily overflow vertically
        scrollbar = tk.Scrollbar(table_frame)
        scrollbar.pack(side="right", fill="y")

        self.text_output = tk.Text(
            table_frame,
            font=("Courier New", 10),
            wrap="none",
            yscrollcommand=scrollbar.set,
            bg="#fcfcfc"
        )
        self.text_output.pack(fill="both", expand=True)
        scrollbar.config(command=self.text_output.yview)

    # ---------------------------------------------------------------------- #
    #  Input Builder — creates every possible widget once, hidden by default  #
    # ---------------------------------------------------------------------- #
    def _make_row(self, label_text, default_value):
        """Creates a label + entry pair inside input_frame and returns the Entry."""
        lbl = tk.Label(self.input_frame, text=label_text)
        ent = tk.Entry(self.input_frame, font=("Helvetica", 10))
        ent.insert(0, default_value)
        # Store the label alongside the entry so we can show/hide both together
        ent._label = lbl
        return ent

    def _build_all_inputs(self):
        """
        Builds every possible input widget once.
        They are packed/unpacked by _refresh_inputs() — never recreated.
        """
        # --- Shared across root-finding methods ---
        self.eq_entry        = self._make_row("Function f(x):",    "x**3 - x - 2")
        self.tol_entry       = self._make_row("Tolerance:",        "1e-6")
        self.precision_entry = self._make_row("Decimal Precision:", "6")
        self.iter_entry      = self._make_row("Max Iterations:",   "20")

        # --- Bisection only ---
        self.a_entry = self._make_row("Left Bound (a):", "1")
        self.b_entry = self._make_row("Right Bound (b):", "2")

        # --- Newton only ---
        self.x0_entry = self._make_row("Initial Guess x0:", "1.0")

        # --- Secant only ---
        self.x0s_entry = self._make_row("First Guess x0:",  "1.0")
        self.x1s_entry = self._make_row("Second Guess x1:", "2.0")

        # --- Euler only ---
        self.euler_eq_entry    = self._make_row("Equation dy/dx:", "x + y")
        self.euler_x0_entry    = self._make_row("Initial x0:",     "0.0")
        self.euler_y0_entry    = self._make_row("Initial y0:",     "1.0")
        self.euler_xend_entry  = self._make_row("End value x_end:", "2.0")
        self.euler_h_entry     = self._make_row("Step size h:",    "0.1")

    def _show_entry(self, entry):
        """Packs the label and entry for a given widget."""
        entry._label.pack(anchor="w")
        entry.pack(pady=(2, 8), fill="x")

    def _hide_entry(self, entry):
        """Removes the label and entry from layout without destroying them."""
        entry._label.pack_forget()
        entry.pack_forget()

    def _refresh_inputs(self):
        """
        Hides all dynamic widgets then shows only the ones relevant
        to the currently selected method. Shared widgets always show.
        """
        method = self.method_var.get()

        # Hide every possible widget first for a clean slate
        for ent in [
            self.eq_entry, self.tol_entry, self.precision_entry, self.iter_entry,
            self.a_entry, self.b_entry,
            self.x0_entry,
            self.x0s_entry, self.x1s_entry,
            self.euler_eq_entry, self.euler_x0_entry, self.euler_y0_entry,
            self.euler_xend_entry, self.euler_h_entry,
        ]:
            self._hide_entry(ent)

        if method == "Euler's":
            # Euler has its own completely separate input set
            self._show_entry(self.euler_eq_entry)
            self._show_entry(self.euler_x0_entry)
            self._show_entry(self.euler_y0_entry)
            self._show_entry(self.euler_xend_entry)
            self._show_entry(self.euler_h_entry)
        else:
            # Root-finding methods share: equation, method-specific bounds, tol, precision, max iter
            self._show_entry(self.eq_entry)

            if method == "Bisection":
                self._show_entry(self.a_entry)
                self._show_entry(self.b_entry)

            elif method == "Newton's":
                self._show_entry(self.x0_entry)

            elif method == "Secant":
                self._show_entry(self.x0s_entry)
                self._show_entry(self.x1s_entry)

            # Always show at the bottom for root-finding methods
            self._show_entry(self.tol_entry)
            self._show_entry(self.precision_entry)
            self._show_entry(self.iter_entry)

    # ---------------------------------------------------------------------- #
    #  Scroll Zoom — unchanged from original                                  #
    # ---------------------------------------------------------------------- #
    def zoom_market_plane(self, event):
        """Handles scroll zoom dynamically centered on mouse with infinite line generation."""
        if event.inaxes is None:
            return

        # Euler uses a fixed polyline — zoom still works, just no infinite redraw
        if self.current_f is None:
            ax = event.inaxes
            cur_xlim = ax.get_xlim()
            cur_ylim = ax.get_ylim()
            xdata, ydata = event.xdata, event.ydata
            scale_factor = 1 / 1.15 if event.button == 'up' else 1.15
            new_width  = (cur_xlim[1] - cur_xlim[0]) * scale_factor
            new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor
            rel_x = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
            rel_y = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])
            ax.set_xlim([xdata - new_width  * (1 - rel_x), xdata + new_width  * rel_x])
            ax.set_ylim([ydata - new_height * (1 - rel_y), ydata + new_height * rel_y])
            self.canvas.draw()
            return

        ax = event.inaxes
        cur_xlim = ax.get_xlim()
        cur_ylim = ax.get_ylim()

        xdata = event.xdata
        ydata = event.ydata

        if event.button == 'up':
            scale_factor = 1 / 1.15   # Zoom in
        elif event.button == 'down':
            scale_factor = 1.15       # Zoom out
        else:
            scale_factor = 1.0        # Fallback

        new_width  = (cur_xlim[1] - cur_xlim[0]) * scale_factor
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor

        rel_x = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
        rel_y = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])

        new_xlim = [xdata - new_width  * (1 - rel_x), xdata + new_width  * rel_x]
        new_ylim = [ydata - new_height * (1 - rel_y), ydata + new_height * rel_y]

        ax.set_xlim(new_xlim)
        ax.set_ylim(new_ylim)

        # Regenerate line points for the current view limits to make the curve infinite
        for line in ax.get_lines():
            if line.get_label() == 'f(x)':
                x_new = np.linspace(new_xlim[0], new_xlim[1], 500)
                y_new = np.array([self.current_f(val) for val in x_new])
                line.set_data(x_new, y_new)
                break

        self.canvas.draw()

    # ---------------------------------------------------------------------- #
    #  Calculate — reads inputs, routes to correct method, prints table       #
    # ---------------------------------------------------------------------- #
    def calculate(self):
        self.text_output.delete('1.0', tk.END)
        method = self.method_var.get()

        try:
            # ---- Euler's Method — completely separate input path ---------------
            if method == "Euler's":
                eq_str = self.euler_eq_entry.get().strip()
                x0     = float(self.euler_x0_entry.get())
                y0     = float(self.euler_y0_entry.get())
                x_end  = float(self.euler_xend_entry.get())
                h      = float(self.euler_h_entry.get())

                # Build f(x, y) — validates expression immediately
                f_xy = euler.build_function(eq_str)

                # Store a lambda of x only (fixing y=0) so zoom can redraw the
                # slope-field reference line. We store the actual solution points
                # separately for the zoom redraw via self.euler_solution.
                self.current_f = None   # disable root-finder zoom path
                self.euler_f   = f_xy  # keep for zoom redraw

                final_y, converged, steps_done, rows, msg = euler.solve(
                    f_xy, x0, y0, x_end, h
                )

                self._print_euler_table(rows)

                self.text_output.insert(tk.END, f"\n{msg}\n")

                self.plot_euler(f_xy, x0, y0, x_end, h, rows)
                return

            # ---- Root-finding methods — shared input path ---------------------
            eq_str    = self.eq_entry.get().strip()
            tol       = float(self.tol_entry.get())
            max_iter  = int(self.iter_entry.get())
            precision = int(self.precision_entry.get())

            # Shared validation
            if tol <= 0:      raise ValueError("Tolerance must be positive.")
            if max_iter <= 0: raise ValueError("Max iterations must be positive.")
            if precision < 0: raise ValueError("Precision must be >= 0.")

            fmt = f".{precision}f"

            # Safe math environment for eval
            safe_dict = {
                "x": 0,
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "exp": math.exp, "log": math.log, "sqrt": math.sqrt,
                "pi": math.pi,   "e": math.e,
            }
            self.current_f = lambda x: eval(eq_str, {**safe_dict, "x": x})

            # ---- Route to the selected method --------------------------------
            if method == "Bisection":
                a = float(self.a_entry.get())
                b = float(self.b_entry.get())
                if a >= b:
                    raise ValueError("Left bound (a) must be less than right bound (b).")

                root, converged, iters, rows, msg = bisection.solve(
                    self.current_f, a, b, tol, max_iter, precision
                )
                self._print_bisection_table(rows, fmt, precision)
                plot_ref = (a, b)

            elif method == "Newton's":
                x0 = float(self.x0_entry.get())

                root, converged, iters, rows, msg = newton.solve(
                    self.current_f, x0, tol, max_iter, precision
                )
                self._print_newton_table(rows, fmt, precision)
                plot_ref = (x0, None)

            elif method == "Secant":
                x0 = float(self.x0s_entry.get())
                x1 = float(self.x1s_entry.get())
                if x0 == x1:
                    raise ValueError("x0 and x1 must be different values.")

                root, converged, iters, rows, msg = secant.solve(
                    self.current_f, x0, x1, tol, max_iter, precision
                )
                self._print_secant_table(rows, fmt, precision)
                plot_ref = (x0, x1)

            # ---- Shared result footer ----------------------------------------
            self.text_output.insert(tk.END, f"\n{msg}\n")
            self.text_output.insert(tk.END, f"Final Root Approximation: {root:{fmt}}\n")

            self.plot_graph(self.current_f, plot_ref, root, precision, method)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid Input:\n{e}")

    # ---------------------------------------------------------------------- #
    #  Table Printers                                                          #
    # ---------------------------------------------------------------------- #
    def _print_bisection_table(self, rows, fmt, precision):
        col_w  = precision + 8
        header = (
            f"{'Iter':<5} | {'a':<{col_w}} | {'b':<{col_w}} | "
            f"{'c (Mid)':<{col_w}} | {'f(c)':<{col_w}}\n"
        )
        sep = "-" * len(header) + "\n"
        self.text_output.insert(tk.END, header + sep)

        for r in rows:
            row = (
                f"{r['iter']:<5} | {r['a']:<{col_w}{fmt}} | {r['b']:<{col_w}{fmt}} | "
                f"{r['c']:<{col_w}{fmt}} | {r['fc']:<{col_w}{fmt}}\n"
            )
            self.text_output.insert(tk.END, row)

    def _print_newton_table(self, rows, fmt, precision):
        col_w  = precision + 8
        fpx_label = "f'(x)"
        header = (
            f"{'Iter':<5} | {'x':<{col_w}} | {'f(x)':<{col_w}} | "
            f"{fpx_label:<{col_w}} | {'x_new':<{col_w}}\n"
        )
        sep = "-" * len(header) + "\n"
        self.text_output.insert(tk.END, header + sep)

        for r in rows:
            row = (
                f"{r['iter']:<5} | {r['x']:<{col_w}{fmt}} | {r['fx']:<{col_w}{fmt}} | "
                f"{r['fpx']:<{col_w}{fmt}} | {r['x_new']:<{col_w}{fmt}}\n"
            )
            self.text_output.insert(tk.END, row)

    def _print_secant_table(self, rows, fmt, precision):
        col_w  = precision + 8
        header = (
            f"{'Iter':<5} | {'x0':<{col_w}} | {'x1':<{col_w}} | "
            f"{'f(x0)':<{col_w}} | {'f(x1)':<{col_w}} | {'x2 (new)':<{col_w}}\n"
        )
        sep = "-" * len(header) + "\n"
        self.text_output.insert(tk.END, header + sep)

        for r in rows:
            row = (
                f"{r['iter']:<5} | {r['x0']:<{col_w}{fmt}} | {r['x1']:<{col_w}{fmt}} | "
                f"{r['fx0']:<{col_w}{fmt}} | {r['fx1']:<{col_w}{fmt}} | "
                f"{r['x2']:<{col_w}{fmt}}\n"
            )
            self.text_output.insert(tk.END, row)

    def _print_euler_table(self, rows, precision=6):
        """Monospaced iteration log for Euler — matches the style of the other table printers."""
        col_w  = precision + 8
        fmt    = f".{precision}f"
        header = (
            f"{'Step':<5} | {'x':<{col_w}} | {'y':<{col_w}} | "
            f"{'slope':<{col_w}} | {'y_next':<{col_w}} | {'|Δy|':<{col_w}}\n"
        )
        sep = "-" * len(header) + "\n"
        self.text_output.insert(tk.END, header + sep)

        for r in rows:
            row = (
                f"{r['n']:<5} | {r['x']:<{col_w}{fmt}} | {r['y']:<{col_w}{fmt}} | "
                f"{r['slope']:<{col_w}{fmt}} | {r['y_next']:<{col_w}{fmt}} | "
                f"{r['delta_y']:<{col_w}{fmt}}\n"
            )
            self.text_output.insert(tk.END, row)

    # ---------------------------------------------------------------------- #
    #  Plot — preserves all original logic, adapts title and markers          #
    # ---------------------------------------------------------------------- #
    def plot_graph(self, f, plot_ref, root, precision, method):
        self.ax.clear()

        # Determine a sensible x-range based on what reference points we have
        ref_points = [p for p in plot_ref if p is not None]
        if len(ref_points) == 2:
            lo, hi = min(ref_points), max(ref_points)
        else:
            lo = hi = ref_points[0]

        if lo == hi:
            lo, hi = lo - 1, hi + 1

        padding = max(1, (hi - lo) * 0.5)
        x = np.linspace(lo - padding, hi + padding, 500)
        y = np.array([f(val) for val in x])

        self.ax.plot(x, y, linewidth=2, color='#1f77b4', label='f(x)')
        self.ax.axhline(0, color='black', linewidth=0.8, linestyle='-')
        self.ax.axvline(0, color='black', linewidth=0.8, linestyle='-')

        # Method-specific visual markers
        if method == "Bisection":
            a, b = plot_ref
            self.ax.axvspan(a, b, alpha=0.1, color='g', label='Initial Interval [a, b]')
            self.ax.axvline(a, color='g', linestyle='--', alpha=0.7, label='a')
            self.ax.axvline(b, color='r', linestyle='--', alpha=0.7, label='b')

        elif method == "Newton's":
            x0 = plot_ref[0]
            self.ax.axvline(x0, color='orange', linestyle='--', alpha=0.7, label='x0 (initial guess)')

        elif method == "Secant":
            x0, x1 = plot_ref
            self.ax.axvline(x0, color='orange', linestyle='--', alpha=0.7, label='x0')
            self.ax.axvline(x1, color='purple', linestyle='--', alpha=0.7, label='x1')

        # Root marker — same style as original
        if root is not None:
            y_root = f(root)
            self.ax.scatter(root, y_root, color='red', s=80, zorder=5, label='Estimated Root')
            self.ax.annotate(
                f"Root ≈ {root:.{precision}f}",
                (root, y_root),
                textcoords="offset points",
                xytext=(10, 12),
                fontweight='bold'
            )

        titles = {
            "Bisection":  "Bisection Method Visualization",
            "Newton's":   "Newton's Method Visualization",
            "Secant":     "Secant Method Visualization",
        }
        self.ax.set_title(titles[method], fontsize=12, fontweight='bold', pad=10)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.legend(loc='best')

        self.fig.tight_layout()
        self.canvas.draw()

    def plot_euler(self, f, x0, y0, x_end, h, rows):
        """
        Euler-specific plot. Draws the step-by-step approximation polyline
        and individual tangent segments — same visual style as the rest of
        the app (colors, grid, legend, tight_layout).
        """
        self.ax.clear()

        # Build (x, y) arrays from the solved rows + final point
        xs = [r['x']     for r in rows]
        ys = [r['y']     for r in rows]
        xs.append(rows[-1]['x'] + min(h, x_end - rows[-1]['x']))
        ys.append(rows[-1]['y_next'])

        # Individual Euler tangent segments (thin, semi-transparent)
        for i, r in enumerate(rows):
            x_next = r['x'] + min(h, x_end - r['x'])
            self.ax.plot(
                [r['x'], x_next], [r['y'], r['y_next']],
                color='#aec7e8', linewidth=1.1, alpha=0.6, zorder=3,
                label='Euler steps' if i == 0 else ''
            )

        # Main approximation polyline — matches '#1f77b4' family used in root-finder
        self.ax.plot(
            xs, ys, 'o-',
            color='#1f77b4', linewidth=2, markersize=4,
            zorder=5, label=f'Euler approx  (h = {h})'
        )

        # Highlight the initial condition
        self.ax.scatter(x0, y0, color='green', s=80, zorder=6, label=f'(x0, y0) = ({x0}, {y0})')

        # Highlight the final point
        xf, yf = xs[-1], ys[-1]
        self.ax.scatter(xf, yf, color='red', s=80, zorder=7, label=f'y({xf:.4f}) ≈ {yf:.6f}')
        self.ax.annotate(
            f"y ≈ {yf:.6f}",
            (xf, yf),
            textcoords="offset points",
            xytext=(10, 12),
            fontweight='bold'
        )

        # x0 and x_end guide lines — same dashed style as root-finder bounds
        self.ax.axvline(x0,    color='green', linestyle='--', alpha=0.7, label=f'x0 = {x0}')
        self.ax.axvline(x_end, color='red',   linestyle='--', alpha=0.7, label=f'x_end = {x_end}')
        self.ax.axhline(0,     color='black', linewidth=0.8,  linestyle='-')

        self.ax.set_title("Euler's Method Visualization", fontsize=12, fontweight='bold', pad=10)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("y")
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.legend(loc='best')

        # Store solution for zoom redraw
        self._euler_xs = xs
        self._euler_ys = ys

        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = SolverGUI(root)
    root.mainloop()
