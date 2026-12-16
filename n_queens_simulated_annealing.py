# N Queens Problem using Simulated Annealing
# state[c] = row of the queen in column c (one queen per column)

import math
import random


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
            if state[i] == state[j] or abs(state[i] - state[j]) == abs(i - j):
                h += 1
    return h


def random_neighbour(state):
    # Move one random queen to a random new row in its column
    n = len(state)
    nxt = list(state)
    col = random.randrange(n)
    new_row = random.randrange(n)
    while new_row == state[col]:
        new_row = random.randrange(n)
    nxt[col] = new_row
    return nxt


def simulated_annealing(initial, T=4.0, rate=0.995):
    current = list(initial)                                # Step 1
    h_current = attacking_pairs(current)
    best, h_best = list(current), h_current
    iteration = 0

    while h_current > 0 and T > 0.001:                     # Step 2
        nxt = random_neighbour(current)                    # 2a
        h_next = attacking_pairs(nxt)
        delta = h_next - h_current                         # 2b

        if delta < 0:                                      # 2c: better, always accept
            current, h_current = nxt, h_next
        elif random.random() < math.exp(-delta / T):       # worse or equal: accept with probability
            current, h_current = nxt, h_next

        if h_current < h_best:                             # 2d
            best, h_best = list(current), h_current

        T = T * rate                                       # 2e
        iteration += 1
        if iteration % 100 == 0:
            print("Iteration", iteration, ": T =", round(T, 4), " h =", h_current, " best h =", h_best)

    print("Stopped after", iteration, "iterations, final T =", round(T, 4))
    return best, h_best


def main():
    n = int(input("Enter number of queens (n >= 4): "))
    if n < 4:
        print("No solution exists for n less than 4.")
        return

    choice = input("Random start placement? (y/n): ").strip().lower()
    if choice == "y":
        initial = [random.randrange(n) for _ in range(n)]
    else:
        print("Enter the row (1 to " + str(n) + ") of the queen in each column:")
        initial = [int(input("Column " + str(c + 1) + ": ")) - 1 for c in range(n)]

    print("\nInitial state, h =", attacking_pairs(initial))
    print_board(initial)

    best, h_best = simulated_annealing(initial)

    if h_best == 0:                                        # Step 3
        print("\nSolution found!")
        print_board(best)
        print("Queen rows by column:", [r + 1 for r in best])
    else:
        print("\nSolution not found. Best state, h =", h_best)
        print_board(best)


if __name__ == "__main__":
    main()
