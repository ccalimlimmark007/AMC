def _numerical_derivative(f, x, h=1e-7):
    """
    Approximates f'(x) using the central difference formula.
    This avoids requiring the user to manually input the derivative.
    """
    return (f(x + h) - f(x - h)) / (2 * h)


def solve(f, x0, tol, max_iter, precision):
    """
    Newton's Method (Newton-Raphson) solver.
    Uses numerical differentiation — no symbolic derivative needed.

    Parameters:
        f        : callable, the function f(x)
        x0       : float, initial guess
        tol      : float, convergence tolerance
        max_iter : int, maximum number of iterations
        precision: int, decimal places (used for table formatting only)

    Returns:
        root      : float, the approximated root
        converged : bool, whether it converged within tolerance
        iterations: int, number of iterations performed
        table_rows: list of dicts with keys: iter, x, fx, fpx, x_new
        message   : str, result summary message
    """
    table_rows = []
    x = x0
    converged = False
    root = None

    for i in range(1, max_iter + 1):
        fx = f(x)
        fpx = _numerical_derivative(f, x)

        if abs(fpx) < 1e-14:
            raise ValueError(
                f"Derivative is near zero at x = {x:.6f}. "
                "Newton's method failed — try a different initial guess."
            )

        x_new = x - fx / fpx

        table_rows.append({"iter": i, "x": x, "fx": fx, "fpx": fpx, "x_new": x_new})

        if abs(x_new - x) < tol:
            root = x_new
            converged = True
            break

        x = x_new

    if root is None:
        root = x

    iterations = len(table_rows)
    if converged:
        message = f"✔ Converged successfully in {iterations} iterations."
    else:
        message = f"⚠ Stopped: Reached maximum iterations ({max_iter})."

    return root, converged, iterations, table_rows, message
