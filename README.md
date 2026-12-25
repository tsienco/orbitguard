# OrbitGuard — a spending policy guard for AI agents on Stellar

AI agents got wallets in 2026 (x402 / MPP agent payments on Stellar). OrbitGuard
is the missing brake: before an agent's payment intent reaches any signer, it is
checked against an owner-written policy — destination allowlist, per-transaction
cap, daily cap, allowed assets, mandatory memo + stated reason for the audit
trail. Optionally it verifies the destination account exists on Stellar testnet
via Horizon (read-only).

**Read-only by design.** OrbitGuard never holds keys and never signs. Approved
intents proceed to a separate signer the owner controls; rejected intents return
machine-readable reasons the agent can act on.

## How to run

No dependencies (Python 3.10+ standard library only).

```bash
python3 orbitguard.py --policy policy.example.json --intent intent.example.json
# add --spent-today 50 to see the daily cap reject, or
# --verify-testnet to check the destination on Stellar testnet via Horizon
python3 -c "import test_orbitguard as t; [f() for k,f in vars(t).items() if k.startswith('test_')]; print('all tests pass')"
```

Exit code 0 = approved, 2 = rejected (reasons in JSON output).

## Stellar testnet proof

The example policy/intent above are the exact intent that was checked by
OrbitGuard, approved, and then executed on Stellar **testnet** by a separate
signer (OrbitGuard itself never held the key):

- Source account: `GD5XZAYUKEXEYZTSVBXK2TJFV72EMOZDV4TPLDTC72APBIVID5N43TS6`
- Destination account: `GAOHIHV6DI25JQSMV4L3LE6FJRGNPOUDF35E3ZOC27TX5FCN4SJQ27TW`
- Payment: 1 XLM (native), memo `OrbitGuard demo`, ledger 6430828
- Transaction hash: `91901471c4221eb54e86cbd2491bc9bc938e288e90cffc115394f08414cf1a2f`
- Explorer: https://stellar.expert/explorer/testnet/tx/91901471c4221eb54e86cbd2491bc9bc938e288e90cffc115394f08414cf1a2f

Verify it yourself against Horizon (no key needed):

```bash
curl https://horizon-testnet.stellar.org/transactions/91901471c4221eb54e86cbd2491bc9bc938e288e90cffc115394f08414cf1a2f
python3 orbitguard.py --policy policy.example.json --intent intent.example.json --verify-testnet
```

## Status / honesty box

- Working: policy engine (allowlist / caps / asset / memo / reason), CLI,
  Horizon testnet account-existence check, unit tests, and the testnet
  payment proof above (approved intent → separate signer → settled tx).
- Not yet: unsigned-XDR construction, daily-spend persistence, signer
  integration, mainnet deployment. This is a small, auditable prototype,
  not a production wallet or custody product.
- Built during the Stellar Hacks: Full Orbit submission window
  (2026-12-14 → 2026-12-29) for that hackathon; demo video optional there.

## Why

Agent payments need the same thing corporate cards have: limits, allowlists and
an audit trail — enforced *before* signing, by code the agent cannot talk its
way around. OrbitGuard is that check, small enough to audit in one sitting.
