# 1_drone_swarm.py
# This file creates our drone swarm and visualizes it

import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

# ─────────────────────────────────────
# STEP 1 — Create the drones
# ─────────────────────────────────────

drones = {
    "Drone_1": {"pos": (1, 4), "status": "active"},
    "Drone_2": {"pos": (3, 6), "status": "active"},
    "Drone_3": {"pos": (5, 5), "status": "active"},
    "Drone_4": {"pos": (7, 6), "status": "damaged"},  # This drone is damaged
    "Drone_5": {"pos": (2, 2), "status": "active"},
    "Drone_6": {"pos": (4, 3), "status": "active"},
    "Drone_7": {"pos": (6, 2), "status": "active"},
    "Drone_8": {"pos": (8, 3), "status": "active"},
}

# ─────────────────────────────────────
# STEP 2 — Build the communication network
# ─────────────────────────────────────

G = nx.Graph()

for drone_name, drone_info in drones.items():
    G.add_node(drone_name, pos=drone_info["pos"])

connections = [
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

G.add_edges_from(connections)

# ─────────────────────────────────────
# STEP 3 — Draw the swarm visually
# ─────────────────────────────────────

pos = nx.get_node_attributes(G, "pos")

node_colors = []
for drone_name in G.nodes():
    if drones[drone_name]["status"] == "damaged":
        node_colors.append("red")
    else:
        node_colors.append("green")

plt.figure(figsize=(10, 7))

nx.draw(
    G,
    pos,
    with_labels=True,
    node_color=node_colors,
    node_size=1500,
    font_size=8,
    font_color="white",
    edge_color="blue",
    width=2,
)

plt.title("Drone Swarm Communication Network\nGreen = Active | Red = Damaged", 
          fontsize=14)
plt.tight_layout()
plt.savefig("drone_swarm.png")
plt.show()

print("Swarm visualization saved as drone_swarm.png")
print("\nDrone Status:")
for drone_name, info in drones.items():
    print(f"  {drone_name} — Position: {info['pos']} — Status: {info['status']}")