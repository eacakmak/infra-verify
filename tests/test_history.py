import contextlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from infra_verify.history import connect, save, listing, compare, load
from infra_verify.__main__ import main

ROOT = Path(__file__).resolve().parents[1] / "examples"

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "history.sqlite"
        self.db = connect(self.path)
        self.addCleanup(self.db.close)

    def test_roundtrip_all_kinds(self):
        for kind, a, b in [
            ("links","expected.csv","observed.json"),
            ("inventory","inventory-expected.json","inventory-observed.json"),
            ("components","redfish-components-expected.json","redfish-components-observed.json"),
            ("cluster","cluster-expected.json","cluster-observed.json")]:
            with self.subTest(kind=kind):
                first = save(self.db,kind,"lab","before",ROOT/a)
                second = save(self.db,kind,"lab","after",ROOT/b)
                result = compare(self.db,first,second)
                self.assertTrue(result["missing"] or result["unexpected"] or result.get("changed"))
                self.assertFalse(any(compare(self.db,first,first).get(k) for k in ("missing","unexpected","changed")))

    def test_duplicate_label(self):
        save(self.db,"links","lab","before",ROOT/"expected.csv")
        with self.assertRaises(sqlite3.IntegrityError):
            save(self.db,"links","lab","before",ROOT/"expected.csv")
        self.assertEqual(len(listing(self.db)),1)

    def test_scope_mismatch(self):
        a = save(self.db,"links","a","before",ROOT/"expected.csv")
        b = save(self.db,"links","b","before",ROOT/"expected.csv")
        with self.assertRaises(ValueError):
            compare(self.db,a,b)

    def test_checksum(self):
        a = save(self.db,"links","lab","before",ROOT/"expected.csv")
        self.db.execute("UPDATE snapshots SET payload='[]' WHERE id=?", (a,))
        with self.assertRaises(ValueError):
            load(self.db,a)

    def test_persistence_and_digest(self):
        a = save(self.db,"links","lab","before",ROOT/"expected.csv")
        b = save(self.db,"links","lab","copy",ROOT/"expected.csv")
        with contextlib.closing(connect(self.path)) as reopened:
            rows = listing(reopened)
            self.assertEqual(rows[0]["sha256"],rows[1]["sha256"])
            self.assertEqual(load(reopened,a),load(reopened,b))

    def test_cli(self):
        prefix = ["history","--db",str(self.path)]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(prefix+["save","links",str(ROOT/"expected.csv"),"--scope","lab","--label","before"]),0)
            self.assertEqual(main(prefix+["save","links",str(ROOT/"observed.json"),"--scope","lab","--label","after"]),0)
            self.assertEqual(main(prefix+["list"]),0)
            self.assertEqual(main(prefix+["compare","1","2"]),1)
            self.assertEqual(main(prefix+["compare","1","1"]),0)
            self.assertEqual(main(prefix+["compare","1","99"]),2)
