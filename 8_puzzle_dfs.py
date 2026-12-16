# 8 Puzzle Problem using Depth First Search (DFS)
# 0 represents the blank tile

GOAL = (1, 2, 3,
        4, 5, 6,
        7, 8, 0)

# Moves of the blank: (name, row change, column change)
MOVES = [("Up", -1, 0), ("Down", 1, 0), ("Left", 0, -1), ("Right", 0, 1)]


def print_state(state):
    for i in range(0, 9, 3):
        print(" ".join("_" if x == 0 else str(x) for x in state[i:i + 3]))
    print()


def is_solvable(state):
    # A state is solvable if the number of inversions is even
    tiles = [x for x in state if x != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


def get_neighbours(state):
    neighbours = []
    blank = state.index(0)
    row, col = divmod(blank, 3)
    for name, dr, dc in MOVES:
        r, c = row + dr, col + dc
        if 0 <= r < 3 and 0 <= c < 3:
            new_pos = r * 3 + c
            new_state = list(state)
            new_state[blank], new_state[new_pos] = new_state[new_pos], new_state[blank]
            neighbours.append((name, tuple(new_state)))
    return neighbours


def dfs(start, max_depth):
    # Stack holds (state, path of moves, path of states)
    stack = [(start, [], [start])]
    visited = {start: 0}          # state : depth at which it was reached
    nodes_explored = 0

    while stack:
        state, moves, states = stack.pop()
        nodes_explored += 1

        if state == GOAL:
            return moves, states, nodes_explored

        depth = len(moves)
        if depth >= max_depth:
            continue

        # Push in reverse so that "Up" is explored first
        for name, next_state in reversed(get_neighbours(state)):
            if next_state not in visited or visited[next_state] > depth + 1:
                visited[next_state] = depth + 1
                stack.append((next_state, moves + [name], states + [next_state]))

    return None, None, nodes_explored


def read_state():
    print("Enter the start state row by row (use 0 for the blank).")
    values = []
    for i in range(3):
        row = input("Row " + str(i + 1) + ": ").split()
        values.extend(int(x) for x in row)
    return tuple(values)


def main():
    choice = input("Use default start state? (y/n): ").strip().lower()
    if choice == "y":
        start = (1, 2, 3,
                 4, 0, 6,
                 7, 5, 8)
    else:
        start = read_state()

    if sorted(start) != list(range(9)):
        print("Invalid input: enter the numbers 0 to 8 exactly once.")
        return

    print("\nStart state:")
    print_state(start)
    print("Goal state:")
    print_state(GOAL)

    if not is_solvable(start):
        print("This puzzle is not solvable.")
        return

    max_depth = 20
    moves, states, explored = dfs(start, max_depth)

    if moves is None:
        print("No solution found within depth", max_depth)
        print("Nodes explored:", explored)
        return

    print("Solution found!")
    print("Moves:", " -> ".join(moves) if moves else "Already at goal")
    print("Number of moves:", len(moves))
    print("Nodes explored:", explored)
    print("\nSteps:")
    for i, s in enumerate(states):
        print("Step", i, "" if i == 0 else "(" + moves[i - 1] + ")")
        print_state(s)


if __name__ == "__main__":
    main()
