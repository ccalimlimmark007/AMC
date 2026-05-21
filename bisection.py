def solve(f, a, b, tol, max_iter, precision):
    """
    Bisection Method solver.

    Parameters:
        f        : callable, the function f(x)
        a        : float, left bound
        b        : float, right bound
        tol      : float, convergence tolerance
        max_iter : int, maximum number of iterations
        precision: int, decimal places (used for table formatting only)

    Returns:
        root      : float, the approximated root
        converged : bool, whether it converged within tolerance
        iterations: int, number of iterations performed
        table_rows: list of dicts with keys: iter, a, b, c, fc
        message   : str, result summary message
    """
    if f(a) * f(b) >= 0:
        raise ValueError("No sign change detected between a and b. Choose different bounds.")

    table_rows = []
    root = None
    converged = False

    for i in range(1, max_iter + 1):
        c = (a + b) / 2.0
        fc = f(c)

        table_rows.append({"iter": i, "a": a, "b": b, "c": c, "fc": fc})

        if abs(fc) < tol or (b - a) / 2.0 < tol:
            root = c
            converged = True
            break

        if f(a) * fc < 0:
            b = c
        else:
            a = c

    if root is None:
        root = (a + b) / 2.0

    iterations = len(table_rows)
    if converged:
        message = f"✔ Converged successfully in {iterations} iterations."
    else:
        message = f"⚠ Stopped: Reached maximum iterations ({max_iter})."

    return root, converged, iterations, table_rows, message
