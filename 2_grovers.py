# 2_grovers.py
# Grover's Algorithm — finds the damaged drone fast

import matplotlib
matplotlib.use('Agg')  # Fix for Mac — saves image instead of opening window

import numpy as np
import matplotlib.pyplot as plt
import math
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# ─────────────────────────────────────
# STEP 1 — Define our drones
# ─────────────────────────────────────

drones = [
    "Drone_1",  # index 0
    "Drone_2",  # index 1
    "Drone_3",  # index 2
    "Drone_4",  # index 3 → THIS IS DAMAGED
    "Drone_5",  # index 4
    "Drone_6",  # index 5
    "Drone_7",  # index 6
    "Drone_8",  # index 7
]

damaged_drone_index = 3  # Drone_4 is at index 3

print("=" * 50)
print("GROVER'S ALGORITHM — DRONE DAMAGE DETECTION")
print("=" * 50)

# ─────────────────────────────────────
# STEP 2 — Classical Search (slow way)
# ─────────────────────────────────────

print("\n--- CLASSICAL SEARCH ---")
classical_steps = 0
for i, drone in enumerate(drones):
    classical_steps += 1
    print(f"  Checking {drone}...", end=" ")
    if i == damaged_drone_index:
        print(f"DAMAGED FOUND! ✓")
        break
    else:
        print("active")

print(f"\n  Classical search took: {classical_steps} steps")

# ─────────────────────────────────────
# STEP 3 — Quantum Search (Grover's)
# ─────────────────────────────────────

print("\n--- GROVER'S QUANTUM SEARCH ---")

num_qubits = 3
grover_steps = round(math.pi / 4 * math.sqrt(len(drones)))

print(f"\n  Total drones: {len(drones)}")
print(f"  Qubits needed: {num_qubits} (because 2^3 = 8)")
print(f"  Grover's steps needed: {grover_steps}")

# ─────────────────────────────────────
# STEP 4 — Build the Quantum Circuit
# ─────────────────────────────────────

print("\n--- BUILDING QUANTUM CIRCUIT ---")

qc = QuantumCircuit(num_qubits)
qc.h(range(num_qubits))

print("  ✓ Hadamard gates applied — all drones in superposition")
print("  ✓ Quantum computer now checking ALL 8 drones simultaneously")

# ─────────────────────────────────────
# STEP 5 — Oracle (marks damaged drone)
# ─────────────────────────────────────

def apply_oracle(qc, damaged_index, num_qubits):
    binary = format(damaged_index, f'0{num_qubits}b')
    print(f"\n  Damaged drone index: {damaged_index}")
    print(f"  Binary representation: {binary}")
    print(f"  Oracle marking state |{binary}⟩ as damaged")

    for i, bit in enumerate(reversed(binary)):
        if bit == '0':
            qc.x(i)

    qc.h(num_qubits - 1)
    qc.ccx(0, 1, 2)
    qc.h(num_qubits - 1)

    for i, bit in enumerate(reversed(binary)):
        if bit == '0':
            qc.x(i)

apply_oracle(qc, damaged_drone_index, num_qubits)
print("  ✓ Oracle applied — damaged drone marked in quantum state")

# ─────────────────────────────────────
# STEP 6 — Diffusion (amplifies the answer)
# ─────────────────────────────────────

def apply_diffusion(qc, num_qubits):
    qc.h(range(num_qubits))
    qc.x(range(num_qubits))
    qc.h(num_qubits - 1)
    qc.ccx(0, 1, 2)
    qc.h(num_qubits - 1)
    qc.x(range(num_qubits))
    qc.h(range(num_qubits))

apply_diffusion(qc, num_qubits)
print("  ✓ Diffusion applied — correct answer amplified")

# ─────────────────────────────────────
# STEP 7 — Get the quantum state
# ─────────────────────────────────────

state = Statevector.from_instruction(qc)
probabilities = state.probabilities_dict()

print("\n--- QUANTUM MEASUREMENT RESULTS ---")
print("\n  Probability of finding each drone as damaged:")
for state_key, prob in sorted(probabilities.items(),
                               key=lambda x: x[1], reverse=True):
    drone_index = int(state_key, 2)
    if drone_index < len(drones):
        bar = "█" * int(prob * 40)
        print(f"  |{state_key}⟩ {drones[drone_index]:10} "
              f"probability: {prob:.3f} {bar}")

# ─────────────────────────────────────
# STEP 8 — Save comparison graph
# ─────────────────────────────────────

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Left graph — Steps comparison
methods = ['Classical\nSearch', "Grover's\nQuantum Search"]
steps = [classical_steps, grover_steps]
colors = ['red', 'green']

bars = ax1.bar(methods, steps, color=colors, width=0.4)
ax1.set_title('Classical vs Quantum\nNumber of Steps to Find Damaged Drone',
              fontsize=12)
ax1.set_ylabel('Number of Steps')
ax1.set_ylim(0, max(steps) + 2)

for bar, step in zip(bars, steps):
    ax1.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.1,
             f'{step} steps',
             ha='center', fontsize=12, fontweight='bold')

# Right graph — Quantum probabilities
drone_labels = []
prob_values = []

for state_key, prob in sorted(probabilities.items()):
    idx = int(state_key, 2)
    if idx < len(drones):
        drone_labels.append(drones[idx])
        prob_values.append(prob)

bar_colors = ['red' if i == damaged_drone_index
              else 'green' for i in range(len(drone_labels))]

ax2.bar(drone_labels, prob_values, color=bar_colors)
ax2.set_title("Grover's Algorithm\nProbability of Each Drone Being Damaged",
              fontsize=12)
ax2.set_ylabel('Probability')
ax2.set_xticklabels(drone_labels, rotation=45, ha='right')
ax2.set_ylim(0, 1)

plt.suptitle("Grover's Algorithm — Quantum Drone Damage Detection",
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig("grovers_result.png")
print("\n✓ Graph saved as grovers_result.png")

print("\n" + "=" * 50)
print(f"RESULT: Grover's found damaged drone in {grover_steps} steps")
print(f"Classical search needed {classical_steps} steps")
print(f"Quantum Speedup: {classical_steps}x faster!")
print("=" * 50)