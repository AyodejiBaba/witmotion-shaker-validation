import math

def compute_energy(C, V):
    return 0.5 * C * V**2

def compute_power(E, t):
    return E / t

# Example
C = 470e-6
V = 3.05
t = 360

E = compute_energy(C, V)
P = compute_power(E, t)

print(f"Energy: {E} J")
print(f"Power: {P} W")