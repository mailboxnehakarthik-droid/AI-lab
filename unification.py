# Unification Algorithm in First Order Logic
# Convention: variables start with a lowercase letter (x, y, z)
#             constants, functions and predicates start with a capital (John, Mother, Knows)

FAILURE = None


# ---------- Parser: "Knows(John, Mother(x))" -> ("Knows", ["John", ("Mother", ["x"])]) ----------

def parse(s):
    s = s.replace(" ", "")
    term, pos = parse_term(s, 0)
    if pos != len(s):
        raise ValueError("Unexpected text: " + s[pos:])
    return term


def parse_term(s, pos):
    start = pos
    while pos < len(s) and (s[pos].isalnum() or s[pos] == "_"):
        pos += 1
    name = s[start:pos]
    if not name:
        raise ValueError("Expected a name at position " + str(start))
    if pos < len(s) and s[pos] == "(":
        pos += 1
        args = []
        while True:
            arg, pos = parse_term(s, pos)
            args.append(arg)
            if pos < len(s) and s[pos] == ",":
                pos += 1
            elif pos < len(s) and s[pos] == ")":
                pos += 1
                break
            else:
                raise ValueError("Missing , or )")
        return (name, args), pos
    return name, pos


def is_variable(t):
    return isinstance(t, str) and t[0].islower()


def is_compound(t):
    return isinstance(t, tuple)


def to_string(t):
    if is_compound(t):
        return t[0] + "(" + ", ".join(to_string(a) for a in t[1]) + ")"
    return t


# ---------- Unification ----------

def unify(x, y, theta):
    if theta is FAILURE:
        return FAILURE
    if x == y:                                            # Step 1
        return theta
    if is_variable(x):                                    # Step 2
        return unify_var(x, y, theta)
    if is_variable(y):                                    # Step 3
        return unify_var(y, x, theta)
    if is_compound(x) and is_compound(y):                 # Step 4
        if x[0] != y[0] or len(x[1]) != len(y[1]):
            print("   Mismatch:", to_string(x), "and", to_string(y), "(different predicate or argument count)")
            return FAILURE
        for xi, yi in zip(x[1], y[1]):
            theta = unify(xi, yi, theta)
            if theta is FAILURE:
                return FAILURE
        return theta
    print("   Mismatch:", to_string(x), "and", to_string(y), "(different constants)")
    return FAILURE                                        # Step 5


def unify_var(v, t, theta):
    if v in theta:                                        # Step 1
        return unify(theta[v], t, theta)
    if is_variable(t) and t in theta:
        return unify(v, theta[t], theta)
    if occurs(v, t, theta):                               # Step 2: occurs check
        print("   Occurs check failed:", v, "appears inside", to_string(t))
        return FAILURE
    new_theta = dict(theta)                               # Step 3
    new_theta[v] = t
    print("   Add", v, "/", to_string(t))
    return new_theta


def occurs(v, t, theta):
    if v == t:
        return True
    if is_variable(t) and t in theta:
        return occurs(v, theta[t], theta)
    if is_compound(t):
        return any(occurs(v, a, theta) for a in t[1])
    return False


# ---------- Display helpers ----------

def substitute(t, theta):
    # Apply theta fully, following chains like x -> y -> John
    if is_variable(t) and t in theta:
        return substitute(theta[t], theta)
    if is_compound(t):
        return (t[0], [substitute(a, theta) for a in t[1]])
    return t


def run(e1_text, e2_text):
    print("\nUnify:", e1_text, " with ", e2_text)
    try:
        e1, e2 = parse(e1_text), parse(e2_text)
    except ValueError as err:
        print("   Invalid expression:", err)
        return

    theta = unify(e1, e2, {})

    if theta is FAILURE:
        print("Result: FAILURE, the expressions cannot be unified")
        return

    final = {v: substitute(v, theta) for v in theta}
    if final:
        print("Result: θ = {" + ", ".join(v + "/" + to_string(t) for v, t in final.items()) + "}")
    else:
        print("Result: θ = {}  (already identical)")
    print("Unified expression:", to_string(substitute(e1, theta)))


def main():
    choice = input("Run default examples? (y/n): ").strip().lower()
    if choice == "y":
        examples = [
            ("Knows(John, x)", "Knows(John, Jane)"),
            ("Knows(John, x)", "Knows(y, Bill)"),
            ("Knows(John, x)", "Knows(y, Mother(y))"),
            ("Knows(John, x)", "Knows(x, Elizabeth)"),
            ("P(x, F(y))", "P(A, F(B))"),
            ("P(x)", "P(F(x))"),
        ]
        for a, b in examples:
            run(a, b)
    else:
        print("Variables lowercase (x, y). Constants and predicates capitalised (John, Knows).")
        a = input("First expression: ")
        b = input("Second expression: ")
        run(a, b)


if __name__ == "__main__":
    main()