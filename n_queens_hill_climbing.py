# N Queens Problem using Hill Climbing
# state[c] = row of the queen in column c (one queen per column)

import random

MAX_SIDEWAYS = 100


def print_board(state):
    n = len(state)
    for r in range(n):
        print(" ".join("Q" if state[c] == r else "." for c in range(n)))
    print()


def attacking_pairs(state):
    # h = number of pairs of queens that attack each other
    n = len(state)
    h = 0
    for i in range(n):
        for j in range(i + 1, n):
            same_row = state[i] == state[j]
            same_diagonal = abs(state[i] - state[j]) == abs(i - j)
            if same_row or same_diagonal:
                h += 1
    return h


def best_neighbour(state):
    # Move one queen within its column; return the neighbour with lowest h
    n = len(state)
    best_h = None
    best_states = []
    for col in range(n):
        for row in range(n):
            if row != state[col]:
                neighbour = list(state)
                neighbour[col] = row
                h = attacking_pairs(neighbour)
                if best_h is None or h < best_h:
                    best_h = h
                    best_states = [neighbour]
                elif h == best_h:
                    best_states.append(neighbour)
    # Pick randomly among equally good neighbours
    return random.choice(best_states), best_h


def hill_climbing(state):
    current = list(state)                              # Step 1
    h_current = attacking_pairs(current)               # Step 2
    sideways = 0
    step = 0

    print("Initial state, h =", h_current)
    print_board(current)

    while True:                                        # Step 3
        if h_current == 0:                             # 3f (checked first)
            print("Solution found in", step, "steps!")
            return current, h_current

        best, h_best = best_neighbour(current)         # 3a, 3b

        if h_best > h_current:                         # 3c
            print("Stuck at local optimum (no better neighbour).")
            break

        if h_best == h_current:                        # 3d
            if sideways >= MAX_SIDEWAYS:
                print("Stuck on a plateau (sideways move limit reached).")
                break
            sideways += 1
        else:
            sideways = 0

        current, h_current = best, h_best              # 3e
        step += 1
        print("Step", step, ": h =", h_current)

    return current, h_current


def main():
    n = int(input("Enter number of queens (n >= 4): "))
    if n < 4:
        print("No solution exists for n less than 4.")
        return

    choice = input("Random start placement? (y/n): ").strip().lower()
    if choice == "y":
        state = [random.randrange(n) for _ in range(n)]
    else:
        print("Enter the row (1 to " + str(n) + ") of the queen in each column:")
        state = []
        for c in range(n):
            row = int(input("Column " + str(c + 1) + ": "))
            state.append(row - 1)

    final, h = hill_climbing(state)

    print("\nFinal state, h =", h)                     # Step 4
    print_board(final)
    print("Queen rows by column:", [r + 1 for r in final])


if __name__ == "__main__":
    main()
