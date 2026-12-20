"""Run only the portable reference queries in SQLite, offline."""
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
queries = (ROOT / "02_check.sql").read_text().split(";")

class Grain(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        fixture = (ROOT / "01_setup.sql").read_text().split("CREATE SEMANTIC VIEW")[0]
        self.db.executescript(fixture.replace("TRANSIENT TABLE", "TABLE"))

    def test_reference(self):
        self.assertEqual(self.db.execute(queries[0]).fetchall(), [])
        self.assertEqual(self.db.execute(queries[1]).fetchall(), [("A",400,100),("B",700,500)])
        groups = self.db.execute(queries[2]).fetchall()
        self.assertEqual(groups, [("A",200,60),("B",500,90)])
        self.assertEqual([sum(col) for col in list(zip(*groups))[1:]], [700,150])

    def test_drift(self):
        self.db.execute("UPDATE lab11_contracts SET segment='B' WHERE contract_id=1")
        self.assertEqual(self.db.execute(queries[2]).fetchall(), [("A",100,0),("B",600,150)])

    def test_bad_records(self):
        self.db.execute("UPDATE lab11_payments SET contract_id=999, payment_id=12 WHERE payment_id=11")
        self.db.execute("UPDATE lab11_contracts SET contract_id=3 WHERE contract_id=4")
        self.assertCountEqual(self.db.execute(queries[0]).fetchall(),
                              [("duplicate_payment",12),("duplicate_contract",3),("orphan",12)])

if __name__ == "__main__":
    unittest.main()
