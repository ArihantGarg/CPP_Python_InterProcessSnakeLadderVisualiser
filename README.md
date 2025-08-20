# 🎲 Snakes & Ladders Simulator

A fun **Snakes & Ladders** implementation in **C++** with a **Python-based board visualizer**.
The game supports multiple players, random dice rolls, and random snakes & ladders placement.
Each move updates a `board_state.json` file, which is visualized in Python.

---

## 📂 Project Structure

```
.
├── main.cpp             # C++ game logic
├── board_visual.py      # Python visualizer for the board
├── board_state.json     # Auto-generated game state (per move)
├── requirements.txt     # Python dependencies
└── README.md            # Documentation
```

---

## 🚀 How It Works

1. **C++ game engine (`main.cpp`)**

   * Simulates Snakes & Ladders game logic.
   * Handles dice rolls, teleports (snakes & ladders), and player turns.
   * Exports the game state after each move to `board_state.json`.

2. **Python visualizer (`board_visual.py`)**

   * Reads the `board_state.json`.
   * Draws the board as a grid with:

     * ✅ Numbered cells (zig-zag layout, like the real game).
     * 🟢 **Ladders** (green arrows).
     * 🔴 **Snakes** (red arrows).
     * 🌈 **Players** (colored circles with initials).
   * Updates after every move.

---

## 🛠️ Setup

### 1. Compile the C++ game

```bash
g++ -std=c++17 -o game main.cpp
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the game

```bash
./game
```

The game will:

* Simulate dice rolls and player turns.
* Update `board_state.json` after each move.
* Call the Python script to **visualize the board**.

---

## 📊 Example Visualization

* **Board cells**: Alternating light/dark squares (chessboard style).
* **Snakes**: Red arrows pointing down.
* **Ladders**: Green arrows pointing up.
* **Players**: Circles with initials, stacked if multiple land on the same square.
* **Legend**: Shows player colors and names.

---

## ⚡ Requirements

* C++17 or higher
* Python 3.8+
* [matplotlib](https://matplotlib.org/) (see `requirements.txt`)

---

## 🏆 Future Improvements

* ✅ Animate moves instead of opening a new window each turn.
* ✅ Save GIF/MP4 replay of the game.
* ✅ Support custom board sizes (e.g., 10×10, 15×15).
* ✅ Add interactive UI (Tkinter or PyGame frontend).

---
