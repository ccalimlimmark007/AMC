import math
import re


def build_function(eq_str):
    """
    Parse a string like 'x + y' or 'x*y - y' into a callable f(x, y).
    Supports ^ as exponentiation and implicit multiplication (e.g. 2x → 2*x).
    All math functions (sin, cos, exp, log, sqrt, etc.) are available.
    """
    expr = eq_str.strip().replace("^", "**")
    expr = re.sub(r'(\d)([a-zA-Z(])', r'\1*\2', expr)
    expr = re.sub(r'([a-zA-Z)])(\d)', r'\1*\2', expr)

    ns = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}

    def f(x, y):
        loc = ns.copy()
        loc['x'] = x
        loc['y'] = y
        return eval(expr, {"__builtins__": {}}, loc)

    # Smoke-test at (1.0, 1.0) to catch bad expressions early
    f(1.0, 1.0)
    return f


def solve(f, x0, y0, x_end, h, precision=6):
    """
    Classic Euler Method solver:
        y_{n+1} = y_n + h * f(x_n, y_n)

    Parameters:
        f        : callable f(x, y), the right-hand side of dy/dx = f(x, y)
        x0       : float, initial x value
        y0       : float, initial y value (initial condition)
        x_end    : float, end x value
        h        : float, step size (must be positive)
        precision: int, decimal places (for table formatting only)

    Returns:
        final_y   : float, the approximated y at x_end
        converged : bool, True if completed without hitting the step cap
        steps_done: int, number of steps performed
        table_rows: list of dicts with keys: n, x, y, slope, y_next, delta_y
        message   : str, result summary message

    Raises:
        ValueError if h <= 0 or x_end <= x0
    """
    if h <= 0:
        raise ValueError("Step size h must be positive.")
    if x_end <= x0:
        raise ValueError("x_end must be greater than x0.")

    MAX_STEPS = 10_000
    table_rows = []
    x, y = x0, y0
    converged = True

    for n in range(1, MAX_STEPS + 1):
        # Clamp the last step so we land exactly on x_end
        step = min(h, x_end - x)
        if step <= 1e-12:
            break

        slope  = f(x, y)
        y_next = y + step * slope
        delta  = abs(y_next - y)

        table_rows.append({
            "n":       n,
            "x":       x,
            "y":       y,
            "slope":   slope,
            "y_next":  y_next,
            "delta_y": delta,
        })

        x = x + step
        y = y_next

        if n >= MAX_STEPS and x < x_end - 1e-12:
            converged = False
            break

    final_y    = y
    steps_done = len(table_rows)

    if converged:
        message = f"✔ Completed in {steps_done} steps.  y({x_end}) ≈ {final_y:.{precision}f}"
    else:
        message = f"⚠ Stopped: Reached maximum step limit ({MAX_STEPS})."

    return final_y, converged, steps_done, table_rows, message
