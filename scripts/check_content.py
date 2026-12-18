"""Validate content/ YAML: every file parses, ids are unique and well formed,
required fields exist, and mastery references resolve. Stopgap until the Rust
content loader (spec 01) does this at startup."""
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent / "content"
ID_RE = re.compile(r"^[a-z][a-z_]*(\.[a-z0-9_]+)+$")
REQUIRED = ("id", "name", "source", "text_tr")

errors = []
ids = {}
entries = []

for path in sorted(ROOT.rglob("*.yaml")):
    rel = path.relative_to(ROOT)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        errors.append(f"{rel}: does not parse: {e}")
        continue
    if rel.parts[0] == "tables" and isinstance(data, dict):
        continue  # tables are keyed maps, not entry lists
    if not isinstance(data, list):
        errors.append(f"{rel}: expected a list of entries")
        continue
    for i, entry in enumerate(data):
        where = f"{rel}[{i}]"
        if not isinstance(entry, dict):
            errors.append(f"{where}: entry is not a mapping")
            continue
        for field in REQUIRED:
            if not entry.get(field):
                errors.append(f"{where}: missing '{field}'")
        eid = entry.get("id")
        if eid is None:
            continue  # already reported as missing
        if not isinstance(eid, str) or not ID_RE.match(eid):
            errors.append(f"{where}: bad id {eid!r}")
            continue
        if eid in ids:
            errors.append(f"{where}: duplicate id '{eid}' (also in {ids[eid]})")
        ids[eid] = where
        entries.append((where, entry))

REF_RE = re.compile(
    r"^(class|subclass|feature|feat|skill|mastery|weapon|armor|condition|action|spell|spell_list|species|background)\.[a-z0-9_.]+$"
)


def walk(value, where, own_id):
    """Every string that looks like a content id must exist."""
    if isinstance(value, dict):
        for v in value.values():
            walk(v, where, own_id)
    elif isinstance(value, list):
        for v in value:
            walk(v, where, own_id)
    elif isinstance(value, str) and value != own_id and REF_RE.match(value) and value not in ids:
        errors.append(f"{where}: unknown reference '{value}'")


for where, entry in entries:
    walk(entry, where, entry.get("id"))

# Class and subclass level tables: every listed feature exists, with a matching level.
by_id = {e["id"]: e for _, e in entries}
for where, entry in entries:
    for lvl, row in (entry.get("levels") or {}).items():
        for fid in (row or {}).get("features", []):
            feat = by_id.get(fid)
            if feat is None:
                errors.append(f"{where}: level {lvl} lists unknown feature '{fid}'")
            elif feat.get("level") != lvl:
                errors.append(f"{where}: '{fid}' is listed at level {lvl} but says level {feat.get('level')}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"content OK: {len(ids)} entries")
