# Alpha Beta Pruning on a game tree
# The tree is built from: depth, branching factor, and the leaf values (left to right)

NEG_INF = float("-inf")
POS_INF = float("inf")

visited_leaves = []
pruned = []


def fmt(x):
    if x == NEG_INF:
        return "-inf"
    if x == POS_INF:
        return "+inf"
    return str(x)


def build_tree(leaves, branching, depth):
    # Group leaf values into a nested list tree
    level = list(leaves)
    for _ in range(depth):
        level = [level[i:i + branching] for i in range(0, len(level), branching)]
    return level[0]


def leaves_of(node):
    if not isinstance(node, list):
        return [node]
    result = []
    for child in node:
        result += leaves_of(child)
    return result


def alpha_beta(node, alpha, beta, is_max, name, depth):
    pad = "   " * depth

    if not isinstance(node, list):                          # Step 1: leaf
        visited_leaves.append(node)
        print(pad + name, "leaf =", node)
        return node

    role = "MAX" if is_max else "MIN"
    print(pad + name, "(" + role + ")  α =", fmt(alpha), " β =", fmt(beta))

    if is_max:                                              # Step 2
        v = NEG_INF
        for i, child in enumerate(node):
            v = max(v, alpha_beta(child, alpha, beta, False, name + str(i + 1), depth + 1))
            alpha = max(alpha, v)
            if beta <= alpha:
                cut = node[i + 1:]
                if cut:
                    cut_leaves = sum((leaves_of(c) for c in cut), [])
                    pruned.extend(cut_leaves)
                    print(pad + "   PRUNE at", name, "(β =", fmt(beta), "<= α =", fmt(alpha) + "), skipping leaves", cut_leaves)
                break
    else:                                                   # Step 3
        v = POS_INF
        for i, child in enumerate(node):
            v = min(v, alpha_beta(child, alpha, beta, True, name + str(i + 1), depth + 1))
            beta = min(beta, v)
            if beta <= alpha:
                cut = node[i + 1:]
                if cut:
                    cut_leaves = sum((leaves_of(c) for c in cut), [])
                    pruned.extend(cut_leaves)
                    print(pad + "   PRUNE at", name, "(β =", fmt(beta), "<= α =", fmt(alpha) + "), skipping leaves", cut_leaves)
                break

    print(pad + name, "returns", v)
    return v


def main():
    choice = input("Use default tree? (y/n): ").strip().lower()
    if choice == "y":
        depth, branching = 3, 2
        leaves = [3, 5, 6, 9, 1, 2, 0, -1]
    else:
        depth = int(input("Depth of tree (levels below root): "))
        branching = int(input("Branching factor: "))
        count = branching ** depth
        while True:
            values = input("Enter " + str(count) + " leaf values separated by spaces: ").split()
            if len(values) == count:
                leaves = [int(v) for v in values]
                break
            print("Please enter exactly", count, "values")

    tree = build_tree(leaves, branching, depth)
    print("\nLeaves (left to right):", leaves)
    print("Root is MAX, levels alternate MAX and MIN\n")

    result = alpha_beta(tree, NEG_INF, POS_INF, True, "N", 0)

    print("\nValue of root (best value for MAX):", result)
    print("Leaves evaluated:", len(visited_leaves), "of", len(leaves))
    print("Leaves pruned:   ", pruned if pruned else "none")


if __name__ == "__main__":
    main()
