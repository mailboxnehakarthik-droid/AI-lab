# 8 Puzzle Problem using A* Search
# Heuristics: Misplaced Tiles and Manhattan Distance
# 0 represents the blank tile

import heapq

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


def misplaced_tiles(state):
    # Count tiles (not the blank) that are not in their goal position
    count = 0
    for i in range(9):
        if state[i] != 0 and state[i] != GOAL[i]:
            count += 1
    return count


def manhattan(state):
    # Sum of |row diff| + |col diff| for each tile
    total = 0
    for i in range(9):
        tile = state[i]
        if tile != 0:
            goal_index = GOAL.index(tile)
            r1, c1 = divmod(i, 3)
            r2, c2 = divmod(goal_index, 3)
            total += abs(r1 - r2) + abs(c1 - c2)
    return total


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


def astar(start, goal, h):
    g = {start: 0}                                   # Step 1
    parent = {start: (None, None)}                   # state : (parent state, move)
    open_list = [(h(start), 0, start)]               # Step 2: (f, g, state)
    closed = set()
    nodes_expanded = 0

    while open_list:                                 # Step 3
        f, g_n, n = heapq.heappop(open_list)         # 3a: lowest f

        if n in closed:                              # skip old duplicate entries
            continue

        if n == goal:                                # 3b: trace parents
            path, moves = [], []
            while n is not None:
                path.append(n)
                p, move = parent[n]
                if move:
                    moves.append(move)
                n = p
            return path[::-1], moves[::-1], nodes_expanded

        closed.add(n)                                # 3c
        nodes_expanded += 1

        for name, m in get_neighbours(n):            # 3d
            if m in closed:
                continue
            g_m = g_n + 1
            if m not in g or g_m < g[m]:             # keep only the better path
                g[m] = g_m
                parent[m] = (n, name)
                f_m = g_m + h(m)
                heapq.heappush(open_list, (f_m, g_m, m))

    return None, None, nodes_expanded                # Step 4


def read_state():
    print("Enter the start state row by row (use 0 for the blank).")
    values = []
    for i in range(3):
        row = input("Row " + str(i + 1) + ": ").split()
        values.extend(int(x) for x in row)
    return tuple(values)


def run(start, name, h):
    print("=" * 40)
    print("A* with", name, "heuristic")
    print("=" * 40)
    path, moves, expanded = astar(start, GOAL, h)
    if path is None:
        print("No solution")
        return
    print("Moves:", " -> ".join(moves) if moves else "Already at goal")
    print("Number of moves:", len(moves))
    print("Nodes expanded:", expanded)
    print("\nSteps:")
    for i, s in enumerate(path):
        g_val = i
        h_val = h(s)
        label = "Start" if i == 0 else moves[i - 1]
        print("Step", i, "(" + label + ")  g =", g_val, " h =", h_val, " f =", g_val + h_val)
        print_state(s)


def main():
    choice = input("Use default start state? (y/n): ").strip().lower()
    if choice == "y":
        start = (8, 1, 3,
                 4, 0, 2,
                 7, 6, 5)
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

    run(start, "Misplaced Tiles", misplaced_tiles)
    run(start, "Manhattan Distance", manhattan)


if __name__ == "__main__":
    main()