GENERIC = frozenset(
    "where while after allow system master output instead public simple default return check model error message "
    "point manager import export function process result value values number list type data user users name names "
    "time order group join using other same first second their there which would could should about between within "
    "without".split())


def specific(t: str) -> bool:
    parts = t.split("_")
    return (all(w.isascii() and w.isalpha() and w.islower() and len(w) >= 3 for w in parts) and len(t) >= 5
            and not all(w in GENERIC for w in parts))
