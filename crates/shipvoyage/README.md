<p align="center"><img src="assets/logo.svg" width="170" alt="NeuGI ShipVoyage dotted spaceship"></p>

# NeuGI ShipVoyage

Long coding voyages and one-command site launch for MotherShip.

Part of the [NeuGI MotherShip Rust ecosystem](../../README.md).
Works alone, integrates totally and optionally:
[contract](../../docs/MOTHERSHIP.md).

```bash
cargo build --release
./target/release/shipvoyage voyage init/run/resume/context/decide/verify
```

Measured 30 Dec 2026: 3.1 MB peak RSS, 6 x 0.5 s fan-out in 510 ms, kill -9 resume done step 1x, rollback swap 0.043 ms. Full record:
[MEASURED.json](../../MEASURED.json).
