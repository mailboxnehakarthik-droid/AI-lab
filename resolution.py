# Propositional Logic: Knowledge Base and Proof by Resolution
# Operators:  ~ (not)   & (and)   | (or)   => (implies)   <=> (if and only if)

from itertools import combinations


# ---------- Parser: turns a sentence string into a tree ----------

def tokenize(s):
    tokens = []
    i = 0
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
        elif s.startswith("<=>", i):
            tokens.append("<=>")
            i += 3
        elif s.startswith("=>", i):
            tokens.append("=>")
            i += 2
        elif ch in "~&|()":
            tokens.append(ch)
            i += 1
        elif ch.isalnum():
            j = i
            while j < len(s) and s[j].isalnum():
                j += 1
            tokens.append(s[i:j])
            i = j
        else:
            raise ValueError("Unknown character: " + ch)
    return tokens


class Parser:
    # Precedence (lowest to highest): <=>, =>, |, &, ~
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self):
        tok = self.peek()
        self.pos += 1
        return tok

    def parse(self):
        tree = self.iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return tree

    def iff(self):
        left = self.implies()
        while self.peek() == "<=>":
            self.take()
            left = ("<=>", left, self.implies())
        return left

    def implies(self):
        left = self.or_()
        if self.peek() == "=>":
            self.take()
            return ("=>", left, self.implies())
        return left

    def or_(self):
        left = self.and_()
        while self.peek() == "|":
            self.take()
            left = ("|", left, self.and_())
        return left

    def and_(self):
        left = self.not_()
        while self.peek() == "&":
            self.take()
            left = ("&", left, self.not_())
        return left

    def not_(self):
        if self.peek() == "~":
            self.take()
            return ("~", self.not_())
        return self.atom()

    def atom(self):
        tok = self.take()
        if tok == "(":
            tree = self.iff()
            if self.take() != ")":
                raise ValueError("Missing )")
            return tree
        if tok is None or not tok.isalnum():
            raise ValueError("Expected a symbol")
        return tok


def parse(sentence):
    return Parser(tokenize(sentence)).parse()


# ---------- Step 1: Convert to CNF ----------

def eliminate_implications(t):
    # A <=> B  becomes  (~A | B) & (~B | A)
    # A => B   becomes  ~A | B
    if isinstance(t, str):
        return t
    if t[0] == "~":
        return ("~", eliminate_implications(t[1]))
    a = eliminate_implications(t[1])
    b = eliminate_implications(t[2])
    if t[0] == "=>":
        return ("|", ("~", a), b)
    if t[0] == "<=>":
        return ("&", ("|", ("~", a), b), ("|", ("~", b), a))
    return (t[0], a, b)


def move_not_inwards(t):
    # De Morgan's laws and double negation
    if isinstance(t, str):
        return t
    if t[0] == "~":
        x = t[1]
        if isinstance(x, str):
            return t
        if x[0] == "~":
            return move_not_inwards(x[1])
        if x[0] == "&":
            return ("|", move_not_inwards(("~", x[1])), move_not_inwards(("~", x[2])))
        if x[0] == "|":
            return ("&", move_not_inwards(("~", x[1])), move_not_inwards(("~", x[2])))
    return (t[0], move_not_inwards(t[1]), move_not_inwards(t[2]))


def to_clauses(t):
    # Distribute | over & and return a list of clauses (each a frozenset of literals)
    if isinstance(t, str):
        return [frozenset([t])]
    if t[0] == "~":
        return [frozenset(["~" + t[1]])]
    if t[0] == "&":
        return to_clauses(t[1]) + to_clauses(t[2])
    if t[0] == "|":
        return [a | b for a in to_clauses(t[1]) for b in to_clauses(t[2])]


def is_tautology(clause):
    # A clause containing both P and ~P is always true, so it is useless
    return any(("~" + lit) in clause for lit in clause if not lit.startswith("~"))


def cnf_clauses(sentence_tree):
    tree = move_not_inwards(eliminate_implications(sentence_tree))
    return [c for c in to_clauses(tree) if not is_tautology(c)]


# ---------- Step 3: Resolution ----------

def negate(lit):
    return lit[1:] if lit.startswith("~") else "~" + lit


def resolve(ci, cj):
    # Resolve on ONE complementary pair at a time
    resolvents = []
    for lit in ci:
        if negate(lit) in cj:
            r = (ci - {lit}) | (cj - {negate(lit)})
            if not is_tautology(r):
                resolvents.append(frozenset(r))
    return resolvents


def show(clause):
    if not clause:
        return "{}  (empty clause)"
    return " | ".join(sorted(clause, key=lambda x: x.lstrip("~")))


def resolution(kb_clauses, query_tree):
    negated_query = cnf_clauses(("~", query_tree))        # Step 2
    clauses = set(kb_clauses) | set(negated_query)
    parents = {c: None for c in clauses}                  # how each clause was made
    origin = {c: "KB" for c in kb_clauses}
    for c in negated_query:
        origin[c] = "Negated query"

    print("Clauses used (KB plus negated query):")
    for c in sorted(clauses, key=lambda c: (origin[c] != "KB", len(c), show(c))):
        print("  ", show(c).ljust(22), "[" + origin[c] + "]")
    print()

    while True:                                           # Step 3
        new = set()                                       # 3a
        for ci, cj in combinations(sorted(clauses, key=lambda c: (len(c), show(c))), 2):     # 3b
            for r in resolve(ci, cj):
                if r not in parents:
                    parents[r] = (ci, cj)
                if not r:
                    print("Empty clause derived. Query proved!\n")
                    print_proof(r, parents)
                    return True
                new.add(r)
        if new <= clauses:                                # 3c
            print("No new clauses can be made. Cannot prove the query.")
            return False
        clauses |= new                                    # 3d


def print_proof(empty, parents):
    # Walk back from the empty clause and print each resolution step
    steps = []
    seen = set()

    def visit(c):
        if c in seen or parents[c] is None:
            return
        seen.add(c)
        a, b = parents[c]
        visit(a)
        visit(b)
        steps.append((a, b, c))

    visit(empty)
    print("Proof:")
    for i, (a, b, c) in enumerate(steps, 1):
        print("  Step", i, ":", "(" + show(a) + ")", "and", "(" + show(b) + ")")
        print("           gives", show(c))


def main():
    print("Operators: ~ not, & and, | or, => implies, <=> iff")
    choice = input("Use default example? (y/n): ").strip().lower()

    if choice == "y":
        # If it rains and I have no umbrella, I get wet.
        # If it is cloudy, it rains.
        # It is cloudy. I have no umbrella.
        kb_text = ["(Rain & ~Umbrella) => Wet",
                   "Cloudy => Rain",
                   "Cloudy",
                   "~Umbrella"]
        query_text = "Wet"
    else:
        n = int(input("Number of sentences in KB: "))
        kb_text = [input("Sentence " + str(i + 1) + ": ") for i in range(n)]
        query_text = input("Query to prove: ")

    try:
        kb_trees = [parse(s) for s in kb_text]
        query_tree = parse(query_text)
    except ValueError as e:
        print("Invalid sentence:", e)
        return

    print("\nKnowledge Base:")
    for s in kb_text:
        print("  ", s)
    print("Query:", query_text)

    print("\nStep 1: Convert KB to CNF")
    kb_clauses = []
    for text, tree in zip(kb_text, kb_trees):
        cs = cnf_clauses(tree)
        print("  ", text.ljust(28), "->", ",  ".join(show(c) for c in cs))
        kb_clauses.extend(cs)
    print()

    resolution(kb_clauses, query_tree)


if __name__ == "__main__":
    main()