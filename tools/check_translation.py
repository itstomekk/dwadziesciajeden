"""Check a translated content file against its Polish source.

    python tools/check_translation.py content/kronika.json content/en/kronika.json

Rules: same keys (plus allowed extras), same list lengths, every non-text field identical,
HTML strings keep the same tag skeleton, and translated text holds no Polish letters
(names of people and places may keep them; those are listed as warnings, not errors).
Exit 0 = structure OK (warnings may remain), 1 = structural errors.
"""
import json
import re
import sys

# fields whose string values are human text and may change
TEXT = {"title", "text", "status", "intro", "name", "label", "alt", "image_alt", "summary", "def", "term", "line",
        "description_pl", "type_label", "html", "excerpt", "concept_html", "more_html", "tagline", "series",
        "tags", "topics", "story", "items_text", "author_note", "note", "name_with"}
EXTRA_OK = {"slug_en", "term_pl"}
PL = re.compile(r"[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")
TAG = re.compile(r"<(/?)([a-zA-Z0-9]+)((?:\s+[^<>]*?)?)\s*(/?)>")
ATTR_TEXT = {"alt", "title", "aria-label", "label"}


def skeleton(h):
    """Tag sequence with attributes, minus attributes that carry text."""
    out = []
    for close, name, attrs, selfc in TAG.findall(h):
        kept = []
        for m in re.finditer(r'([a-zA-Z:-]+)\s*=\s*("[^"]*"|\'[^\']*\')', attrs or ""):
            if m.group(1).lower() not in ATTR_TEXT:
                kept.append(m.group(1).lower() + "=" + m.group(2))
        out.append(("/" if close else "") + name.lower() + (" " + " ".join(sorted(kept)) if kept else ""))
    return out


errors, warns = [], []


def walk(a, b, path, key=None, text=False):
    if isinstance(a, dict):
        if not isinstance(b, dict):
            errors.append(f"{path}: expected object"); return
        extra = set(b) - set(a) - EXTRA_OK
        missing = set(a) - set(b)
        if extra: errors.append(f"{path}: extra keys {sorted(extra)}")
        if missing: errors.append(f"{path}: missing keys {sorted(missing)}")
        for k in a:
            if k in b:
                walk(a[k], b[k], f"{path}.{k}", k, k in TEXT or text)
    elif isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            errors.append(f"{path}: list length {len(a)} -> {len(b) if isinstance(b, list) else type(b).__name__}"); return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", key, text)
    elif isinstance(a, str):
        if not isinstance(b, str):
            errors.append(f"{path}: expected string"); return
        if not text:
            if a != b:
                errors.append(f"{path}: non-text field changed: {a[:60]!r} -> {b[:60]!r}")
            return
        if "<" in a or "<" in b:
            if skeleton(a) != skeleton(b):
                errors.append(f"{path}: HTML skeleton differs")
        for url in re.findall(r'href="([^"]+)"', a):
            if f'href="{url}"' not in b:
                errors.append(f"{path}: link lost {url[:70]}")
        if "{B}" in a and "{B}" not in b:
            errors.append(f"{path}: {{B}} placeholder lost")
        if not b.strip() and a.strip():
            errors.append(f"{path}: empty translation")
        bt = re.sub(r"<[^>]+>", " ", b)
        if PL.search(bt):
            words = sorted(set(w for w in re.findall(r"\w+", bt) if PL.search(w)))
            warns.append(f"{path}: Polish letters in {words[:8]}")
    else:
        if a != b:
            errors.append(f"{path}: value changed {a!r} -> {b!r}")


def main(src, dst):
    a = json.load(open(src, encoding="utf-8"))
    b = json.load(open(dst, encoding="utf-8"))
    walk(a, b, "$")
    for w in warns[:80]:
        print("WARN ", w)
    for e in errors[:80]:
        print("ERROR", e)
    print(f"{len(errors)} errors, {len(warns)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
