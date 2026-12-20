"""Check the immutable public kit in a clone or GitHub download without history."""
import hashlib
import json
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


class ReadingKit(unittest.TestCase):
    def test_round7_delivery_matches_tree(self):
        root = ROOT / "research/2026-12-20-round-7"
        packet = ROOT / "sources/Voynich-Round-7-2026-12-20.zip"
        digest = hashlib.sha256(packet.read_bytes()).hexdigest()
        self.assertIn(digest, (ROOT / "sources/README.md").read_text(encoding="utf-8"))
        manifest = (root / "MANIFEST.sha256").read_bytes()
        files = {"MANIFEST.sha256": hashlib.sha256(manifest).hexdigest()}
        for line in manifest.decode("utf-8").splitlines():
            sha, name = line.split("  ", 1)
            self.assertNotIn(name, files)
            self.assertRegex(sha, r"^[0-9a-f]{64}$")
            self.assertTrue((root / name).resolve().is_relative_to(root.resolve()))
            files[name] = sha
        with zipfile.ZipFile(packet) as z:
            prefix = "Voynich-Round-7/"
            self.assertEqual(len(z.namelist()), len(files))
            self.assertEqual(set(z.namelist()), {prefix + path for path in files})
            self.assertLess(sum(m.file_size for m in z.infolist()), 12_000_000)
            for name, sha in files.items():
                content = (root / name).read_bytes()
                self.assertEqual(hashlib.sha256(content).hexdigest(), sha, name)
                self.assertTrue(z.read(prefix + name) == content, name)

    def test_archive_and_member_hashes(self):
        record = json.loads((ROOT / "sources/reading_kit.json").read_bytes())
        self.assertRegex(record["name"], r"^Voynich_reprise_\d+_[0-9a-f]{7}\.zip$")
        file = ROOT / "sources" / record["name"]
        self.assertEqual(file.stat().st_size, record["bytes"])
        self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(), record["sha256"])
        with zipfile.ZipFile(file) as z:
            names = set(z.namelist())
            self.assertEqual(len(names), len(z.namelist()))
            self.assertEqual(len(names), record["members"])
            self.assertTrue(all(re.fullmatch(r"[\w/-]+\.(?:md\.txt|md|txt|csv|json)", p) and not p.startswith("/")
                                for p in names))
            self.assertLess(sum(i.file_size for i in z.infolist()), 20_000_000)
            sums = {}
            for row in z.read("SHA256SUMS.txt").decode().splitlines():
                digest, path = row.split("  ", 1)
                self.assertNotIn(path, sums)
                self.assertEqual(digest, hashlib.sha256(z.read(path)).hexdigest(), path)
                sums[path] = digest
            self.assertEqual(set(sums), names - {"SHA256SUMS.txt"})
            content = json.loads(z.read("manifest.json"))
            self.assertEqual(content["revision"], record["source_revision"])
            self.assertEqual(content["reports"], record["distinct_reports"])
            self.assertEqual(content["entries"], record["entries"])
            files = {r["original"]: r for r in content["records"]}
            self.assertEqual({r["path"] for r in files.values()},
                             names - {"START_HERE.md", "manifest.json", "SHA256SUMS.txt"})
            reports = json.loads(z.read("sources/research.json"))
            self.assertEqual(len(reports), record["entries"])
            self.assertEqual(len({r["report"] for r in reports}), record["distinct_reports"])
            for entry in reports:
                r = files[entry["report"]]
                self.assertIn(entry["id"], r["ids"])
                self.assertEqual(entry["report_sha256"], sums[r["path"]])
            for r in files.values():
                self.assertEqual(r["sha256"], sums[r["path"]])
                self.assertEqual(r["bytes"], z.getinfo(r["path"]).file_size)
            links = re.findall(r"\]\(([^)]+)\)", z.read(record["first_file"]).decode())
            prefix = "https://github.com/alxbouchard/voynich-research/"
            for target in links:
                self.assertTrue(target in names or (target.startswith(prefix) and
                                record["source_revision"] in target), target)


if __name__ == "__main__":
    unittest.main()
