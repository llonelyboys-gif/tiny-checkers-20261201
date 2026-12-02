# Tiny Checkers engine

A checkers engine in a single Python file (`main.py`, under 4 KB)
that plays 8x8 English draughts against the house ladder.

## How it plays

- 32-square board; captures are compulsory, jumps continue with
  the same piece, and crowning ends the move. A game draws after
  40 plies without a capture, or 400 plies in all.
- Alpha-beta search with quiescence through every forced capture,
  iterative deepening to a fixed budget of 24,000 nodes a move,
  a transposition table, and move ordering (captures by victim,
  crowning, killer and history).
- Evaluation: material (man 100, king 300) plus piece-square terms
  for advancing men, central squares and back-rank guards.
- Deterministic: the search is sized by node count, never by the
  clock, and it uses no randomness, so a replay plays the same game.

## The protocol

It talks to the env at `MAKEFUN_ENV_URL` and nothing else:
`POST /game` serves the game in play, `POST /move` sends a move
as the squares its piece stands on (`c3d4`, `a3c5e7`), and the
program exits once `/game` answers `done`.
