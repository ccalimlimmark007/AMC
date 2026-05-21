def solve(f, x0, x1, tol, max_iter, precision):
    """
    Secant Method solver.

    Parameters:
        f        : callable, the function f(x)
        x0       : float, first initial guess
        x1       : float, second initial guess
        tol      : float, convergence tolerance
        max_iter : int, maximum number of iterations
        precision: int, decimal places (used for table formatting only)

    Returns:
        root      : float, the approximated root
        converged : bool, whether it converged within tolerance
        iterations: int, number of iterations performed
        table_rows: list of dicts with keys: iter, x0, x1, fx0, fx1, x2
        message   : str, result summary message
    """
    table_rows = []
    converged = False
    root = None

    fx0 = f(x0)
    fx1 = f(x1)

    for i in range(1, max_iter + 1):
        denom = fx1 - fx0

        if abs(denom) < 1e-14:
            raise ValueError(
                f"Denominator f(x1) - f(x0) is near zero at iteration {i}. "
                "Secant method failed — try different initial guesses."
            )

        x2 = x1 - fx1 * (x1 - x0) / denom

        table_rows.append({
            "iter": i,
            "x0": x0,
            "x1": x1,
            "fx0": fx0,
            "fx1": fx1,
            "x2": x2
        })

        if abs(x2 - x1) < tol:
            root = x2
            converged = True
            break

        # Slide the window forward
        x0, fx0 = x1, fx1
        x1, fx1 = x2, f(x2)

    if root is None:
        root = x1

    iterations = len(table_rows)
    if converged:
        message = f"✔ Converged successfully in {iterations} iterations."
    else:
        message = f"⚠ Stopped: Reached maximum iterations ({max_iter})."

    return root, converged, iterations, table_rows, message
