import sympy as sp

def newtons_method():
    print("--- Newton's Method Solver ---")
    
    try:
        # 1. User Inputs
        expr_str = input("Enter f(x) (default x**2 - 2): ").strip() or "x**2 - 2"
        x0 = float(input("Enter initial guess x0 (default 1.0): ") or "1.0")
        tol = input("Enter tolerance (default 1e-6): ").strip()
        tol = float(tol) if tol else 1e-6

        prec = int(input("How many decimal places to show? (e.g., 6): ") or "6")
        
        max_iter = int(input("Enter max iterations (default 10): ") or "10")

        # Setup
        x = sp.symbols('x')
        f_expr = sp.sympify(expr_str)
        df_expr = sp.diff(f_expr, x)
        f = sp.lambdify(x, f_expr)
        df = sp.lambdify(x, df_expr)

        print(f"--------------------------------------")
        print(f"\nEquation:f(x)  = {f_expr}")
        print(f"Derivative: f'(x) = {df_expr}")

        xn = x0
        print(f"\n{'Iter':<5} | {'xn':<{prec+8}} | {'f(xn)':<{prec+8}} | {'Error':<10}")
        print("-" * (prec * 2 + 35))

        for i in range(max_iter):
            fxn = round(f(xn), prec)
            dfxn = round(df(xn), prec)

            if dfxn == 0:
                print("Error: Slope is zero.")
                return

            x_next = xn - fxn / dfxn
            
            x_next = round(x_next, prec)
            
            diff = abs(x_next - xn)


            print(f"{i:<5} | {xn:<{prec+8}.{prec}f} | {fxn:<{prec+8}.{prec}f} | {diff:.{prec}f}")

            if diff <= tol:
                print("-" * (prec * 2 + 35))
                print(f"  Converged at iteration {i}")
                print(f"  Root:  x ≈ {x_next:.{prec}f}")
                return

            xn = x_next

        print("-" * (prec * 2 + 35))
        print("[!] Reached max iterations.")

    except Exception as e:
        print(f"\n[!] Error: {e}")

if __name__ == "__main__":
    newtons_method()