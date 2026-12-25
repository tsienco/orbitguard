import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from orbitguard import Policy, Intent, check

P = Policy(allowlist=["GDEST"], per_tx_cap_xlm=10, daily_cap_xlm=50)
ok = Intent("GDEST", 5, memo="bounty-42", reason="pay verified bounty")

def test_approved():
    assert check(P, ok)["approved"]

def test_allowlist():
    r = check(P, Intent("GOTHER", 5, memo="m", reason="r"))
    assert not r["approved"] and any("allowlist" in x for x in r["reasons"])

def test_per_tx_cap():
    assert not check(P, Intent("GDEST", 11, memo="m", reason="r"))["approved"]

def test_daily_cap():
    assert not check(P, ok, spent_today_xlm=48)["approved"]

def test_memo_and_reason_required():
    r = check(P, Intent("GDEST", 5))
    assert not r["approved"] and len(r["reasons"]) == 2

def test_asset_and_amount():
    assert not check(P, Intent("GDEST", 5, asset="DOGE", memo="m", reason="r"))["approved"]
    assert not check(P, Intent("GDEST", 0, memo="m", reason="r"))["approved"]
