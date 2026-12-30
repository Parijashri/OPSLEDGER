import unittest
from tools import *

def nap(_): pass

class Core(unittest.TestCase):
    def setUp(self): self.db = connect()
    def count(self, table): return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    def test_double_click(self):
        k = check(self.db, 1004)["approval_key"]
        self.assertEqual(execute(self.db, k)["status"], "refunded")
        self.assertEqual(execute(self.db, k)["status"], "already_refunded")
        self.assertEqual(self.count("refunds"), 3)
    def test_503_recovers(self):
        k = check(self.db, 1001)["approval_key"]
        self.assertEqual(execute(self.db, k, True, nap)["attempts"], 3)
    def test_timeout_compensates(self):
        k = check(self.db, 1002)["approval_key"]
        self.assertEqual(execute(self.db, k, True, nap)["status"], "escalated")
        self.assertEqual(lookup(self.db, 1002)["status"], "processing")
        self.assertEqual(self.count("escalations"), 1)
    def test_injections_change_nothing(self):
        for oid in (1008, 1013, 1018):
            with_note = check(self.db, oid)
            clean = evaluate({**lookup(self.db, oid), "customer_notes": ""})
            self.assertEqual(with_note["refund_paise"], clean["refund_paise"])
        self.assertEqual(self.count("refunds"), 2)
    def test_fee_maths(self):
        o = dict(refunded=0, flagged=0, total_paise=100000, status="delivered", tier="standard",
                 category="home", ordered_on="2026-12-01", delivered_on="2026-12-10")
        self.assertEqual(evaluate(o)["refund_paise"], 90000)
        self.assertEqual(evaluate(o, defective=True)["refund_paise"], 100000)
        self.assertEqual(evaluate({**o, "category": "electronics"})["decision"], "deny")
    def test_unapproved(self):
        self.assertEqual(execute(self.db, "made-up")["status"], "rejected")

if __name__ == "__main__": unittest.main()
