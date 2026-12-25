"""Read-only DXF checks."""
import argparse
from collections import Counter, defaultdict
import sys
import ezdxf
from ezdxf.entities import DXFGraphic
from ezdxf.enums import InsertUnits
from ezdxf.lldxf.tagwriter import TagCollector

SUPPORTED = {"LINE", "CIRCLE", "ARC", "POINT", "LWPOLYLINE", "ELLIPSE",
             "SPLINE", "SOLID", "TRACE", "3DFACE", "TEXT", "MTEXT"}

def analyze(doc):
    entities = list(doc.modelspace())
    counts = Counter(e.dxftype() for e in entities)
    used = {e.dxf.get("layer", "0").casefold() for e in doc.entitydb.values()
            if isinstance(e, DXFGraphic) and e.is_alive}
    unused = sorted(layer.dxf.name for layer in doc.layers
                    if layer.dxf.name.casefold() not in used)
    groups = defaultdict(list)
    skipped = Counter()
    for entity in entities:
        if entity.dxftype() not in SUPPORTED:
            skipped[entity.dxftype()] += 1
            continue
        tags = TagCollector.dxftags(entity, dxfversion=doc.dxfversion)
        key = tuple((tag.code, repr(tag.value)) for tag in tags
                    if tag.code not in (5, 330))
        groups[key].append(entity.dxf.handle)
    duplicates = [handles for handles in groups.values() if len(handles) > 1]
    code = doc.header.get("$INSUNITS", 0)
    try:
        units = InsertUnits(code).name
    except ValueError:
        units = f"Unknown ({code})"
    return units, counts, unused, duplicates, skipped

def main():
    parser = argparse.ArgumentParser(description="Check a DXF drawing without modifying it.")
    parser.add_argument("file", help="DXF file to inspect")
    args = parser.parse_args()
    try:
        doc = ezdxf.readfile(args.file)
        units, counts, unused, duplicates, skipped = analyze(doc)
    except (OSError, ezdxf.DXFError) as exc:
        print(f"Cannot read DXF: {exc}", file=sys.stderr)
        return 1
    print(f"DXF version: {doc.dxfversion}")
    print(f"Drawing units: {units}")
    print(f"Modelspace entities: {sum(counts.values())}")
    for kind, count in sorted(counts.items()):
        print(f"  {kind}: {count}")
    print("Unused layers: " + (", ".join(unused) if unused else "none"))
    print(f"Exact duplicate groups: {len(duplicates)}")
    for handles in duplicates:
        print("  Handles: " + ", ".join(handles))
    if skipped:
        print("Not checked for duplicates: " + ", ".join(
            f"{kind} ({count})" for kind, count in sorted(skipped.items())))
    return 0

if __name__ == "__main__":
    sys.exit(main())
