# ReliefLedger

Auditable disaster-relief installment deferrals, anchored on Stellar.

After floods and earthquakes, Indonesian vehicle-finance customers receive
installment deferrals — but proof lives in branch letters and chat threads.
ReliefLedger hashes a deferral decision (contract + disaster event + months +
date) into a Stellar memo hash. No personal data on-chain; anyone can verify
the exact decision was recorded and when.

## Run (stdlib only, Python 3.10+)
```bash
python3 app.py status
python3 app.py anchor --contract CTR-001 --event flood-aceh-2025-11 --months 3 --date 2026-12-20
python3 test_app.py
```

## Anchor on testnet (operator step, own key)
1. Create a testnet keypair (Stellar Lab) and fund it via Friendbot.
2. Submit a minimum self-payment with memo type `hash` = the base64 memo from `anchor`.
3. Verify: `python3 app.py verify --tx <TX_HASH> --memo-hash <HEX>`

Built for Stellar Hacks: Full Orbit (Dec 2026). Testnet. MIT.

## Live testnet anchor (20 Dec 2026)
- Account: `GAVEXZN7ADGXVQRT3ZSA24J4IX3Q6TYURJEXIFLIITQO2CBOQU4LSYUX`
- Tx: `616c946b5d22f795be10121e76ccb0c73c0a7edc03a0dc137249c53203232267` (ledger 6350563)
- Memo hash: `f310b5eb77d0373d1e6374806f2cd680622703390241124f37849e7fd533a4ba`
- Explorer: https://stellar.expert/explorer/testnet/tx/616c946b5d22f795be10121e76ccb0c73c0a7edc03a0dc137249c53203232267
- Verify: `python3 app.py verify --tx 616c946b5d22f795be10121e76ccb0c73c0a7edc03a0dc137249c53203232267 --memo-hash f310b5eb77d0373d1e6374806f2cd680622703390241124f37849e7fd533a4ba`
