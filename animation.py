# animation.py
# Quantum Drone Swarm — Movie Style Animation

import matplotlib
matplotlib.use('Agg')

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as patches
import networkx as nx
import math

# ─────────────────────────────────────
# DRONE DATA
# ─────────────────────────────────────

drone_positions = {
    "D1": np.array([1.0, 4.0]),
    "D2": np.array([3.0, 6.0]),
    "D3": np.array([5.0, 5.0]),
    "D4": np.array([7.0, 6.0]),  # DAMAGED
    "D5": np.array([2.0, 2.0]),
    "D6": np.array([4.0, 3.0]),
    "D7": np.array([6.0, 2.0]),
    "D8": np.array([8.0, 3.0]),
}

original_connections = [
    ("D1", "D2"), ("D2", "D3"), ("D3", "D4"),
    ("D4", "D8"), ("D1", "D5"), ("D5", "D6"),
    ("D6", "D7"), ("D7", "D8"), ("D2", "D6"),
    ("D3", "D7"),
]

quantum_connections = [
    ("D1", "D2"), ("D2", "D3"), ("D1", "D5"),
    ("D5", "D6"), ("D6", "D7"), ("D7", "D8"),
    ("D2", "D6"), ("D3", "D7"), ("D3", "D8"),
]

damaged_drone = "D4"

# ─────────────────────────────────────
# FIGURE SETUP
# ─────────────────────────────────────

fig, ax = plt.subplots(figsize=(12, 8))
fig.patch.set_facecolor('#000011')
ax.set_facecolor('#000011')
ax.set_xlim(-0.5, 10)
ax.set_ylim(-0.5, 8.5)
ax.axis('off')

# ─────────────────────────────────────
# ANIMATION PHASES
# ─────────────────────────────────────

# Total frames per phase
PHASE1_FRAMES = 40   # Drones flying in formation
PHASE2_FRAMES = 30   # Drone gets damaged
PHASE3_FRAMES = 40   # Grover's running
PHASE4_FRAMES = 40   # Annealing rerouting
PHASE5_FRAMES = 40   # Mission continues
TOTAL_FRAMES = (PHASE1_FRAMES + PHASE2_FRAMES +
                PHASE3_FRAMES + PHASE4_FRAMES + PHASE5_FRAMES)

def get_phase(frame):
    if frame < PHASE1_FRAMES:
        return 1, frame
    elif frame < PHASE1_FRAMES + PHASE2_FRAMES:
        return 2, frame - PHASE1_FRAMES
    elif frame < PHASE1_FRAMES + PHASE2_FRAMES + PHASE3_FRAMES:
        return 3, frame - PHASE1_FRAMES - PHASE2_FRAMES
    elif frame < PHASE1_FRAMES + PHASE2_FRAMES + PHASE3_FRAMES + PHASE4_FRAMES:
        return 4, frame - PHASE1_FRAMES - PHASE2_FRAMES - PHASE3_FRAMES
    else:
        return 5, frame - PHASE1_FRAMES - PHASE2_FRAMES - PHASE3_FRAMES - PHASE4_FRAMES

def draw_grid():
    # Draw background grid like military HUD
    for x in range(0, 11):
        ax.axvline(x, color='#003300', linewidth=0.3, alpha=0.5)
    for y in range(0, 9):
        ax.axhline(y, color='#003300', linewidth=0.3, alpha=0.5)

def draw_connections(connections, positions, color, alpha, style='-'):
    for conn in connections:
        if conn[0] in positions and conn[1] in positions:
            p1 = positions[conn[0]]
            p2 = positions[conn[1]]
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                    color=color, alpha=alpha,
                    linewidth=1.5, linestyle=style)

def draw_drones(positions, damaged=None, hide_damaged=False,
                pulse=0, grover_highlight=None):
    for name, pos in positions.items():
        if hide_damaged and name == damaged:
            continue

        if name == damaged and not hide_damaged:
            # Damaged drone — red pulsing
            size = 200 + pulse * 100
            ax.scatter(pos[0], pos[1], s=size,
                      color='red', zorder=5, alpha=0.8)
            ax.scatter(pos[0], pos[1], s=50,
                      color='white', zorder=6)
            # Explosion rings
            if pulse > 0:
                circle = plt.Circle((pos[0], pos[1]),
                                   pulse * 0.5,
                                   color='orange',
                                   fill=False,
                                   linewidth=2,
                                   alpha=max(0, 1 - pulse))
                ax.add_patch(circle)
        elif grover_highlight and name == grover_highlight:
            # Grover's found this drone — bright yellow
            ax.scatter(pos[0], pos[1], s=400,
                      color='yellow', zorder=5, alpha=0.9)
            ax.scatter(pos[0], pos[1], s=100,
                      color='white', zorder=6)
        else:
            # Normal active drone — green
            ax.scatter(pos[0], pos[1], s=200,
                      color='#00ff88', zorder=5, alpha=0.9)
            ax.scatter(pos[0], pos[1], s=50,
                      color='white', zorder=6)

        # Drone label
        if not (hide_damaged and name == damaged):
            ax.text(pos[0], pos[1] + 0.35, name,
                   color='white', fontsize=7,
                   ha='center', fontweight='bold')

def draw_status(phase, phase_frame):
    # Top title
    ax.text(5, 8.1,
            "QuDrone — Quantum Defence Swarm System",
            color='#00ff88', fontsize=13,
            ha='center', fontweight='bold')

    # Phase status box
    status_messages = {
        1: ("PHASE 1", "🚁 Swarm flying in formation", '#00ff88'),
        2: ("PHASE 2", "💥 ALERT — Drone D4 damaged!", 'red'),
        3: ("PHASE 3", "⚛  Grover's Algorithm searching...", 'yellow'),
        4: ("PHASE 4", "🔧 Quantum Annealing rerouting...", 'orange'),
        5: ("PHASE 5", "✅ Mission continues — Swarm restored!", '#00ff88'),
    }

    phase_title, message, color = status_messages[phase]

    ax.text(0, 7.8, phase_title,
            color=color, fontsize=10,
            fontweight='bold')
    ax.text(0, 7.4, message,
            color=color, fontsize=9)

    # Bottom stats
    ax.text(0, -0.3,
            f"Drones Active: {7 if phase >= 2 else 8}   "
            f"Classical Latency: 20.33   "
            f"Quantum Latency: 8.60   "
            f"Improvement: 57.7%",
            color='cyan', fontsize=8)

    # Grover's progress bar
    if phase == 3:
        progress = phase_frame / PHASE3_FRAMES
        ax.text(7, 7.8, f"Quantum Search: {int(progress*100)}%",
                color='yellow', fontsize=9)
        ax.barh(7.5, progress * 2.5, height=0.2,
                left=7, color='yellow', alpha=0.7)

    # Annealing temperature
    if phase == 4:
        temp = 100 * (0.95 ** (phase_frame * 3))
        ax.text(7, 7.8, f"Temperature: {temp:.1f}°",
                color='orange', fontsize=9)
        ax.text(7, 7.5, f"Cooling down...",
                color='orange', fontsize=8)

# ─────────────────────────────────────
# ANIMATION FUNCTION
# ─────────────────────────────────────

def animate(frame):
    ax.clear()
    ax.set_facecolor('#000011')
    ax.set_xlim(-0.5, 10)
    ax.set_ylim(-0.5, 8.5)
    ax.axis('off')

    phase, phase_frame = get_phase(frame)

    # Draw background grid
    draw_grid()

    # ── Phase 1 — Formation flying ──
    if phase == 1:
        # Drones gently hovering with small movement
        hover = math.sin(frame * 0.3) * 0.1
        hovering_positions = {
            k: v + np.array([0, hover])
            for k, v in drone_positions.items()
        }
        draw_connections(original_connections,
                        hovering_positions, '#00ffff', 0.6)
        draw_drones(hovering_positions)
        draw_status(1, phase_frame)

    # ── Phase 2 — Drone gets damaged ──
    elif phase == 2:
        pulse = phase_frame / PHASE2_FRAMES
        draw_connections(original_connections,
                        drone_positions, '#00ffff', 0.3)
        draw_drones(drone_positions,
                   damaged=damaged_drone, pulse=pulse)
        draw_status(2, phase_frame)

    # ── Phase 3 — Grover's searching ──
    elif phase == 3:
        # Flash through drones showing search
        search_index = int((phase_frame / PHASE3_FRAMES) * 4)
        search_order = ["D1", "D2", "D3", "D4"]
        current_search = search_order[min(search_index,
                                         len(search_order)-1)]

        # Broken connections — D4 removed
        active_conns = [c for c in original_connections
                       if damaged_drone not in c]
        draw_connections(active_conns,
                        drone_positions, '#00ffff', 0.3)

        # Scanning effect
        if phase_frame % 5 < 3:
            draw_drones(drone_positions,
                       damaged=damaged_drone,
                       hide_damaged=False,
                       grover_highlight=current_search)
        else:
            draw_drones(drone_positions,
                       damaged=damaged_drone)

        draw_status(3, phase_frame)

    # ── Phase 4 — Annealing rerouting ──
    elif phase == 4:
        progress = phase_frame / PHASE4_FRAMES

        # Gradually draw new quantum connections
        num_conns = int(progress * len(quantum_connections))
        current_conns = quantum_connections[:num_conns]

        draw_connections(current_conns,
                        drone_positions, 'orange', 0.8)
        draw_drones(drone_positions,
                   damaged=damaged_drone,
                   hide_damaged=True)
        draw_status(4, phase_frame)

    # ── Phase 5 — Mission continues ──
    elif phase == 5:
        hover = math.sin(frame * 0.3) * 0.1
        hovering_positions = {
            k: v + np.array([0, hover])
            for k, v in drone_positions.items()
            if k != damaged_drone
        }
        draw_connections(quantum_connections,
                        hovering_positions, '#00ff88', 0.8)
        draw_drones(hovering_positions)
        draw_status(5, phase_frame)

        # Victory text
        if phase_frame > 20:
            ax.text(5, 4,
                    "QUANTUM REROUTING COMPLETE!",
                    color='#00ff88', fontsize=14,
                    ha='center', fontweight='bold',
                    alpha=min(1, (phase_frame-20)/10))

# ─────────────────────────────────────
# RUN AND SAVE
# ─────────────────────────────────────

print("Creating animation — please wait 1-2 minutes...")
print("This will save as quantum_drone_animation.gif")

anim = animation.FuncAnimation(
    fig,
    animate,
    frames=TOTAL_FRAMES,
    interval=80,
    repeat=True
)

# Save as GIF
writer = animation.PillowWriter(fps=12)
anim.save('quantum_drone_animation.gif', writer=writer)

print("✅ Animation saved as quantum_drone_animation.gif")
print("Open the file to watch the full animation!")