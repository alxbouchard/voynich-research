"""Small synthetic fixtures for verify_sources. Python 3.9+, no network or image libraries."""
import csv
import hashlib
import io
import json
import tempfile
import unittest
import warnings
import zipfile
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import verify_sources as verify
else:
    import verify_sources as verify


def sha(b):
    return hashlib.sha256(b).hexdigest()


def make_csv(path, records):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(records)


def make_zip(path, entries):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, payload in entries:
            z.writestr(name, payload)


class VerifySources(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ref = self.root / "sources"
        self.ref.mkdir()
        self.data = self.root / "input"
        self.data.mkdir()
        self.z = self.data / "images.zip"
        self.inv = self.data / verify.INVENTORY
        self.txt = self.data / verify.SUMS
        self.pdf = self.data / "book.pdf"
        self.pdf.write_bytes(b"facsimile")
        self.file = "field.tif"
        self.member = "msi/raw/f1r/" + self.file
        self.payload = b"synthetic image"
        self.p = "01_Bruts/f001r/" + self.file
        self.entries = [(self.member, self.payload), ("notes.txt", b"abc")]
        make_zip(self.z, self.entries)
        self.inventory_rows = [
            ["Feuillet", "Type", "Capture", "Code", "Chemin", "Largeur (px)", "Hauteur (px)",
             "Bits par canal", "Octets", "SHA-256", "Original Lazarus", "Source locale"],
            ["f1r", "brut", "001", "RF", self.p, 3, 2, 16, len(self.payload), sha(self.payload),
             "source?usp=drivesdk", f"images/{self.member}"]]
        make_csv(self.inv, self.inventory_rows)
        self.line = f"{sha(self.payload)}  {self.p}\n"
        self.txt.write_text(self.line, encoding="utf-8")
        self.zip_rows = [["archive", "member", "bytes", "sha256"]] + [
            [self.z.name, name, len(payload), sha(payload)] for name, payload in self.entries]
        make_csv(self.ref / "zip.csv", self.zip_rows)
        make_csv(self.ref / "lazarus.csv", [
            ["folio", "group", "capture", "code", "file", "bytes", "sha256", "original",
             "mirror", "archive", "member", "inventory_path", "width", "height", "bits", "folder"],
            ["f1r", "raw", "001", "RF", self.file, len(self.payload), sha(self.payload), "source",
             "", self.z.name, self.member, self.p, 3, 2, 16, "Voynich_001r"]])
        self.reseal()
        for key, value in (("ROOT", self.root), ("RELEASE", (4, 1, 2, 1, 1)), ("ADDITIONAL", None)):
            p = patch.object(verify, key, value)
            p.start()
            self.addCleanup(p.stop)

    def reseal(self):
        # Pin the *new* outer bytes to ensure damaged content fails the inner checks.
        rows = [["name", "bytes", "sha256", "url", "path", "entries"]]
        for f in (self.inv, self.txt, self.z, self.pdf):
            rows.append([f.name, f.stat().st_size, sha(f.read_bytes()), "", f.name, 2 if f == self.z else ""])
        make_csv(self.ref / "drive.csv", rows)

    def run_cli(self, *args, error=None):
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            status = verify.main([str(arg) for arg in args])
        if error is not None:
            self.assertEqual(status, 1, output.getvalue())
            self.assertIn(error, errors.getvalue())
        else:
            self.assertEqual(status, 0, errors.getvalue())
            return [json.loads(line) for line in output.getvalue().splitlines()]

    def test_full_directory_and_nested_lists(self):
        self.assertEqual(self.run_cli(self.data)[0]["zip_members"], 2)
        nested = self.data / "Voynich_TIFF"
        nested.mkdir()
        self.inv.rename(nested / self.inv.name)
        self.assertEqual(self.run_cli(self.data)[0]["inventory_rows"], 1)
        self.txt.rename(nested / self.txt.name)
        self.assertEqual(self.run_cli(self.data)[0]["checksum_rows"], 1)
        self.txt.write_text(self.line, encoding="utf-8")
        self.run_cli(self.data, error="ambiguous")

    def test_strict_directory_vs_hash_identification(self):
        renamed = self.z.rename(self.data / "other.bin")
        results = self.run_cli(renamed, self.pdf)
        self.assertEqual(results[0]["matches"], ["images.zip"])
        self.assertEqual(results[0]["zip_members"], 2)
        self.assertEqual(results[1]["matches"], ["book.pdf"])
        self.run_cli(self.data, error="missing")
        self.z.write_bytes(self.pdf.read_bytes())
        self.run_cli(self.data, error="wrong size or SHA-256")

    def test_known_member_and_unknown_file(self):
        f = self.data / "renamed"
        f.write_bytes(self.payload)
        result = self.run_cli(f)[0]
        self.assertIn("images.zip/" + self.member, result["matches"])
        self.assertEqual(len(result["matches"]), 2)
        f.write_bytes(b"corrupt")
        self.run_cli(f, error="unknown size or SHA-256")

    def test_tampered_zip_outer_and_inner(self):
        make_zip(self.z, [self.entries[0], ("notes.txt", b"abd")])
        self.run_cli(self.z, error="unknown size or SHA-256")
        self.reseal()
        out = self.data / "output"
        self.run_cli(self.z, "--member", self.member, "--out", out, error="member SHA-256 mismatch")
        self.assertFalse(out.exists())

    def test_duplicate_missing_extra_unsafe_members(self):
        for entries, error in [
            (self.entries + [self.entries[0]], "duplicate"),
            (self.entries[:1], "missing members"),
            (self.entries + [("extra", b"x")], "unexpected member"),
            (self.entries + [("../outside", b"x")], "unsafe name"),
            ([self.entries[0], ("notes.txt", b"abcd")], "unexpected member or size")]:
            with self.subTest(error=error), warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                make_zip(self.z, entries)
                self.reseal()
                self.run_cli(self.z, error=error)

    def test_catalog_disagreement_or_duplicate(self):
        self.zip_rows[1][-1] = "1" * 64
        make_csv(self.ref / "zip.csv", self.zip_rows)
        self.run_cli(self.data, error="inconsistent Lazarus")
        make_csv(self.ref / "zip.csv", self.zip_rows + self.zip_rows[1:])
        self.run_cli(self.data, error="duplicate member")

    def test_inventory_metadata_and_duplicate(self):
        self.inventory_rows[1][2] = "002"
        make_csv(self.inv, self.inventory_rows)
        self.reseal()
        self.run_cli(self.inv, error="Capture mismatch")
        self.inventory_rows[1][2] = "001"
        make_csv(self.inv, self.inventory_rows + self.inventory_rows[1:])
        self.reseal()
        self.run_cli(self.inv, error="duplicate")

    def test_sums_corrupt_malformed_duplicate_and_missing(self):
        for entry in ("1"*64 + "  " + self.p + "\n", self.line.replace("  ", " "),
                      self.line + self.line, ""):
            with self.subTest(entry=entry):
                self.txt.write_text(entry, encoding="utf-8")
                self.reseal()
                self.run_cli(self.txt, error=verify.SUMS)

    def test_exclusive_copy(self):
        dest = self.data / "copy.tif"
        for name in ("../outside", "absent.tif"):
            self.run_cli(self.z, "--member", name, "--out", dest, error="name" if name[0]=="." else "not found")
            self.assertFalse(dest.exists())
        self.run_cli(self.z, "--member", self.member, "--out", dest)
        self.assertEqual(dest.read_bytes(), self.payload)
        self.run_cli(self.z, "--member", "notes.txt", "--out", dest, error="File exists")
        self.assertEqual(dest.read_bytes(), self.payload)
        self.assertFalse((self.data / "msi").exists())

    def test_invalid_options(self):
        for args in [(self.pdf, "--pixels"), (self.z, "--member", self.member),
                     (self.z, "--out", self.data / "copy"),
                     (self.data, "--member", "notes.txt", "--out", self.data / "copy")]:
            with self.assertRaises(SystemExit) as raised, redirect_stderr(io.StringIO()):
                verify.main([str(x) for x in args])
            self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
