"""Eligibility engine. Pure code: it never reads customer notes or model text."""
from datetime import date

def evaluate(o, today=date(2026, 12, 30), defective=False):
    def out(decision, reason, cites, paise=0, fee=0):
        return dict(decision=decision, reason=reason, citations=cites,
                    refund_paise=paise, fee_paise=fee)
    total = o["total_paise"]
    if o["refunded"]:
        return out("deny", "Already refunded", [])
    if o["flagged"] or total > 5_000_000:
        return out("escalate", "Manual review required", ["Fraud Escalation §1"])
    if o["status"] == "processing":
        return out("approve", "Cancellation", ["Shipping and SLA §2"], total)
    if o["status"] != "delivered":
        return out("escalate", "No rule for this shipment state", ["Escalation §1"])
    age = (today - date.fromisoformat(o["delivered_on"])).days
    if defective:
        if age <= 365:
            return out("approve", "Defective item", ["Warranty §1"], total)
        return out("deny", "Warranty expired", ["Warranty §1"])
    enterprise = o["tier"] == "enterprise"
    if enterprise:
        window, cite = 45, "Account Tier Rules §1"
    elif o["category"] == "electronics" and o["ordered_on"] >= "2026-10-01":
        window, cite = 15, "Addendum 2026-10-01 §1"
    else:
        window, cite = 30, "Refund Policy §1"
    if age > window:
        return out("deny", f"Outside {window} day window", [cite])
    fee = total // 10 if age > 14 and not enterprise else 0
    cites = [cite] + (["Refund Policy §2"] if fee else [])
    return out("approve", "Return", cites, total - fee, fee)
