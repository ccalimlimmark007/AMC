import tkinter as tk
from tkinter import messagebox, ttk
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class BisectionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bisection Solver with Visual Graph")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)

        # Track the active user math expression for infinite line zoom updates
        self.current_f = None

        # --- Layout Frames ---
        # Left Panel: Fixed width just for inputs
        self.left_panel = tk.Frame(root, padx=15, pady=15, width=280)
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False) # Prevents text/buttons from stretching the panel

        # Right Panel: Will hold Graph (Top) and Iterations (Bottom)
        self.right_panel = tk.Frame(root, padx=15, pady=15)
        self.right_panel.pack(side="right", fill="both", expand=True)

        # --- Input Section (Left Panel) ---
        input_frame = tk.LabelFrame(self.left_panel, text=" Parameters ", padx=10, pady=10)
        input_frame.pack(fill="x", pady=(0, 10))

        tk.Label(input_frame, text="Function f(x):").pack(anchor="w")
        self.eq_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.eq_entry.insert(0, "x**3 - x - 2")
        self.eq_entry.pack(pady=(2, 8), fill="x")

        tk.Label(input_frame, text="Left Bound (a):").pack(anchor="w")
        self.a_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.a_entry.insert(0, "1")
        self.a_entry.pack(pady=(2, 8), fill="x")

        tk.Label(input_frame, text="Right Bound (b):").pack(anchor="w")
        self.b_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.b_entry.insert(0, "2")
        self.b_entry.pack(pady=(2, 8), fill="x")

        tk.Label(input_frame, text="Tolerance:").pack(anchor="w")
        self.tol_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.tol_entry.insert(0, "1e-6")
        self.tol_entry.pack(pady=(2, 8), fill="x")

        tk.Label(input_frame, text="Max Iterations:").pack(anchor="w")
        self.iter_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.iter_entry.insert(0, "20")
        self.iter_entry.pack(pady=(2, 8), fill="x")

        tk.Label(input_frame, text="Decimal Precision:").pack(anchor="w")
        self.precision_entry = tk.Entry(input_frame, font=("Helvetica", 10))
        self.precision_entry.insert(0, "6")
        self.precision_entry.pack(pady=(2, 8), fill="x")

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

        # --- Right Panel Layout (Graph & Output) ---
        # Top half of right panel: Graph
        graph_frame = tk.LabelFrame(self.right_panel, text=" Visualization (Scroll to Zoom) ", padx=5, pady=5)
        graph_frame.pack(side="top", fill="both", expand=True, pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 4.5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Connect the mouse scroll wheel event to our zoom function
        self.canvas.mpl_connect('scroll_event', self.zoom_market_plane)

        # Bottom half of right panel: Clean Results Table
        table_frame = tk.LabelFrame(self.right_panel, text=" Iteration History ", padx=5, pady=5)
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

    # --- Handles scroll zoom dynamically centered on mouse with infinite line generation ---
    def zoom_market_plane(self, event):
        # Make sure the mouse is inside the graph and a calculation has run
        if event.inaxes is None or self.current_f is None:
            return
            
        ax = event.inaxes
        cur_xlim = ax.get_xlim()
        cur_ylim = ax.get_ylim()
        
        xdata = event.xdata
        ydata = event.ydata
        
        if event.button == 'up':
            scale_factor = 1 / 1.15  # Zoom in
        elif event.button == 'down':
            scale_factor = 1.15      # Zoom out
        else:
            scale_factor = 1.0       # Fallback

        # Calculate new axis coordinates relative to mouse position
        new_width = (cur_xlim[1] - cur_xlim[0]) * scale_factor
        new_height = (cur_ylim[1] - cur_ylim[0]) * scale_factor
        
        rel_x = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])
        rel_y = (cur_ylim[1] - ydata) / (cur_ylim[1] - cur_ylim[0])
        
        new_xlim = [xdata - new_width * (1 - rel_x), xdata + new_width * rel_x]
        new_ylim = [ydata - new_height * (1 - rel_y), ydata + new_height * rel_y]
        
        # Set updated limits back into the graph
        ax.set_xlim(new_xlim)
        ax.set_ylim(new_ylim)
        
        # Regenerate line points for the current view limits to make the curve infinite
        for line in ax.get_lines():
            if line.get_label() == 'f(x)':
                x_new = np.linspace(new_xlim[0], new_xlim[1], 500)
                y_new = np.array([self.current_f(val) for val in x_new])
                line.set_data(x_new, y_new)
                break
        
        # Redraw layout smoothly
        self.canvas.draw()

    def calculate(self):
        self.text_output.delete('1.0', tk.END)

        try:
            eq_str = self.eq_entry.get().strip()
            a_init = float(self.a_entry.get())
            b_init = float(self.b_entry.get())
            tol = float(self.tol_entry.get())
            max_iter = int(self.iter_entry.get())
            precision = int(self.precision_entry.get())

            # Validation
            if tol <= 0: raise ValueError("Tolerance must be positive")
            if max_iter <= 0: raise ValueError("Max iterations must be positive")
            if precision < 0: raise ValueError("Precision must be >= 0")
            if a_init >= b_init: raise ValueError("a must be less than b")

            fmt = f".{precision}f"

            # Safe function environment
            safe_dict = {
                "x": 0,
                "sin": math.sin, "cos": math.cos, "tan": math.tan,
                "exp": math.exp, "log": math.log, "sqrt": math.sqrt
            }
            
            # Save our mathematical lambda globally so our live viewport calculations can reuse it
            self.current_f = lambda x: eval(eq_str, {**safe_dict, "x": x})

            if self.current_f(a_init) * self.current_f(b_init) >= 0:
                messagebox.showerror("Error", "No sign change between a and b!")
                return

            # Print an organized header for the results
            header = f"{'Iter':<5} | {'a':<{precision+8}} | {'b':<{precision+8}} | {'c (Mid)':<{precision+8}} | {'f(c)':<{precision+8}}\n"
            separator = "-" * len(header) + "\n"
            self.text_output.insert(tk.END, header + separator)

            # Bisection Loop
            a, b = a_init, b_init
            root_found = None

            for i in range(1, max_iter + 1):
                c = (a + b) / 2.0
                fc = self.current_f(c)

                # Formatted row string aligned using explicit padding width calculations
                col_w = precision + 8
                row = f"{i:<5} | {a:<{col_w}{fmt}} | {b:<{col_w}{fmt}} | {c:<{col_w}{fmt}} | {fc:<{col_w}{fmt}}\n"
                self.text_output.insert(tk.END, row)

                if abs(fc) < tol or (b - a) / 2.0 < tol:
                    root_found = c
                    self.text_output.insert(tk.END, f"\n✔ Converged successfully in {i} iterations.\n")
                    break

                if self.current_f(a) * fc < 0:
                    b = c
                else:
                    a = c

            if root_found is None:
                root_found = (a + b) / 2.0
                self.text_output.insert(tk.END, "\n⚠ Stopped: Reached maximum iterations.\n")

            self.text_output.insert(tk.END, f"Final Root Approximation: {root_found:{fmt}}\n")
            self.plot_graph(self.current_f, a_init, b_init, root_found, precision)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid Input: {e}")

    def plot_graph(self, f, a, b, root, precision):
        self.ax.clear()

        padding = max(1, (b - a) * 0.3)
        x = np.linspace(a - padding, b + padding, 500)
        y = np.array([f(val) for val in x])

        self.ax.plot(x, y, linewidth=2, color='#1f77b4', label='f(x)')
        self.ax.axhline(0, color='black', linewidth=0.8, linestyle='-')
        self.ax.axvline(0, color='black', linewidth=0.8, linestyle='-')

        self.ax.axvspan(a, b, alpha=0.1, color='g', label='Initial Interval [a, b]')
        self.ax.axvline(a, color='g', linestyle='--', alpha=0.7, label='a')
        self.ax.axvline(b, color='r', linestyle='--', alpha=0.7, label='b')

        if root is not None:
            y_root = f(root)
            self.ax.scatter(root, y_root, color='red', s=80, zorder=5, label='Estimated Root')
            self.ax.annotate(f"Root ≈ {root:.{precision}f}",
                             (root, y_root),
                             textcoords="offset points",
                             xytext=(10,12),
                             fontweight='bold')

        self.ax.set_title("Bisection Method Visualization", fontsize=12, fontweight='bold', pad=10)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("f(x)")
        self.ax.grid(True, linestyle='--', alpha=0.5)
        self.ax.legend(loc='best')
        
        self.fig.tight_layout() # Optimizes subplot space usage
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = BisectionGUI(root)
    root.mainloop()