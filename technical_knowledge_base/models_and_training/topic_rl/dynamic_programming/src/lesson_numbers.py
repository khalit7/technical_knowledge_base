# Counts quoted in lesson 2 that are not in the world's numbers.json. Run: python3 lesson_numbers.py
import math
cells, moves = 15, 4                                  # the room: 15 cells you can be in (d4 ends the walk), 4 moves
print("look-ups per sweep, room:", cells * moves * 1)            # one landing cell per move
print("look-ups per sweep, slippery floor:", cells * moves * 3)  # three possible landing cells per move
# section 3: a direct solve of the 15 equations (about n^3) against 701 sweeps of 60 look-ups
print("direct solve, 15^3:", 15 ** 3, "; 701 sweeps x 60 look-ups:", 701 * cells * moves)
# the route-as-tokens bridge: a prefix is a state while it has no END and fewer than 10 tokens
print("bridge prefixes (states):", sum(4 ** k for k in range(10)))
# an LLM, counted the same way: a 128K vocabulary (Llama 3) and answers capped at 1,000 tokens; unfinished prefixes
# have 0 to 999 tokens, so there are 1 + V + V^2 + ... + V^999 of them
import sys; sys.set_int_max_str_digits(20000)
V = 128000
print("digits of the LLM prefix count:", len(str((V ** 1000 - 1) // (V - 1))))
