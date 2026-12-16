# Forward Chaining in First Order Logic
# Rules:  Premise1 & Premise2 & ... => Conclusion
# Facts:  ground atoms like Owns(Nono, M1)
# Variables lowercase (x, y). Constants and predicates capitalised (West, Missile).


# ---------- Parsing ----------

def parse_atom(s):
    s = s.strip()
    if "(" not in s:
        return (s, ())
    name = s[:s.index("(")].strip()
    inner = s[s.index("(") + 1:s.rindex(")")]
    args = tuple(a.strip() for a in inner.split(",") if a.strip())
    return (name, args)


def parse_rule(s):
    left, right = s.split("=>")
    premises = [parse_atom(p) for p in left.split("&")]
    return premises, parse_atom(right)


def atom_str(a):
    return a[0] + ("(" + ", ".join(a[1]) + ")" if a[1] else "")


def is_variable(t):
    return t[0].islower()


# ---------- Matching ----------

def match(pattern, fact, theta):
    # Unify a pattern (may have variables) with a ground fact
    if pattern[0] != fact[0] or len(pattern[1]) != len(fact[1]):
        return None
    theta = dict(theta)
    for p, f in zip(pattern[1], fact[1]):
        if is_variable(p):
            if p in theta and theta[p] != f:
                return None
            theta[p] = f
        elif p != f:
            return None
    return theta


def all_substitutions(premises, facts, theta):
    # Every θ that makes all premises match facts (backtracking)
    if not premises:
        yield theta
        return
    first, rest = premises[0], premises[1:]
    for fact in facts:
        t = match(first, fact, theta)
        if t is not None:
            yield from all_substitutions(rest, facts, t)


def apply(theta, atom):
    return (atom[0], tuple(theta.get(a, a) for a in atom[1]))


def query_matches(query, facts):
    for f in facts:
        t = match(query, f, {})
        if t is not None:
            return f, t
    return None, None


# ---------- Forward Chaining ----------

def forward_chaining(facts, rules, query):
    facts = list(facts)
    reason = {f: None for f in facts}                       # how each fact was obtained

    found, theta = query_matches(query, facts)              # Step 1
    if found:
        print("Query is already a known fact:", atom_str(found))
        return True

    iteration = 0
    while True:                                             # Step 2
        added = False                                       # 2a
        iteration += 1
        print("Iteration", iteration)
        for i, (premises, conclusion) in enumerate(rules, 1):          # 2b
            for theta in list(all_substitutions(premises, facts, {})):
                q = apply(theta, conclusion)
                if q not in reason:
                    facts.append(q)
                    reason[q] = (i, [apply(theta, p) for p in premises], theta)
                    added = True
                    sub = ", ".join(v + "/" + c for v, c in theta.items())
                    print("   Rule", i, "with {" + sub + "}  gives  " + atom_str(q))
                    found, t = query_matches(query, [q])
                    if found:
                        print("\nQuery proved:", atom_str(q))
                        if t:
                            print("Answer: {" + ", ".join(v + "/" + c for v, c in t.items()) + "}")
                        print("\nProof:")
                        print_proof(q, reason, 1)
                        return True
        if not added:                                       # UNTIL added = false
            print("   No new facts")
            break

    print("\nQuery cannot be proved")                       # Step 3
    return False


def print_proof(fact, reason, depth):
    pad = "   " * depth
    r = reason[fact]
    if r is None:
        print(pad + atom_str(fact), " [given fact]")
        return
    rule_no, premises, _ = r
    print(pad + atom_str(fact), " [Rule " + str(rule_no) + "]")
    for p in premises:
        print_proof(p, reason, depth + 1)


# ---------- Main ----------

def main():
    choice = input("Use default example? (y/n): ").strip().lower()
    if choice == "y":
        print("\nIt is a crime for an American to sell weapons to hostile nations.")
        print("Nono, an enemy of America, has some missiles,")
        print("and all of its missiles were sold to it by Colonel West, who is American.")
        rule_text = [
            "American(x) & Weapon(y) & Sells(x, y, z) & Hostile(z) => Criminal(x)",
            "Missile(x) & Owns(Nono, x) => Sells(West, x, Nono)",
            "Missile(x) => Weapon(x)",
            "Enemy(x, America) => Hostile(x)",
        ]
        fact_text = ["Owns(Nono, M1)", "Missile(M1)", "American(West)", "Enemy(Nono, America)"]
        query_text = "Criminal(West)"
    else:
        print("Variables lowercase (x, y). Constants and predicates capitalised.")
        n = int(input("Number of rules: "))
        rule_text = [input("Rule " + str(i + 1) + ": ") for i in range(n)]
        m = int(input("Number of facts: "))
        fact_text = [input("Fact " + str(i + 1) + ": ") for i in range(m)]
        query_text = input("Query: ")

    try:
        rules = [parse_rule(r) for r in rule_text]
        facts = [parse_atom(f) for f in fact_text]
        query = parse_atom(query_text)
    except (ValueError, IndexError):
        print("Invalid input. Rules need the form  A(x) & B(y) => C(x)")
        return

    print("\nRules:")
    for i, r in enumerate(rule_text, 1):
        print("  ", str(i) + ".", r)
    print("Facts:")
    for f in fact_text:
        print("  ", f)
    print("Query:", query_text, "\n")

    forward_chaining(facts, rules, query)


if __name__ == "__main__":
    main()