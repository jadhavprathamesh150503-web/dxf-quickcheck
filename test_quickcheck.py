import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
import ezdxf
from dxf_quickcheck import analyze

SCRIPT = Path(__file__).with_name("dxf_quickcheck.py")

class QuickCheckTests(unittest.TestCase):
    def test_synthetic_file(self):
        doc = ezdxf.new("R2010")
        doc.header["$INSUNITS"] = 4
        for name in ("WALLS", "EMPTY", "BLOCK_ONLY"):
            doc.layers.new(name)
        msp = doc.modelspace()
        a = msp.add_line((0, 0), (1, 1), dxfattribs={"layer": "WALLS"})
        b = msp.add_line((0, 0), (1, 1), dxfattribs={"layer": "WALLS"})
        msp.add_line((0, 0), (2, 2), dxfattribs={"layer": "WALLS"})
        block = doc.blocks.new("B")
        block.add_circle((0, 0), 2, dxfattribs={"layer": "BLOCK_ONLY"})
        msp.add_blockref("B", (0, 0))
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.dxf"
            doc.saveas(path)
            before = path.read_bytes()
            units, counts, unused, duplicates, skipped = analyze(ezdxf.readfile(path))
            self.assertEqual(units, "Millimeters")
            self.assertEqual(counts["LINE"], 3)
            self.assertIn("EMPTY", unused)
            self.assertNotIn("WALLS", unused)
            self.assertNotIn("BLOCK_ONLY", unused)
            self.assertEqual(duplicates, [[a.dxf.handle, b.dxf.handle]])
            self.assertEqual(skipped["INSERT"], 1)
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Drawing units: Millimeters", result.stdout)
            self.assertIn("Exact duplicate groups: 1", result.stdout)
            self.assertEqual(path.read_bytes(), before)
class EdgeTests(unittest.TestCase):
    def test_duplicate_circles(self):
        doc = ezdxf.new()
        msp = doc.modelspace()
        a = msp.add_circle((0, 0), 2)
        b = msp.add_circle((0, 0), 2)
        msp.add_circle((1, 0), 2)
        _, counts, _, duplicates, _ = analyze(doc)
        self.assertEqual(counts["CIRCLE"], 3)
        self.assertEqual(duplicates, [[a.dxf.handle, b.dxf.handle]])

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run([sys.executable, "-B", str(SCRIPT),
                                     str(Path(temp) / "missing.dxf")],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Cannot read DXF:", result.stderr)
