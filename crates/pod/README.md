<p align="center"><img src="assets/logo.svg" width="170" alt="Proof of Done by NeuGI dotted spaceship"></p>

# Proof of Done by NeuGI

Signed SHA-256 manifests anyone can re-verify. Done is a proof, not a claim.

Part of the [NeuGI MotherShip Rust ecosystem](../../README.md).
Works alone, integrates totally and optionally:
[contract](../../docs/MOTHERSHIP.md).

```bash
cargo build --release
./target/release/pod keygen
```

Measured 30 Dec 2026: 2.4 MB peak RSS, Ed25519 via ring, tamper and extra-file detection in tests. Full record:
[MEASURED.json](../../MEASURED.json).
