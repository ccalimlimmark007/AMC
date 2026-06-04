import tkinter as tk
from tkinter import messagebox
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib import rcParams

# --- Global Style Config ---
rcParams['font.family'] = 'monospace'

BG_DARK     = "#0d0f14"
BG_PANEL    = "#13161e"
BG_ENTRY    = "#1c2030"
ACCENT_CYAN = "#00e5ff"
ACCENT_LIME = "#b0ff57"
ACCENT_RED  = "#ff4d6d"
TEXT_MAIN   = "#e8eaf0"
TEXT_DIM    = "#6b7280"
BORDER      = "#2a2f3d"

GRAPH_BG        = "#0a0c10"
GRAPH_AXES_BG   = "#0d1017"
GRAPH_GRID      = "#1e2436"
GRAPH_CURVE     = "#00e5ff"
GRAPH_BOUND_A   = "#ff4d6d"
GRAPH_BOUND_B   = "#b0ff57"
GRAPH_ROOT      = "#ffd166"
GRAPH_FILL      = "#00e5ff"


class BisectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bisection Method Solver")
        self.root.geometry("1100x720")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)

        self._build_layout()

    # ------------------------------------------------------------------ layout
    def _build_layout(self):
        # ── Header bar ──────────────────────────────────────────────────────
        header = tk.Frame(self.root, bg=BG_DARK, pady=14)
        header.pack(fill="x", padx=24)

        tk.Label(header, text="BISECTION", font=("Courier", 22, "bold"),
                 bg=BG_DARK, fg=ACCENT_CYAN).pack(side="left")
        tk.Label(header, text=" METHOD SOLVER", font=("Courier", 22),
                 bg=BG_DARK, fg=TEXT_MAIN).pack(side="left")
        tk.Label(header, text="root-finding · numerical analysis",
                 font=("Courier", 9), bg=BG_DARK, fg=TEXT_DIM).pack(side="right", pady=6)

        # thin accent line
        tk.Frame(self.root, bg=ACCENT_CYAN, height=1).pack(fill="x", padx=24)

        # ── Body ────────────────────────────────────────────────────────────
        body = tk.Frame(self.root, bg=BG_DARK)
        body.pack(fill="both", expand=True, padx=24, pady=14)

        self.left_panel  = tk.Frame(body, bg=BG_DARK, width=380)
        self.right_panel = tk.Frame(body, bg=BG_DARK)
        self.left_panel.pack(side="left", fill="y", padx=(0, 14))
        self.left_panel.pack_propagate(False)
        self.right_panel.pack(side="right", fill="both", expand=True)

        self._build_left()
        self._build_right()

    # ------------------------------------------------------------------ left panel
    def _build_left(self):
        p = self.left_panel

        # ── Inputs card ────────────────────────────────────────────────────
        card = tk.Frame(p, bg=BG_PANEL, bd=0, highlightthickness=1,
                        highlightbackground=BORDER)
        card.pack(fill="x", pady=(0, 10))

        tk.Label(card, text="PARAMETERS", font=("Courier", 9, "bold"),
                 bg=BG_PANEL, fg=ACCENT_CYAN, pady=10).pack(anchor="w", padx=14)
        tk.Frame(card, bg=BORDER, height=1).pack(fill="x")

        inner = tk.Frame(card, bg=BG_PANEL, padx=14, pady=12)
        inner.pack(fill="x")

        def field(parent, label, default):
            tk.Label(parent, text=label, font=("Courier", 9),
                     bg=BG_PANEL, fg=TEXT_DIM).pack(anchor="w", pady=(6, 1))
            e = tk.Entry(parent, font=("Courier", 11), bg=BG_ENTRY,
                         fg=TEXT_MAIN, insertbackground=ACCENT_CYAN,
                         relief="flat", bd=6, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=ACCENT_CYAN)
            e.insert(0, default)
            e.pack(fill="x")
            return e

        self.eq_entry = field(inner, "f(x)  —  function expression", "x**3 - x - 2")
        self.a_entry  = field(inner, "a  —  left bound",  "1")
        self.b_entry  = field(inner, "b  —  right bound", "2")

        # ── Solver settings (2-column grid) ────────────────────────────────
        tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", pady=(12, 8))
        tk.Label(inner, text="SOLVER SETTINGS", font=("Courier", 8, "bold"),
                 bg=BG_PANEL, fg=ACCENT_CYAN).pack(anchor="w", pady=(0, 4))

        grid = tk.Frame(inner, bg=BG_PANEL)
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        def small_field(parent, row, col, label, default, hint=""):
            tk.Label(parent, text=label, font=("Courier", 8),
                     bg=BG_PANEL, fg=TEXT_DIM).grid(row=row*2, column=col, sticky="w", padx=(0, 6))
            e = tk.Entry(parent, font=("Courier", 10), bg=BG_ENTRY,
                         fg=TEXT_MAIN, insertbackground=ACCENT_CYAN,
                         relief="flat", bd=5, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=ACCENT_CYAN,
                         width=12)
            e.insert(0, default)
            e.grid(row=row*2+1, column=col, sticky="ew", padx=(0, 6), pady=(1, 8))
            if hint:
                e.bind("<FocusIn>",  lambda ev, w=e, h=hint: self._show_hint(h))
                e.bind("<FocusOut>", lambda ev: self._clear_hint())
            return e

        self.tol_entry   = small_field(grid, 0, 0, "Tolerance",   "1e-6",  "Stopping threshold for |f(c)|")
        self.iter_entry  = small_field(grid, 0, 1, "Max Iters",   "50",    "Maximum number of iterations")
        self.prec_entry  = small_field(grid, 1, 0, "Decimal Prec","6",     "Digits shown in log & annotations")

        # hint label
        self.hint_var = tk.StringVar()
        tk.Label(inner, textvariable=self.hint_var, font=("Courier", 7),
                 bg=BG_PANEL, fg=TEXT_DIM, wraplength=260, justify="left"
                 ).pack(anchor="w", pady=(0, 2))

        # ── Solve button ────────────────────────────────────────────────────
        btn = tk.Button(p, text="▶  CALCULATE & PLOT",
                        command=self.calculate,
                        font=("Courier", 11, "bold"),
                        bg=ACCENT_CYAN, fg=BG_DARK,
                        activebackground="#00b8cc", activeforeground=BG_DARK,
                        relief="flat", bd=0, pady=10, cursor="hand2")
        btn.pack(fill="x", pady=(0, 10))

        # ── Iteration log ───────────────────────────────────────────────────
        log_card = tk.Frame(p, bg=BG_PANEL, bd=0, highlightthickness=1,
                            highlightbackground=BORDER)
        log_card.pack(fill="both", expand=True)

        tk.Label(log_card, text="ITERATION LOG", font=("Courier", 9, "bold"),
                 bg=BG_PANEL, fg=ACCENT_CYAN, pady=10).pack(anchor="w", padx=14)
        tk.Frame(log_card, bg=BORDER, height=1).pack(fill="x")

        self.text_output = tk.Text(
            log_card, font=("Courier", 9), bg=BG_PANEL, fg=TEXT_MAIN,
            insertbackground=ACCENT_CYAN, relief="flat", bd=10,
            selectbackground=ACCENT_CYAN, selectforeground=BG_DARK,
            wrap="none"
        )
        self.text_output.pack(fill="both", expand=True)

        # tag styles for the log
        self.text_output.tag_config("header", foreground=TEXT_DIM)
        self.text_output.tag_config("iter",   foreground=TEXT_MAIN)
        self.text_output.tag_config("result", foreground=GRAPH_ROOT, font=("Courier", 9, "bold"))

    def _show_hint(self, text):
        self.hint_var.set(f"ℹ  {text}")

    def _clear_hint(self):
        self.hint_var.set("")

    # ------------------------------------------------------------------ right panel
    def _build_right(self):
        # matplotlib figure — dark themed
        self.fig = plt.Figure(figsize=(6, 5), dpi=110, facecolor=GRAPH_BG)
        self.ax  = self.fig.add_subplot(111)
        self._style_axes(self.ax)

        # placeholder text
        self.ax.text(0.5, 0.5, "Enter parameters\nand press Calculate",
                     transform=self.ax.transAxes,
                     ha="center", va="center",
                     fontsize=12, color=TEXT_DIM,
                     fontfamily="monospace")

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_panel)
        self.canvas.get_tk_widget().configure(bg=GRAPH_BG, highlightthickness=0)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ------------------------------------------------------------------ helpers
    def _style_axes(self, ax):
        ax.set_facecolor(GRAPH_AXES_BG)
        for spine in ax.spines.values():
            spine.set_color(BORDER)
            spine.set_linewidth(0.8)
        ax.tick_params(colors=TEXT_DIM, labelsize=8, length=4)
        ax.xaxis.label.set_color(TEXT_DIM)
        ax.yaxis.label.set_color(TEXT_DIM)
        ax.title.set_color(TEXT_MAIN)
        ax.grid(True, color=GRAPH_GRID, linewidth=0.6, linestyle="--", alpha=0.7)
        ax.set_axisbelow(True)

    # ------------------------------------------------------------------ calculate
    def calculate(self):
        self.text_output.delete('1.0', tk.END)
        try:
            eq_str   = self.eq_entry.get().strip()
            a_init   = float(self.a_entry.get())
            b_init   = float(self.b_entry.get())
            tol      = float(self.tol_entry.get())
            max_iter = int(self.iter_entry.get())
            prec     = max(1, min(int(self.prec_entry.get()), 15))  # clamp 1–15

            safe_dict = {"x": 0, "math": math,
                         "sin": math.sin, "cos": math.cos, "tan": math.tan,
                         "exp": math.exp, "log": math.log, "sqrt": math.sqrt,
                         "pi": math.pi, "e": math.e}
            f = lambda x: eval(eq_str, {**safe_dict, "x": x})

            if f(a_init) * f(b_init) >= 0:
                messagebox.showerror("Error", "No sign change between a and b!\nf(a) and f(b) must have opposite signs.")
                return

            # log header
            self.text_output.insert(tk.END,
                f"  f(x) = {eq_str}\n  a = {a_init}   b = {b_init}\n"
                f"  tol = {tol}   max_iter = {max_iter}   prec = {prec}\n\n", "header")
            self.text_output.insert(tk.END,
                f"  {'i':>3}  {'c':>{prec+5}}  {'f(c)':>{prec+6}}  {'update'}\n", "header")
            self.text_output.insert(tk.END,
                "  " + "─" * (prec * 2 + 22) + "\n", "header")

            a, b = a_init, b_init
            root_found = None
            midpoints  = []

            for i in range(1, max_iter + 1):
                c  = (a + b) / 2.0
                fc = f(c)
                midpoints.append(c)

                fa = f(a)
                update = "b ← c" if fa * fc < 0 else "a ← c"
                self.text_output.insert(tk.END,
                    f"  {i:>3}  {c:>{prec+5}.{prec}f}  {fc:>{prec+6}.{prec}f}  {update}\n", "iter")

                if abs(fc) < tol or (b - a) / 2.0 < tol:
                    root_found = c
                    break
                if update == "b ← c":
                    b = c
                else:
                    a = c

            if root_found is not None:
                self.text_output.insert(tk.END,
                    f"\n  ✓  Root ≈ {root_found:.{prec}f}  (iter {i})\n", "result")
            else:
                self.text_output.insert(tk.END,
                    f"\n  ⚠  Max iterations ({max_iter}) reached.\n"
                    f"  Best estimate: {midpoints[-1]:.{prec}f}\n", "result")
                root_found = midpoints[-1]

            self.plot_graph(f, a_init, b_init, root_found, midpoints, eq_str, prec)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid Input:\n{e}")

    # ------------------------------------------------------------------ plot
    def plot_graph(self, f, a, b, root, midpoints, eq_str, prec=6):
        self.ax.clear()
        self._style_axes(self.ax)

        span    = b - a
        padding = max(span * 0.5, 0.3)
        x_vals  = np.linspace(a - padding, b + padding, 600)
        y_vals  = np.array([f(v) for v in x_vals])

        # --- clip extreme values for display ---
        y_range = np.nanmax(np.abs(y_vals))
        self.ax.set_ylim(-y_range * 1.4, y_range * 1.4)

        # ── Shaded search region ───────────────────────────────────────────
        self.ax.axvspan(a, b, alpha=0.06, color=ACCENT_CYAN, zorder=0)

        # ── Curve with glow effect (layered plots) ─────────────────────────
        for width, alpha in [(6, 0.07), (3, 0.15), (1.4, 1.0)]:
            self.ax.plot(x_vals, y_vals,
                         color=GRAPH_CURVE, linewidth=width,
                         alpha=alpha, zorder=3)

        # ── Zero axis ──────────────────────────────────────────────────────
        self.ax.axhline(0, color="#3a4060", lw=1.0, zorder=2)

        # ── Bound markers ─────────────────────────────────────────────────
        self.ax.axvline(a, color=GRAPH_BOUND_A, linestyle="--",
                        linewidth=1.2, alpha=0.85, zorder=4, label=f"a = {a}")
        self.ax.axvline(b, color=GRAPH_BOUND_B, linestyle="--",
                        linewidth=1.2, alpha=0.85, zorder=4, label=f"b = {b}")

        # label a and b at top
        ylim = self.ax.get_ylim()
        self.ax.text(a, ylim[1] * 0.92, f" a={a}", color=GRAPH_BOUND_A,
                     fontsize=8, fontfamily="monospace", va="top")
        self.ax.text(b, ylim[1] * 0.92, f" b={b}", color=GRAPH_BOUND_B,
                     fontsize=8, fontfamily="monospace", va="top")

        # ── Midpoint convergence trail ─────────────────────────────────────
        if midpoints:
            n = len(midpoints)
            for idx, mp in enumerate(midpoints):
                alpha_mp = 0.15 + 0.6 * (idx / max(n - 1, 1))
                self.ax.axvline(mp, color="#4a5080", linewidth=0.5,
                                alpha=alpha_mp * 0.5, zorder=1)

        # ── Root marker ───────────────────────────────────────────────────
        if root is not None:
            # halo
            self.ax.plot(root, 0, 'o', markersize=18,
                         color=GRAPH_ROOT, alpha=0.15, zorder=5)
            self.ax.plot(root, 0, 'o', markersize=8,
                         color=GRAPH_ROOT, zorder=6,
                         markeredgecolor=BG_DARK, markeredgewidth=1.5,
                         label=f"Root ≈ {root:.{prec}f}")
            # annotation
            self.ax.annotate(
                f" x ≈ {root:.{prec}f}",
                xy=(root, 0),
                xytext=(root + span * 0.12, y_range * 0.22),
                fontsize=8, color=GRAPH_ROOT, fontfamily="monospace",
                arrowprops=dict(arrowstyle="->", color=GRAPH_ROOT,
                                lw=0.9, connectionstyle="arc3,rad=0.2"),
                zorder=7
            )

        # ── Labels & title ────────────────────────────────────────────────
        self.ax.set_xlabel("x", fontsize=9, labelpad=6)
        self.ax.set_ylabel("f(x)", fontsize=9, labelpad=6)
        self.ax.set_title(f"f(x) = {eq_str}", fontsize=10,
                          color=TEXT_MAIN, pad=12, fontfamily="monospace")

        # ── Legend ────────────────────────────────────────────────────────
        legend = self.ax.legend(
            loc="upper left", fontsize=8,
            facecolor=BG_PANEL, edgecolor=BORDER,
            labelcolor=TEXT_MAIN, framealpha=0.9,
            handlelength=1.6
        )

        self.fig.tight_layout(pad=1.4)
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app  = BisectionGUI(root)
    root.mainloop()