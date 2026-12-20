#!/usr/bin/env python3
"""ReliefLedger — auditable disaster-relief installment deferrals on Stellar.

Problem: after floods/quakes, vehicle-finance customers get installment
deferrals/restructuring, but proof is scattered (branch letters, chats).
ReliefLedger turns a deferral decision into a hash-anchored Stellar memo:
contract id + disaster event + deferral months -> SHA-256 -> memo hash.
Anyone (customer, auditor, regulator) can later verify the exact decision
was recorded, without putting personal data on-chain.

Stdlib only. Read-only against Horizon testnet; signing/submitting is done
by the operator with their own key (see README), never by this tool.
"""
import argparse, base64, binascii, hashlib, json, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"

def crc16_xmodem(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc

def valid_account_id(addr: str) -> bool:
    """Validate a Stellar G... StrKey (version byte + 32B key + CRC16)."""
    try:
        raw = base64.b32decode(addr)
    except Exception:
        return False
    if len(raw) != 35 or raw[0] != 48:  # 48 = account ID version byte
        return False
    payload, checksum = raw[:-2], raw[-2:]
    return crc16_xmodem(payload).to_bytes(2, "little") == checksum

def deferral_hash(contract_id: str, event: str, months: int, decision_date: str) -> str:
    canonical = json.dumps(
        {"contract": contract_id, "event": event, "months": months, "date": decision_date},
        sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).hexdigest()

def horizon_get(path: str) -> dict:
    req = urllib.request.Request(HORIZON + path, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)

def latest_ledger() -> int:
    return horizon_get("/ledgers?limit=1&order=desc")["_embedded"]["records"][0]["sequence"]

def verify_tx(tx_hash: str, expected_memo_hash: str) -> dict:
    tx = horizon_get(f"/transactions/{tx_hash}")
    memo = tx.get("memo", "")
    # Horizon returns memo_hash as base64 of the 32 raw bytes
    try:
        memo_hex = base64.b64decode(memo).hex() if tx.get("memo_type") == "hash" else ""
    except Exception:
        memo_hex = ""
    return {"successful": tx.get("successful"), "ledger": tx.get("ledger"),
            "memo_matches": memo_hex == expected_memo_hash.lower()}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("anchor", help="compute memo hash for a deferral decision")
    a.add_argument("--contract", required=True); a.add_argument("--event", required=True)
    a.add_argument("--months", type=int, required=True); a.add_argument("--date", required=True)
    a.add_argument("--account", help="operator Stellar account G... to validate")
    v = sub.add_parser("verify", help="verify a submitted tx carries the memo hash")
    v.add_argument("--tx", required=True); v.add_argument("--memo-hash", required=True)
    sub.add_parser("status", help="Horizon testnet latest ledger")
    args = p.parse_args()
    if args.cmd == "anchor":
        if args.account and not valid_account_id(args.account):
            print(json.dumps({"error": "invalid Stellar account id"})); sys.exit(2)
        h = deferral_hash(args.contract, args.event, args.months, args.date)
        print(json.dumps({"memo_hash_hex": h, "memo_hash_base64": base64.b64encode(bytes.fromhex(h)).decode(),
                          "note": "submit a 0.0000001 XLM self-payment with memo type=hash, then run verify"}, indent=2))
    elif args.cmd == "verify":
        print(json.dumps(verify_tx(args.tx, args.memo_hash), indent=2))
    else:
        print(json.dumps({"horizon": HORIZON, "latest_ledger": latest_ledger()}))

if __name__ == "__main__":
    main()
