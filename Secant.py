import sympy as sp

def secant_method():
    print("--- Secant Method Solver ---")

    try:
        # User Inputs
        expr_str = input("Enter f(x) (default x**2 - 2): ").strip() or "x**2 - 2"
        x0 = float(input("Enter first initial guess x0 (default 1.0): ") or "1.0")
        x1 = float(input("Enter second initial guess x1 (default 2.0): ") or "2.0")

        tol_input = input("Enter tolerance (default 1e-6): ").strip()
        tol = float(tol_input) if tol_input else 1e-6

        max_iter = int(input("Enter max iterations (default 50): ") or "50")

        # Setup
        x = sp.symbols('x')
        f_expr = sp.sympify(expr_str)
        f = sp.lambdify(x, f_expr)

        # Show what was parsed
        print(f"\n  f(x) = {f_expr}")

        print(f"\n{'Iter':<5} | {'xn':<18} | {'f(xn)':<15} | {'Error':<15}")
        print("-" * 63)

        for i in range(max_iter):
            fxn0 = f(x0)
            fxn1 = f(x1)

            if fxn1 - fxn0 == 0:
                print("[!] Division by zero (f(x1) - f(x0) = 0). Try different guesses.")
                return

            # Secant Step
            x_next = x1 - fxn1 * (x1 - x0) / (fxn1 - fxn0)
            diff = abs(x_next - x1)

            print(f"{i:<5} | {x1:<18.10f} | {fxn1:<15.4e} | {diff:<15.2e}")

            # Divergence check
            if abs(x_next) > 1e10:
                print("\n[!] Diverging — try different initial guesses.")
                return

            if diff < tol:
                print("-" * 63)
                print(f"  Converged at iteration {i}")
                print(f"  Root:    x ≈ {x_next:.12f}")
                print(f"  f(root) = {f(x_next):.2e}")
                return

            x0, x1 = x1, x_next

        print("-" * 63)
        print("[!] Reached max iterations without converging. Try different guesses.")

    except Exception as e:
        print(f"\n[!] Error: {e}")

if __name__ == "__main__":
    secant_method()