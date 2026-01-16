# ♟️ Chessy — Enhanced Edition (Python + Pygame)

Chessy is a complete **Chess Game + Built-in Chess Engine** made in **Python using Pygame**.  
It focuses on **smooth gameplay, high FPS, fast logic, and a responsive UI**, while also providing a working AI opponent.

---

## 🚀 Project Highlights

### 🎮 Gameplay
- Fully playable **chess board** with mouse controls
- Play modes:
  - **Human vs Human**
  - **Human vs AI**
- Supports smooth interaction:
  - Select piece by clicking
  - Shows all legal moves instantly
  - Move execution + animations

---

## 🧠 Chess Engine (AI)

Chessy includes a custom chess engine built from scratch (no Stockfish required).

### Engine Core
- **Minimax Algorithm**
- **Alpha-Beta Pruning**
- **Move Ordering** (captures prioritized)
- **Quiescence Search** (avoids shallow “bad trades”)

### Evaluation System
The engine evaluates positions using:
- **Material values** (Pawn, Knight, Bishop, Rook, Queen, King)
- **Piece-Square Tables (PST)** for positional advantage
- **Midgame / Endgame King tables**

An **evaluation bar** is shown beside the board to represent advantage.

---

## ✅ Chess Rules Implemented
- Legal move generation for all pieces
- Captures and standard movement rules
- **Castling**
- **En-Passant**
- **Pawn Promotion**
  - User gets a popup choice
  - AI auto-promotes to Queen during search
- **Check detection**
- **Checkmate and Stalemate detection**

---

## 🎨 UI / UX Features
- Clean chessboard with coordinates (a-h, 1-8)
- Highlights:
  - Selected square highlight
  - Legal moves with indicators
  - Capture moves shown differently (red circle)
  - Last move highlight
- Smooth piece movement animation
- Notification system for important events (like Check)

---

## ⚡ Performance & Optimization
This project is optimized for speed and smoothness:

✅ Faster board copying (replaces heavy deep copying)  
✅ Static board rendering cache (boosts FPS)  
✅ AI runs on a separate thread (UI stays responsive)  
✅ Controlled AI search time to prevent freezing  
✅ Cleaner logic flow for stable performance

---

## 🎮 Controls
- **Mouse Left Click** → Select & move pieces
- Buttons:
  - **RESIGN**
  - **DRAW**
  - **NEW GAME**
- Menu:
  - **1** → Play vs AI (random color)
  - **2** → Human vs Human
  - **ESC** → Exit

---

## 🔥 Goal of the Project
To build a **fully functional chess game with an AI engine**, similar in experience to online chess platforms, with:
- fast gameplay
- smooth UI and animations
- engine evaluation system
- scalable design for future upgrades

---

## 🌟 Future Upgrades (Optional)
- Transposition Table (Zobrist Hash) for faster AI
- Stronger evaluation: mobility, king safety, pawn structure
- Opening book and endgame improvements
- Move notation (SAN/UCI) and PGN export
- Better analysis mode like chess.com insights
