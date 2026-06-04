import math

def bisection_calculator():
    
    while True:
        try:
            # 1. The Equation
            eq_str = input("\n[1] Enter function (e.g., x**3 - x - 2): ").strip()
            if eq_str.lower() == 'exit': break
            f = lambda x: eval(eq_str, {"x": x, "math": math, "e": math.e, "pi": math.pi})

            # 2. The Intervals
            a = float(input("[2] Enter Left Bound (a): "))
            b = float(input("[3] Enter Right Bound (b): "))
            
            # 3. ADVANCED: Precision and Iterations
            print("\n--- Advanced Settings (Press Enter to use defaults) ---")
            tol_input = input("    Target Tolerance (default 1e-6): ")
            tol = float(tol_input) if tol_input else 1e-6
            
            max_i_input = input("    Max Iterations (default 50): ")
            max_iter = int(max_i_input) if max_i_input else 50
            
            dec_input = input("    Table Decimals (default 4): ")
            dec = int(dec_input) if dec_input else 4

            # --- Validation ---
            fa, fb = f(a), f(b)
            if fa * fb >= 0:
                print("!! Error: No sign change between a and b. Root may not exist here.")
                continue

            # --- Execution & Table ---
            print("\n" + "="*95)
            fmt = f"{{:>{dec+6}.{dec}f}}" # Dynamic formatting based on user choice
            header = f"{'Iter':>4} {'a':>10} {'b':>10} {'c (Mid)':>12} {'f(c)':>10} {'Update':>10} {'Interval'}"
            print(header)
            print("-" * 95)

            for i in range(1, max_iter + 1):
                c = (a + b) / 2.0
                fc = f(c)
                width = b - a
                
                # Print row
                update = "b = c" if f(a) * fc < 0 else "a = c"
                print(f"{i:4} {a:10.{dec}f} {b:10.{dec}f} {c:12.{dec}f} {fc:10.{dec}f} {update:>10} {width:10.{dec}f}")

                if abs(fc) < 1e-15 or (b - a) / 2.0 < tol:
                    print("-" * 95)
                    print(f"CONVERGED! Root found at: {c:.15f} after {i} steps.")
                    break
                
                if update == "b = c":
                    b = c
                else:
                    a = c
            else:
                print("-" * 95)
                print("REACHED MAX ITERATIONS. Result might not be fully precise.")

        except Exception as error:
            print(f"System Error: {error}")

if __name__ == "__main__":
    bisection_calculator()