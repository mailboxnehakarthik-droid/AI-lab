# Propositional Logic: Entailment using Truth Table Enumeration (TT_Entails)
# Operators:  ~ (not)   & (and)   | (or)   => (implies)   <=> (if and only if)

import itertools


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


# ---------- Logic ----------

def symbols_in(tree):
    if isinstance(tree, str):
        return {tree}
    result = set()
    for part in tree[1:]:
        result |= symbols_in(part)
    return result


def pl_true(tree, model):
    # Is the sentence true in this model?
    if isinstance(tree, str):
        return model[tree]
    op = tree[0]
    if op == "~":
        return not pl_true(tree[1], model)
    a = pl_true(tree[1], model)
    b = pl_true(tree[2], model)
    if op == "&":
        return a and b
    if op == "|":
        return a or b
    if op == "=>":
        return (not a) or b
    if op == "<=>":
        return a == b


def kb_true(kb, model):
    # KB is true only if every sentence in it is true
    return all(pl_true(s, model) for s in kb)


def tt_entails(kb, query):
    symbols = set()                                   # Step 1
    for s in kb:
        symbols |= symbols_in(s)
    symbols |= symbols_in(query)
    return check_all(kb, query, sorted(symbols), {})  # Step 2


def check_all(kb, query, symbols, model):
    if not symbols:                                   # Step 1
        if kb_true(kb, model):
            return pl_true(query, model)
        return True
    p, rest = symbols[0], symbols[1:]                 # Step 2
    return (check_all(kb, query, rest, {**model, p: True}) and     # Step 3
            check_all(kb, query, rest, {**model, p: False}))


# ---------- Truth table display ----------

def print_truth_table(kb_text, kb, query_text, query):
    symbols = set()
    for s in kb:
        symbols |= symbols_in(s)
    symbols = sorted(symbols | symbols_in(query))

    headers = symbols + ["KB", query_text]
    widths = [max(len(h), 5) for h in headers]
    line = " | ".join(h.center(w) for h, w in zip(headers, widths))
    print(line)
    print("-" * len(line))

    for values in itertools.product([True, False], repeat=len(symbols)):
        model = dict(zip(symbols, values))
        kb_val = kb_true(kb, model)
        q_val = pl_true(query, model)
        row = [str(v) for v in values] + [str(kb_val), str(q_val)]
        text = " | ".join(r.center(w) for r, w in zip(row, widths))
        if kb_val:
            text += "   <- KB true"
        print(text)
    print()


def main():
    print("Operators: ~ not, & and, | or, => implies, <=> iff")
    choice = input("Use default example? (y/n): ").strip().lower()

    if choice == "y":
        kb_text = ["A | C", "B | ~C"]
        query_text = "A | B"
    else:
        n = int(input("Number of sentences in KB: "))
        kb_text = [input("Sentence " + str(i + 1) + ": ") for i in range(n)]
        query_text = input("Query: ")

    try:
        kb = [parse(s) for s in kb_text]
        query = parse(query_text)
    except ValueError as e:
        print("Invalid sentence:", e)
        return

    print("\nKnowledge Base:")
    for s in kb_text:
        print("  ", s)
    print("Query:", query_text)
    print()

    print_truth_table(kb_text, kb, query_text, query)

    if tt_entails(kb, query):
        print("KB entails the query (KB |= " + query_text + ")")
    else:
        print("KB does NOT entail the query")


if __name__ == "__main__":
    main()