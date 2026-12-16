# Convert a First Order Logic sentence to CNF (Conjunctive Normal Form)
# Input syntax:
#   ~ not   & and   | or   => implies   <=> iff
#   forall x (...)   exists y (...)
#   Variables lowercase (x, y). Constants, functions, predicates capitalised (John, Mother, Loves).

import itertools

# ---------- Parser ----------
# Formula trees:
#   ("pred", name, args)  ("not", A)  ("and", A, B)  ("or", A, B)
#   ("imp", A, B)  ("iff", A, B)  ("forall", v, A)  ("exists", v, A)
# Terms: "x" (variable), "John" (constant), ("fn", name, args)


def tokenize(s):
    tokens, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
        elif s.startswith("<=>", i):
            tokens.append("<=>"); i += 3
        elif s.startswith("=>", i):
            tokens.append("=>"); i += 2
        elif ch in "~&|(),":
            tokens.append(ch); i += 1
        elif ch.isalnum() or ch == "_":
            j = i
            while j < len(s) and (s[j].isalnum() or s[j] == "_"):
                j += 1
            tokens.append(s[i:j]); i = j
        else:
            raise ValueError("Unknown character: " + ch)
    return tokens


class Parser:
    def __init__(self, tokens):
        self.t, self.p = tokens, 0

    def peek(self):
        return self.t[self.p] if self.p < len(self.t) else None

    def take(self, expected=None):
        tok = self.peek()
        if expected and tok != expected:
            raise ValueError("Expected " + expected + " but found " + str(tok))
        self.p += 1
        return tok

    def parse(self):
        f = self.iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return f

    def iff(self):
        left = self.imp()
        while self.peek() == "<=>":
            self.take()
            left = ("iff", left, self.imp())
        return left

    def imp(self):
        left = self.or_()
        if self.peek() == "=>":
            self.take()
            return ("imp", left, self.imp())
        return left

    def or_(self):
        left = self.and_()
        while self.peek() == "|":
            self.take()
            left = ("or", left, self.and_())
        return left

    def and_(self):
        left = self.unary()
        while self.peek() == "&":
            self.take()
            left = ("and", left, self.unary())
        return left

    def unary(self):
        tok = self.peek()
        if tok == "~":
            self.take()
            return ("not", self.unary())
        if tok in ("forall", "exists"):
            self.take()
            var = self.take()
            if not var or not var[0].islower():
                raise ValueError("Quantifier needs a lowercase variable")
            return (tok, var, self.unary())
        if tok == "(":
            self.take()
            f = self.iff()
            self.take(")")
            return f
        return self.predicate()

    def predicate(self):
        name = self.take()
        if not name or not name[0].isupper():
            raise ValueError("Predicate must start with a capital: " + str(name))
        args = []
        if self.peek() == "(":
            args = self.arguments()
        return ("pred", name, args)

    def arguments(self):
        self.take("(")
        args = [self.term()]
        while self.peek() == ",":
            self.take()
            args.append(self.term())
        self.take(")")
        return args

    def term(self):
        name = self.take()
        if name is None or not (name[0].isalnum()):
            raise ValueError("Expected a term")
        if self.peek() == "(":
            return ("fn", name, self.arguments())
        return name


def parse(s):
    return Parser(tokenize(s)).parse()


# ---------- Printing ----------

def term_str(t):
    if isinstance(t, tuple):
        return t[1] + "(" + ", ".join(term_str(a) for a in t[2]) + ")"
    return t


def show(f):
    op = f[0]
    if op == "pred":
        return f[1] + ("(" + ", ".join(term_str(a) for a in f[2]) + ")" if f[2] else "")
    if op == "not":
        return "¬" + show(f[1])
    if op in ("forall", "exists"):
        q = "∀" if op == "forall" else "∃"
        return q + f[1] + " " + show(f[2])
    sym = {"and": " ∧ ", "or": " ∨ ", "imp": " ⇒ ", "iff": " ⇔ "}[op]
    return "[" + show(f[1]) + sym + show(f[2]) + "]"


# ---------- Step 1: Eliminate ⇔ ----------

def eliminate_iff(f):
    op = f[0]
    if op == "pred":
        return f
    if op == "not":
        return ("not", eliminate_iff(f[1]))
    if op in ("forall", "exists"):
        return (op, f[1], eliminate_iff(f[2]))
    a, b = eliminate_iff(f[1]), eliminate_iff(f[2])
    if op == "iff":
        return ("and", ("imp", a, b), ("imp", b, a))
    return (op, a, b)


# ---------- Step 2: Eliminate ⇒ ----------

def eliminate_imp(f):
    op = f[0]
    if op == "pred":
        return f
    if op == "not":
        return ("not", eliminate_imp(f[1]))
    if op in ("forall", "exists"):
        return (op, f[1], eliminate_imp(f[2]))
    a, b = eliminate_imp(f[1]), eliminate_imp(f[2])
    if op == "imp":
        return ("or", ("not", a), b)
    return (op, a, b)


# ---------- Step 3: Move ¬ inwards ----------

def move_not_inwards(f):
    op = f[0]
    if op == "pred":
        return f
    if op in ("forall", "exists"):
        return (op, f[1], move_not_inwards(f[2]))
    if op in ("and", "or"):
        return (op, move_not_inwards(f[1]), move_not_inwards(f[2]))
    # op == "not"
    g = f[1]
    if g[0] == "pred":
        return f
    if g[0] == "not":                                         # ¬¬A → A
        return move_not_inwards(g[1])
    if g[0] == "and":                                         # ¬(A ∧ B) → ¬A ∨ ¬B
        return ("or", move_not_inwards(("not", g[1])), move_not_inwards(("not", g[2])))
    if g[0] == "or":                                          # ¬(A ∨ B) → ¬A ∧ ¬B
        return ("and", move_not_inwards(("not", g[1])), move_not_inwards(("not", g[2])))
    if g[0] == "forall":                                      # ¬∀x P → ∃x ¬P
        return ("exists", g[1], move_not_inwards(("not", g[2])))
    if g[0] == "exists":                                      # ¬∃x P → ∀x ¬P
        return ("forall", g[1], move_not_inwards(("not", g[2])))


# ---------- Step 4: Standardize variables ----------

def rename_term(t, env):
    if isinstance(t, tuple):
        return ("fn", t[1], [rename_term(a, env) for a in t[2]])
    return env.get(t, t)


def standardize(f, env=None, used=None):
    if env is None:
        env, used = {}, set()
    op = f[0]
    if op == "pred":
        return ("pred", f[1], [rename_term(a, env) for a in f[2]])
    if op == "not":
        return ("not", standardize(f[1], env, used))
    if op in ("forall", "exists"):
        v = f[1]
        new_v = v
        n = 1
        while new_v in used:
            new_v = v + str(n)
            n += 1
        used.add(new_v)
        return (op, new_v, standardize(f[2], {**env, v: new_v}, used))
    return (op, standardize(f[1], env, used), standardize(f[2], env, used))


# ---------- Step 5: Skolemize ----------

def collect_names(f, names):
    # Collect every constant, function and predicate name so Skolem names never clash
    def term_names(t):
        if isinstance(t, tuple):
            names.add(t[1])
            for a in t[2]:
                term_names(a)
        elif not t[0].islower():
            names.add(t)
    op = f[0]
    if op == "pred":
        names.add(f[1])
        for a in f[2]:
            term_names(a)
    elif op == "not":
        collect_names(f[1], names)
    elif op in ("forall", "exists"):
        collect_names(f[2], names)
    else:
        collect_names(f[1], names)
        collect_names(f[2], names)


class SkolemNames:
    def __init__(self, taken):
        self.taken = taken
        self.functions = iter("FGHKLMNPQRSTUVW")
        self.constants = ("C" + str(i) for i in itertools.count(1))

    def function(self):
        for name in self.functions:
            if name not in self.taken:
                self.taken.add(name)
                return name
        raise ValueError("Ran out of Skolem function names")

    def constant(self):
        for name in self.constants:
            if name not in self.taken:
                self.taken.add(name)
                return name


def skolemize(f, universals, env, names):
    op = f[0]
    if op == "pred":
        return ("pred", f[1], [substitute_term(a, env) for a in f[2]])
    if op == "not":
        return ("not", skolemize(f[1], universals, env, names))
    if op == "forall":
        return ("forall", f[1], skolemize(f[2], universals + [f[1]], env, names))
    if op == "exists":
        if universals:
            sk = ("fn", names.function(), list(universals))   # Skolem function of the ∀ variables
        else:
            sk = names.constant()                             # Skolem constant
        print("     ", "∃" + f[1], "replaced by", term_str(sk))
        return skolemize(f[2], universals, {**env, f[1]: sk}, names)
    return (op, skolemize(f[1], universals, env, names), skolemize(f[2], universals, env, names))


def substitute_term(t, env):
    if isinstance(t, tuple):
        return ("fn", t[1], [substitute_term(a, env) for a in t[2]])
    return env.get(t, t)


# ---------- Step 6: Drop ∀ ----------

def drop_forall(f):
    op = f[0]
    if op == "pred":
        return f
    if op == "not":
        return ("not", drop_forall(f[1]))
    if op == "forall":
        return drop_forall(f[2])
    return (op, drop_forall(f[1]), drop_forall(f[2]))


# ---------- Step 7: Distribute ∨ over ∧ ----------

def to_clauses(f):
    # Returns a list of clauses; each clause is a list of literals
    op = f[0]
    if op in ("pred", "not"):
        return [[f]]
    if op == "and":
        return to_clauses(f[1]) + to_clauses(f[2])
    if op == "or":
        return [a + b for a in to_clauses(f[1]) for b in to_clauses(f[2])]


def clause_str(c):
    seen = []
    for lit in c:
        s = show(lit)
        if s not in seen:
            seen.append(s)
    return " ∨ ".join(seen)


# ---------- Main conversion ----------

def to_cnf(f):
    print("Input:         ", show(f))

    f = eliminate_iff(f)
    print("Step 1 (⇔):    ", show(f))

    f = eliminate_imp(f)
    print("Step 2 (⇒):    ", show(f))

    f = move_not_inwards(f)
    print("Step 3 (¬):    ", show(f))

    f = standardize(f)
    print("Step 4 (vars): ", show(f))

    print("Step 5 (Skolemize):")
    names = set()
    collect_names(f, names)
    f = skolemize(f, [], {}, SkolemNames(names))
    print("               ", show(f))

    f = drop_forall(f)
    print("Step 6 (∀):    ", show(f))

    clauses = to_clauses(f)
    print("Step 7 (∨ over ∧):", " ∧ ".join("[" + clause_str(c) + "]" for c in clauses))

    print("\nStep 8: Set of clauses")
    for i, c in enumerate(clauses, 1):
        print("   ", str(i) + ".", clause_str(c))
    return clauses


def main():
    print("Syntax: ~ not, & and, | or, => implies, <=> iff, forall x (...), exists y (...)")
    choice = input("Use default example? (y/n): ").strip().lower()
    if choice == "y":
        # Everyone who loves all animals is loved by someone
        sentence = "forall x ((forall y (Animal(y) => Loves(x, y))) => (exists y (Loves(y, x))))"
        print("\nEnglish: Everyone who loves all animals is loved by someone")
    else:
        sentence = input("Enter sentence: ")

    try:
        f = parse(sentence)
    except ValueError as e:
        print("Invalid sentence:", e)
        return
    print()
    to_cnf(f)


if __name__ == "__main__":
    main()