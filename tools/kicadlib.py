"""Minimaler S-Expression-Parser und Symbol-Zugriff auf die KiCad-Bibliotheken."""
import re, os, copy

# KiCad-Symbolbibliotheken: Umgebungsvariable KICAD10_SYMBOL_DIR (setzt KiCad selbst) oder Standardpfad unter Windows.
KICAD = r"C:\Program Files\KiCad\10.0\share\kicad"
SYMDIR = os.environ.get("KICAD10_SYMBOL_DIR") or os.path.join(KICAD, "symbols")


class Str(str):
    """Gequoteter String (bleibt beim Schreiben gequotet)."""


_tok = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse(text):
    stack, cur = [], []
    for m in _tok.finditer(text):
        t = m.group(0)
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif t[0] == '"':
            cur.append(Str(t[1:-1].replace('\\"', '"').replace("\\\\", "\\")))
        else:
            cur.append(t)
    return cur


def dump(node, ind=0):
    if isinstance(node, Str):
        return '"' + node.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(node, str):
        return node
    pad = "\t" * ind
    if all(not isinstance(x, list) for x in node):
        return "(" + " ".join(dump(x) for x in node) + ")"
    head = []
    i = 0
    while i < len(node) and not isinstance(node[i], list):
        head.append(dump(node[i]))
        i += 1
    out = "(" + " ".join(head)
    for ch in node[i:]:
        if isinstance(ch, list):
            out += "\n" + pad + "\t" + dump(ch, ind + 1)
        else:
            out += " " + dump(ch)
    return out + "\n" + pad + ")"


_cache = {}


def _lib(lib):
    if lib not in _cache:
        with open(os.path.join(SYMDIR, lib + ".kicad_sym"), encoding="utf-8") as f:
            tree = parse(f.read())[0]
        _cache[lib] = {n[1]: n for n in tree if isinstance(n, list) and n and n[0] == "symbol"}
    return _cache[lib]


def get_symbol(lib, name):
    """Liefert Symbol-Knoten; 'extends' wird aufgelöst. Name im Ergebnis: 'lib:name'."""
    sym = _lib(lib)[name]
    ext = [c for c in sym if isinstance(c, list) and c and c[0] == "extends"]
    if ext:
        parent = copy.deepcopy(get_symbol(lib, ext[0][1])) if False else copy.deepcopy(_lib(lib)[ext[0][1]])
        pname = ext[0][1]
        # Eigenschaften des Kindes überschreiben die des Elternteils
        child_props = [c for c in sym if isinstance(c, list) and c[0] == "property"]
        cnames = {c[1] for c in child_props}
        newnode = [parent[0], Str(name)]
        newnode += child_props
        for c in parent[2:]:
            if isinstance(c, list) and c[0] == "property":
                if c[1] not in cnames:
                    newnode.append(c)
            else:
                if isinstance(c, list) and c[0] == "symbol":
                    c[1] = Str(c[1].replace(pname, name, 1))
                newnode.append(c)
        sym = newnode
    out = copy.deepcopy(sym)
    out[1] = Str(f"{lib}:{name}")
    return out, name


def pins(sym, name, unit):
    """Pins (number, name, type, x, y, angle) für eine Unit (Stil 1/0)."""
    res = []
    for c in sym:
        if isinstance(c, list) and c[0] == "symbol":
            m = re.match(r".*_(\d+)_(\d+)$", c[1])
            u, s = int(m.group(1)), int(m.group(2))
            if u in (0, unit) and s in (0, 1):
                for p in c:
                    if isinstance(p, list) and p[0] == "pin":
                        at = [x for x in p if isinstance(x, list) and x[0] == "at"][0]
                        nm = [x for x in p if isinstance(x, list) and x[0] == "name"][0][1]
                        nr = [x for x in p if isinstance(x, list) and x[0] == "number"][0][1]
                        res.append((str(nr), str(nm), p[1], float(at[1]), float(at[2]), int(float(at[3]))))
    return res


def unit_count(sym):
    n = 1
    for c in sym:
        if isinstance(c, list) and c[0] == "symbol":
            m = re.match(r".*_(\d+)_(\d+)$", c[1])
            n = max(n, int(m.group(1)))
    return n


if __name__ == "__main__":
    import sys
    for arg in sys.argv[1:]:
        lib, name = arg.split(":")
        sym, bare = get_symbol(lib, name)
        print("==", arg, "units:", unit_count(sym))
        for u in range(1, unit_count(sym) + 1):
            for p in pins(sym, bare, u):
                print("  u%d" % u, p)
