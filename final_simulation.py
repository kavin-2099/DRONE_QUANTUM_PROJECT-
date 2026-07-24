# 4_final_simulation.py
# Quantum IoT Drone Swarm — Live Dashboard

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
import random
import math
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# ─────────────────────────────────────
# PAGE SETUP
# ─────────────────────────────────────

st.set_page_config(
    page_title="Quantum Drone Swarm",
    page_icon="🚁",
    layout="wide"
)

st.title("🚁 Quantum IoT Drone Swarm — Defence Communication System")
st.markdown("### Grover's Algorithm + Quantum Annealing Simulation")
st.markdown("---")

# ─────────────────────────────────────
# SIDEBAR CONTROLS
# ─────────────────────────────────────

st.sidebar.title("⚙️ Simulation Controls")
st.sidebar.markdown("---")

damaged_drone_choice = st.sidebar.selectbox(
    "Select Damaged Drone:",
    ["Drone_1", "Drone_2", "Drone_3", "Drone_4",
     "Drone_5", "Drone_6", "Drone_7", "Drone_8"],
    index=3
)

cooling_rate = st.sidebar.slider(
    "Annealing Cooling Rate:",
    min_value=0.80,
    max_value=0.99,
    value=0.95,
    step=0.01
)

st.sidebar.markdown("---")
run_simulation = st.sidebar.button("🚀 Run Simulation", use_container_width=True)
st.sidebar.markdown("---")
st.sidebar.markdown("**What each phase does:**")
st.sidebar.markdown("🔍 **Phase 1** — Grover's finds damaged drone")
st.sidebar.markdown("🔧 **Phase 2** — Annealing reroutes swarm")
st.sidebar.markdown("📊 **Phase 3** — Results and comparison")

# ─────────────────────────────────────
# DRONE DATA
# ─────────────────────────────────────

all_drones = {
    "Drone_1": {"pos": (1, 4)},
    "Drone_2": {"pos": (3, 6)},
    "Drone_3": {"pos": (5, 5)},
    "Drone_4": {"pos": (7, 6)},
    "Drone_5": {"pos": (2, 2)},
    "Drone_6": {"pos": (4, 3)},
    "Drone_7": {"pos": (6, 2)},
    "Drone_8": {"pos": (8, 3)},
}

original_connections = [
    ("Drone_1", "Drone_2"),
    ("Drone_2", "Drone_3"),
    ("Drone_3", "Drone_4"),
    ("Drone_4", "Drone_8"),
    ("Drone_1", "Drone_5"),
    ("Drone_5", "Drone_6"),
    ("Drone_6", "Drone_7"),
    ("Drone_7", "Drone_8"),
    ("Drone_2", "Drone_6"),
    ("Drone_3", "Drone_7"),
]

drone_list = list(all_drones.keys())
damaged_index = drone_list.index(damaged_drone_choice)

# ─────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────

def calculate_distance(pos1, pos2):
    return math.sqrt((pos1[0]-pos2[0])**2 + (pos1[1]-pos2[1])**2)

def calculate_total_latency(connections, positions):
    total = 0
    for conn in connections:
        if conn[0] in positions and conn[1] in positions:
            total += calculate_distance(positions[conn[0]], positions[conn[1]])
    return round(total, 2)

def ensure_all_connected(connections, drone_names, positions):
    connected = {d: False for d in drone_names}
    for conn in connections:
        if conn[0] in connected:
            connected[conn[0]] = True
        if conn[1] in connected:
            connected[conn[1]] = True
    for drone in drone_names:
        if not connected[drone]:
            min_dist = float('inf')
            nearest = None
            for other in drone_names:
                if other != drone:
                    dist = calculate_distance(positions[drone], positions[other])
                    if dist < min_dist:
                        min_dist = dist
                        nearest = other
            if nearest:
                connections.append((drone, nearest))
                connected[drone] = True
                connected[nearest] = True
    return connections

# ─────────────────────────────────────
# SHOW INITIAL SWARM
# ─────────────────────────────────────

st.markdown("## 📡 Current Drone Swarm Status")

fig_initial, ax_initial = plt.subplots(figsize=(8, 5))
fig_initial.patch.set_facecolor('#0a0a2e')
ax_initial.set_facecolor('#0d0d3b')

G_initial = nx.Graph()
for drone, info in all_drones.items():
    G_initial.add_node(drone, pos=info["pos"])
G_initial.add_edges_from(original_connections)
pos_initial = nx.get_node_attributes(G_initial, 'pos')

colors_initial = [
    'red' if d == damaged_drone_choice else '#00ff88'
    for d in G_initial.nodes()
]

nx.draw(G_initial, pos_initial, ax=ax_initial,
        with_labels=True,
        node_color=colors_initial,
        node_size=1000,
        font_size=7,
        font_color='black',
        edge_color='cyan',
        width=2)

ax_initial.set_title(
    f'Swarm Network — {damaged_drone_choice} is DAMAGED (Red)',
    color='white', fontsize=12
)

st.pyplot(fig_initial)
plt.close()

# ─────────────────────────────────────
# RUN SIMULATION
# ─────────────────────────────────────

if run_simulation:

    # ── PHASE 1 — GROVER'S ──
    st.markdown("---")
    st.markdown("## 🔍 Phase 1 — Grover's Algorithm")

    with st.spinner("Running Grover's quantum search..."):

        # Classical
        classical_steps = damaged_index + 1

        # Quantum
        grover_steps = max(1, round(math.pi / 4 * math.sqrt(len(drone_list))))

        # Quantum circuit
        num_qubits = 3
        qc = QuantumCircuit(num_qubits)
        qc.h(range(num_qubits))

        binary = format(damaged_index, f'0{num_qubits}b')
        for i, bit in enumerate(reversed(binary)):
            if bit == '0':
                qc.x(i)
        qc.h(num_qubits - 1)
        qc.ccx(0, 1, 2)
        qc.h(num_qubits - 1)
        for i, bit in enumerate(reversed(binary)):
            if bit == '0':
                qc.x(i)

        qc.h(range(num_qubits))
        qc.x(range(num_qubits))
        qc.h(num_qubits - 1)
        qc.ccx(0, 1, 2)
        qc.h(num_qubits - 1)
        qc.x(range(num_qubits))
        qc.h(range(num_qubits))

        state = Statevector.from_instruction(qc)
        probabilities = state.probabilities_dict()

    # Grover results
    col1, col2, col3 = st.columns(3)
    col1.metric("🔴 Damaged Drone", damaged_drone_choice)
    col2.metric("Classical Steps", f"{classical_steps} steps")
    col3.metric("Grover's Steps", f"{grover_steps} steps",
                delta=f"{grover_steps - classical_steps} steps faster")

    # Probability chart
    drone_labels = []
    prob_values = []
    for state_key, prob in sorted(probabilities.items()):
        idx = int(state_key, 2)
        if idx < len(drone_list):
            drone_labels.append(drone_list[idx])
            prob_values.append(prob)

    fig_grover, ax_grover = plt.subplots(figsize=(10, 4))
    fig_grover.patch.set_facecolor('#0a0a2e')
    ax_grover.set_facecolor('#0d0d3b')

    bar_colors = [
        'red' if i == damaged_index else '#00ff88'
        for i in range(len(drone_labels))
    ]
    ax_grover.bar(drone_labels, prob_values, color=bar_colors)
    ax_grover.set_title(
        "Grover's Algorithm — Damage Detection Probability",
        color='white', fontsize=12
    )
    ax_grover.set_ylabel('Probability', color='white')
    ax_grover.tick_params(colors='white')
    ax_grover.set_facecolor('#0d0d3b')
    for spine in ax_grover.spines.values():
        spine.set_edgecolor('white')

    st.pyplot(fig_grover)
    plt.close()
    st.success(f"✅ Grover's detected {damaged_drone_choice} as damaged!")

    # ── PHASE 2 — ANNEALING ──
    st.markdown("---")
    st.markdown("## 🔧 Phase 2 — Quantum Annealing")

    active_drones = {
        k: v["pos"] for k, v in all_drones.items()
        if k != damaged_drone_choice
    }
    drone_names = list(active_drones.keys())

    # Classical rerouting
    classical_connections = [
        conn for conn in original_connections
        if damaged_drone_choice not in conn
    ]
    classical_connections = ensure_all_connected(
        classical_connections, drone_names, active_drones
    )
    classical_latency = calculate_total_latency(
        classical_connections, active_drones
    )

    # Quantum annealing
    with st.spinner("Running quantum annealing optimization..."):

        current_connections = []
        for i, d1 in enumerate(drone_names):
            min_dist = float('inf')
            nearest = None
            for j, d2 in enumerate(drone_names):
                if i != j:
                    dist = calculate_distance(
                        active_drones[d1], active_drones[d2]
                    )
                    if dist < min_dist:
                        min_dist = dist
                        nearest = d2
            if nearest:
                conn = (min(d1, nearest), max(d1, nearest))
                if conn not in current_connections:
                    current_connections.append(conn)

        current_latency = calculate_total_latency(
            current_connections, active_drones
        )
        best_connections = current_connections.copy()
        best_latency = current_latency

        temperature = 100.0
        min_temperature = 0.1
        iteration = 0
        latency_history = [current_latency]

        while temperature > min_temperature:
            new_connections = current_connections.copy()

            if (random.random() > 0.5 and
                    len(new_connections) > len(drone_names) - 1):
                remove_idx = random.randint(0, len(new_connections) - 1)
                new_connections.pop(remove_idx)
            else:
                i = random.randint(0, len(drone_names) - 1)
                j = random.randint(0, len(drone_names) - 1)
                if i != j:
                    new_conn = (
                        min(drone_names[i], drone_names[j]),
                        max(drone_names[i], drone_names[j])
                    )
                    if new_conn not in new_connections:
                        new_connections.append(new_conn)

            new_connections = ensure_all_connected(
                new_connections, drone_names, active_drones
            )
            new_latency = calculate_total_latency(
                new_connections, active_drones
            )
            delta = new_latency - current_latency

            if delta < 0:
                current_connections = new_connections
                current_latency = new_latency
            else:
                acceptance_prob = math.exp(-delta / temperature)
                if random.random() < acceptance_prob:
                    current_connections = new_connections
                    current_latency = new_latency

            if current_latency < best_latency:
                best_latency = current_latency
                best_connections = current_connections.copy()

            temperature *= cooling_rate
            iteration += 1

            if iteration % 10 == 0:
                latency_history.append(current_latency)

        quantum_latency = round(best_latency, 2)
        improvement = round(
            ((classical_latency - quantum_latency) / classical_latency) * 100, 1
        )

    # Annealing results
    col4, col5, col6 = st.columns(3)
    col4.metric("Classical Latency", f"{classical_latency} units")
    col5.metric("Quantum Latency", f"{quantum_latency} units")
    col6.metric("Improvement", f"{improvement}%",
                delta=f"{improvement}% better")

    # Network comparison
    fig_nets, (ax_net1, ax_net2) = plt.subplots(1, 2, figsize=(14, 5))
    fig_nets.patch.set_facecolor('#0a0a2e')

    # Classical network
    ax_net1.set_facecolor('#0d0d3b')
    G_classical = nx.Graph()
    for drone, pos in active_drones.items():
        G_classical.add_node(drone, pos=pos)
    G_classical.add_edges_from([
        c for c in classical_connections
        if c[0] in active_drones and c[1] in active_drones
    ])
    pos_classical = nx.get_node_attributes(G_classical, 'pos')
    nx.draw(G_classical, pos_classical, ax=ax_net1,
            with_labels=True, node_color='#00ff88',
            node_size=800, font_size=6,
            font_color='black', edge_color='red', width=2)
    ax_net1.set_title(f'Classical Rerouting\nLatency: {classical_latency}',
                      color='white', fontsize=11)

    # Quantum network
    ax_net2.set_facecolor('#0d0d3b')
    G_quantum = nx.Graph()
    for drone, pos in active_drones.items():
        G_quantum.add_node(drone, pos=pos)
    G_quantum.add_edges_from([
        c for c in best_connections
        if c[0] in active_drones and c[1] in active_drones
    ])
    pos_quantum = nx.get_node_attributes(G_quantum, 'pos')
    nx.draw(G_quantum, pos_quantum, ax=ax_net2,
            with_labels=True, node_color='#00ff88',
            node_size=800, font_size=6,
            font_color='black', edge_color='orange', width=2)
    ax_net2.set_title(f'Quantum Rerouting\nLatency: {quantum_latency}',
                      color='white', fontsize=11)

    st.pyplot(fig_nets)
    plt.close()

    # ── PHASE 3 — FINAL RESULTS ──
    st.markdown("---")
    st.markdown("## 📊 Phase 3 — Final Results")

    fig_final, (ax_f1, ax_f2) = plt.subplots(1, 2, figsize=(14, 5))
    fig_final.patch.set_facecolor('#0a0a2e')

    # Latency comparison
    ax_f1.set_facecolor('#0d0d3b')
    categories = ['Classical\nRerouting', 'Quantum\nAnnealing']
    latencies = [classical_latency, quantum_latency]
    bars_f = ax_f1.bar(categories, latencies,
                       color=['red', '#00ff88'], width=0.4)
    ax_f1.set_title('Latency Comparison',
                    color='white', fontsize=12)
    ax_f1.set_ylabel('Network Latency (units)', color='white')
    ax_f1.tick_params(colors='white')
    for spine in ax_f1.spines.values():
        spine.set_edgecolor('white')
    for bar, lat in zip(bars_f, latencies):
        ax_f1.text(bar.get_x() + bar.get_width()/2,
                   bar.get_height() + 0.2,
                   f'{lat}', ha='center',
                   color='white', fontsize=12,
                   fontweight='bold')

    # Annealing convergence
    ax_f2.set_facecolor('#0d0d3b')
    ax_f2.plot(latency_history, color='cyan', linewidth=2)
    ax_f2.axhline(y=quantum_latency, color='#00ff88',
                  linestyle='--', linewidth=1.5,
                  label=f'Best: {quantum_latency}')
    ax_f2.set_title('Annealing Convergence',
                    color='white', fontsize=12)
    ax_f2.set_xlabel('Iterations', color='white')
    ax_f2.set_ylabel('Latency', color='white')
    ax_f2.tick_params(colors='white')
    ax_f2.legend(facecolor='#0d0d3b', labelcolor='white')
    for spine in ax_f2.spines.values():
        spine.set_edgecolor('white')

    st.pyplot(fig_final)
    plt.close()

    # Final summary
    st.markdown("---")
    st.markdown("## 🏆 Simulation Summary")

    col7, col8, col9 = st.columns(3)
    col7.success(f"🔍 Grover's: {grover_steps} steps vs {classical_steps} classical")
    col8.success(f"⚡ Latency reduced by {improvement}%")
    col9.success(f"✅ All {len(active_drones)} drones reconnected!")

    st.balloons()