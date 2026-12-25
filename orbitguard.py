#!/usr/bin/env python3
"""OrbitGuard: policy check for AI-agent payment intents on Stellar.

Read-only by design: it never holds keys and never signs. An agent proposes a
payment intent; OrbitGuard checks it against an owner-written policy
(allowlist, per-transaction cap, daily cap, memo requirement) and, optionally,
verifies the destination account exists on Stellar testnet via Horizon.
Only intents that pass may proceed to a separate signer the owner controls.
"""
import argparse, json, sys, urllib.request
from dataclasses import dataclass, field

HORIZON_TESTNET = "https://horizon-testnet.stellar.org"

@dataclass
class Policy:
    allowlist: list = field(default_factory=list)   # destination account ids
    per_tx_cap_xlm: float = 10.0
    daily_cap_xlm: float = 50.0
    require_memo: bool = True
    allowed_assets: list = field(default_factory=lambda: ["XLM"])

@dataclass
class Intent:
    destination: str
    amount_xlm: float
    asset: str = "XLM"
    memo: str = ""
    reason: str = ""

def check(policy: Policy, intent: Intent, spent_today_xlm: float = 0.0) -> dict:
    reasons = []
    if policy.allowlist and intent.destination not in policy.allowlist:
        reasons.append("destination not in allowlist")
    if intent.asset not in policy.allowed_assets:
        reasons.append(f"asset {intent.asset} not allowed")
    if intent.amount_xlm <= 0:
        reasons.append("amount must be positive")
    if intent.amount_xlm > policy.per_tx_cap_xlm:
        reasons.append(f"amount {intent.amount_xlm} exceeds per-tx cap {policy.per_tx_cap_xlm}")
    if spent_today_xlm + intent.amount_xlm > policy.daily_cap_xlm:
        reasons.append(f"daily cap {policy.daily_cap_xlm} would be exceeded "
                       f"(spent {spent_today_xlm} + {intent.amount_xlm})")
    if policy.require_memo and not intent.memo.strip():
        reasons.append("memo required (audit trail)")
    if not intent.reason.strip():
        reasons.append("reason required (agent must state why)")
    return {"approved": not reasons, "reasons": reasons,
            "intent": intent.__dict__, "spent_today_xlm": spent_today_xlm}

def account_exists(account_id: str, horizon: str = HORIZON_TESTNET) -> bool:
    req = urllib.request.Request(f"{horizon}/accounts/{account_id}",
                                 headers={"User-Agent": "orbitguard/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception:
        return False

def main(argv=None):
    p = argparse.ArgumentParser(description="Check an agent payment intent against policy")
    p.add_argument("--policy", required=True, help="policy JSON file")
    p.add_argument("--intent", required=True, help="intent JSON file")
    p.add_argument("--spent-today", type=float, default=0.0)
    p.add_argument("--verify-testnet", action="store_true",
                   help="also check destination exists on Stellar testnet (read-only)")
    a = p.parse_args(argv)
    policy = Policy(**json.load(open(a.policy)))
    intent = Intent(**json.load(open(a.intent)))
    result = check(policy, intent, a.spent_today)
    if a.verify_testnet:
        result["destination_on_testnet"] = account_exists(intent.destination)
        if not result["destination_on_testnet"]:
            result["approved"] = False
            result["reasons"].append("destination not found on Stellar testnet")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["approved"] else 2

if __name__ == "__main__":
    sys.exit(main())
