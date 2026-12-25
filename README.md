# DXF QuickCheck

A small, read-only command-line check for DXF drawings, built with Python and ezdxf.

## Install and run

Requires Python 3.10 or newer and pip. Download or clone this repository, open a terminal in its folder, then run:

`python -m pip install -r requirements.txt`  
`python dxf_quickcheck.py path/to/drawing.dxf`

Use quotes around paths with spaces. The tool reports DXF version, header units, modelspace entity counts, potentially unused layers, and groups of exact duplicates by handle. It does not modify the file.

## Scope and limits

- Units are the $INSUNITS header value; an incorrect or unitless header does not establish real-world scale.
- Duplicate checks compare serialized data, ignoring handle and owner. They are exact, not tolerance-based; reversed lines or differing properties may not match.
- Duplicate checks cover modelspace LINE, CIRCLE, ARC, POINT, LWPOLYLINE, ELLIPSE, SPLINE, SOLID, TRACE, 3DFACE, TEXT and MTEXT. Other types are reported as skipped. Paper space and block contents are not checked.
- Layers used by graphic entities, including blocks and layouts, are considered used. Other references may exist; review in CAD before removing anything.

## Tests and maintenance

Run `python -m unittest -v` to test with temporary synthetic drawings.

Report reproducible issues with a minimal, non-sensitive DXF and expected results. Before changes or releases, run tests, review dependency compatibility, and document behavior changes.

## License

MIT; see LICENSE.

