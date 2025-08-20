import json
import sys
import os
import matplotlib.pyplot as plt
from collections import defaultdict
import numpy as np
from matplotlib.patches import PathPatch, Circle, Rectangle
from matplotlib.path import Path

# Ensure images directory exists
os.makedirs("images", exist_ok=True)

def position_to_coords(pos, n):
    """Convert board index (0..n^2) to (x,y) coords; 0 means left of 1."""
    if pos == 0:  # "off-board" start
        return -1, 0
    pos -= 1
    row = pos // n
    col = pos % n
    if row % 2 == 0:
        x = col
    else:
        x = n - 1 - col
    y = row
    return x, y

def draw_snake(ax, start, end):
    """Draw snake as curved body with circular head (start) and tapered tail (end)."""
    x1, y1 = start   # head (higher number, snake mouth)
    x2, y2 = end     # tail (lower number)

    dx, dy = (x2 - x1), (y2 - y1)
    dist = np.hypot(dx, dy) + 1e-6
    wiggle = 0.6
    px, py = (-dy / dist, dx / dist)
    ctrl1 = (x1 + 0.33 * dx + wiggle * px, y1 + 0.33 * dy + wiggle * py)
    ctrl2 = (x1 + 0.66 * dx - wiggle * px, y1 + 0.66 * dy - wiggle * py)

    verts = [(x1 + 0.5, y1 + 0.5), ctrl1, ctrl2, (x2 + 0.5, y2 + 0.5)]
    path = Path(verts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
    body = PathPatch(path, edgecolor="#1b5e20", lw=4,
                     facecolor="none", alpha=0.9, zorder=3)
    ax.add_patch(body)

    # Head
    head_center = np.array([x1 + 0.5, y1 + 0.5])
    head = Circle(tuple(head_center), radius=0.18,
                  facecolor="#43a047", edgecolor="black", lw=1.6, zorder=6)
    ax.add_patch(head)

    # Eyes
    tvec = head_center - np.array(ctrl1)
    if np.hypot(*tvec) < 1e-6:
        tvec = np.array([0, -1.0])
    u = tvec / np.linalg.norm(tvec)
    perp = np.array([-u[1], u[0]])
    for offset in [+0.08, -0.08]:
        eye_center = head_center + u * 0.05 + perp * offset
        ax.add_patch(Circle(tuple(eye_center), radius=0.03,
                            facecolor="white", edgecolor="black", lw=0.7, zorder=7))
        ax.add_patch(Circle(tuple(eye_center + u * 0.01), radius=0.015,
                            facecolor="black", zorder=8))

    # Tail
    tail_center = np.array([x2 + 0.5, y2 + 0.5])
    tvec_tail = tail_center - np.array(ctrl2)
    if np.hypot(*tvec_tail) < 1e-6:
        tvec_tail = np.array([0, -1.0])
    utail = tvec_tail / np.linalg.norm(tvec_tail)
    perp_tail = np.array([-utail[1], utail[0]])
    tail_pts = [
        tail_center,
        tail_center - utail * 0.25 + perp_tail * 0.08,
        tail_center - utail * 0.25 - perp_tail * 0.08
    ]
    ax.add_patch(plt.Polygon(tail_pts, closed=True,
                             facecolor="#0d3d17", edgecolor="black",
                             lw=1.2, zorder=4))

def draw_board(state, save_path="images/board.png"):
    n = int(state["board_size"] ** 0.5)

    plt.figure(figsize=(10, 10))
    ax = plt.gca()

    # Background squares (slightly bluish-gray gradient style)
    for row in range(n):
        for col in range(n):
            color = "#dbe9f6" if (row + col) % 2 == 0 else "#f0f4f7"
            ax.add_patch(Rectangle((col, row), 1, 1,
                                   facecolor=color, edgecolor="black", lw=0.8))

    # Square numbers
    for i in range(1, state["board_size"] + 1):
        x, y = position_to_coords(i, n)
        ax.text(x + 0.5, y + 0.5, str(i), fontsize=15,
                ha='center', va='center', alpha=0.65, color="black")

        # Teleports
    for tp in state["teleports"]:
        x1, y1 = position_to_coords(tp["start"], n)
        x2, y2 = position_to_coords(tp["end"], n)
        if tp["end"] > tp["start"]:  # Ladder
            # Wooden ladder: rails + rungs
            ax.plot([x1 + 0.42, x2 + 0.42], [y1 + 0.42, y2 + 0.42],
                    color="#8d5524", linewidth=3.5, zorder=2)
            ax.plot([x1 + 0.58, x2 + 0.58], [y1 + 0.58, y2 + 0.58],
                    color="#8d5524", linewidth=3.5, zorder=2)
            for t in np.linspace(0.05, 0.95, 6):
                ax.plot([x1 + 0.42 + t * (x2 - x1), x1 + 0.58 + t * (x2 - x1)],
                        [y1 + 0.42 + t * (y2 - y1), y1 + 0.58 + t * (y2 - y1)],
                        color="#d7ccc8", linewidth=2, zorder=2)
        else:  # Snake
            draw_snake(ax, (x1, y1), (x2, y2))


    # Assign colors to players
    colors = {}
    palette = plt.cm.tab10.colors
    for i, p in enumerate(state["players"]):
        colors[p["name"]] = palette[i % len(palette)]

    # Find current mover if any
    current_mover = None
    if "last_move" in state:
        current_mover = state["last_move"]["player"]

    # Draw players
    player_positions = defaultdict(list)
    for p in state["players"]:
        player_positions[p["position"]].append(p["name"])

    for pos, players in player_positions.items():
        x, y = position_to_coords(pos, n)
        if len(players) == 1:
            name = players[0]
            if name == current_mover:
                # Highlighted border
                ax.text(x + 0.5, y + 0.5, name,
                        fontsize=13, ha='center', va='center',
                        bbox=dict(facecolor=colors[name],
                                  edgecolor="yellow", linewidth=2.5,
                                  boxstyle='circle,pad=0.35', alpha=1.0), zorder=12)
            else:
                ax.text(x + 0.5, y + 0.5, name,
                        fontsize=12, ha='center', va='center',
                        bbox=dict(facecolor=colors[name],
                                  edgecolor='black', boxstyle='circle,pad=0.3', alpha=0.95), zorder=10)
        else:
            offsets = [(-0.22, 0.22), (0.22, 0.22), (-0.22, -0.22), (0.22, -0.22)]
            if len(players) <= 4:
                for i, name in enumerate(players):
                    dx, dy = offsets[i]
                    edgecol = "yellow" if name == current_mover else "black"
                    ax.text(x + 0.5 + dx, y + 0.5 + dy, name,
                            fontsize=12, ha='center', va='center',
                            bbox=dict(facecolor=colors[name],
                                      edgecolor=edgecol, linewidth=2 if name == current_mover else 1,
                                      boxstyle='circle,pad=0.3', alpha=0.95), zorder=11)
            else:
                R = 0.24
                for i, name in enumerate(players):
                    ang = 2 * np.pi * i / len(players)
                    dx, dy = R * np.cos(ang), R * np.sin(ang)
                    edgecol = "yellow" if name == current_mover else "black"
                    ax.text(x + 0.5 + dx, y + 0.5 + dy, name,
                            fontsize=12, ha='center', va='center',
                            bbox=dict(facecolor=colors[name],
                                      edgecolor=edgecol, linewidth=2 if name == current_mover else 1,
                                      boxstyle='circle,pad=0.3', alpha=0.95), zorder=11)

    # Draw last move arrow + top text
    if "last_move" in state:
        from_pos = state["last_move"]["from"]
        to_pos = state["last_move"]["to"]
        player = state["last_move"]["player"]

        x1, y1 = position_to_coords(from_pos, n)
        x2, y2 = position_to_coords(to_pos, n)
        ax.arrow(x1 + 0.5, y1 + 0.5, (x2 - x1), (y2 - y1),
                 head_width=0.45, linewidth=3.2, length_includes_head=True,
                 color=colors.get(player, "blue"), linestyle="--", zorder=5)

        plt.title(f"{player} moved from {from_pos} to {to_pos}",
                  fontsize=16, weight="bold", color=colors.get(player, "blue"))

    ax.set_xlim(-1, n)
    ax.set_ylim(0, n)
    ax.set_aspect('equal')
    ax.axis('off')

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 board_visual.py board_state.json")
        return
    with open(sys.argv[1], "r") as f:
        state = json.load(f)

    step_num = sum([len(files) for _, _, files in os.walk("images")])
    save_path = f"images/board_{step_num:03d}.png"
    draw_board(state, save_path)

if __name__ == "__main__":
    main()
