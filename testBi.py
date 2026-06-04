import matplotlib.pyplot as plt
import numpy as np

# Define the function
def f(x):
    return x**3 - x - 2

# Generate x values for the curve
x = np.linspace(0.5, 2.5, 400)
y = f(x)

# Plot the function line
plt.figure(figsize=(10, 6))
plt.plot(x, y, label="$f(x) = x^3 - x - 2$", color="blue", linewidth=2)
plt.axhline(0, color="black", linestyle="--", linewidth=1)  # x-axis

# Highlight the initial interval boundaries [a, b]
plt.axvline(1, color="red", linestyle=":", label="Initial a = 1")
plt.axvline(2, color="green", linestyle=":", label="Initial b = 2")

# Highlight the first midpoint step
plt.scatter(1.5, f(1.5), color="purple", zorder=5, label="1st Midpoint (c = 1.5)")
plt.scatter(1.521379, 0, color="orange", marker="*", s=150, zorder=5, label="Final Root (~1.5213)")

# Formatting the chart
plt.title("Bisection Method Root Finding for $x^3 - x - 2$", fontsize=14)
plt.xlabel("x")
plt.ylabel("f(x)")
plt.legend()
plt.grid(True, alpha=0.3)

# Display the graph
plt.show()
