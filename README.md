<p align="center"><img src="assets/logo.svg" width="190" alt="NeuGI MotherShip dotted spaceship"></p>

# NeuGI MotherShip Rust Ecosystem

**The spaceship, in Rust.** Four small binaries that plug into
[MotherShip](https://github.com/neugi-lab/mothership) together or
alone: **ShipVoyage** runs long coding tasks and publishes sites,
**WarpBrowser** reads public pages, **ShipDock** runs untrusted code
in a jail, **PoD** proves work is done. One shared core, one
contract: argv only, secrets scrubbed, hashes everywhere, JSON in
and out, approval before anything leaves the ship.

Direction from Rangga, kept: Rust for new development (25 Dec 2026),
the relay in Rust (30 Dec 2026), every related lane integrated
totally and optionally, shipping grade or it does not ship. The
Python prototypes proved the shapes; this workspace is the lane.

## Measured, 30 Dec 2026

<p align="center"><img src="assets/rss.svg" width="860" alt="Peak RSS: Chrome 646 MB, MotherShip core 162 MB, WarpBrowser Python 23.8 MB, Rust lanes 2.5 to 4.0 MB"></p>

| Proof | Result |
| --- | --- |
| Test suite | **15 of 15 green** (`cargo test --release`) |
| WarpBrowser fetch peak RSS | **4.0 MB**, live fetch example.com 200 in 724 ms |
| ShipVoyage run peak RSS | **3.1 MB**, 6 x 0.5 s steps fanned out, 510 ms total |
| ShipDock run peak RSS | **2.6 MB**, bwrap+netns jail, 11 ms |
| PoD manifest peak RSS | **2.4 MB**, Ed25519 sign and verify |
| Kill -9 mid-voyage, resume | done step executed **1x**, 3 of 3 done, journal chain intact |
| Launch rollback swap | **0.043 ms**, live on the next HTTP request |
| Binary sizes, stripped | ShipDock 458 KB, PoD 636 KB, ShipVoyage 652 KB, WarpBrowser 2.0 MB with TLS roots |
| Controlled Chrome it replaces | 646 MB (MotherShip reaudit v0.10.7) |

Full record in [MEASURED.json](MEASURED.json). Re-run anywhere:
`cargo test --release`, then the commands below.

## The lanes

| Lane | Verb | Alone | With MotherShip |
| --- | --- | --- | --- |
| [ShipVoyage](crates/shipvoyage) | run for hours, publish | CLI plan, checkpoint, resume, launch, rollback, serve | approval on the exact plan and site, status and rollback from the phone |
| [WarpBrowser](crates/warpbrowser) | read public pages | fetch URL to clean JSON | egress approval bound to the exact URL, page text is data |
| [ShipDock](crates/shipdock) | execute code | jailed argv runner, honest tiers | every untrusted command docks first, tier stamped on the result |
| [PoD](crates/pod) | prove done | signed SHA-256 manifest | voyage and launch manifests signed, anyone re-verifies |

Integration contract, total and optional:
[docs/MOTHERSHIP.md](docs/MOTHERSHIP.md).

## Build and run

```bash
cargo build --release
./target/release/warpbrowser fetch https://example.com
./target/release/shipdock doctor
./target/release/shipdock run --root . -- /bin/echo hello dock
./target/release/pod keygen --out-prefix pod-key
./target/release/pod manifest ./site --title "Release" -o pod-manifest.json
./target/release/shipvoyage voyage init plan.json --root . --state .voyage
./target/release/shipvoyage voyage run --state .voyage --workers 6
./target/release/shipvoyage launch publish ./site --target ./published
./target/release/shipvoyage launch serve --target ./published
```

## Branding

One identity across the ecosystem: the NeuGI MotherShip dotted
spaceship, navy `#070d1f`, orange `#ff7a1a`, bone `#f5f0e6`. Each
lane keeps the ship and adds one motif: warp ring, dock brackets,
voyage trail, PoD seal. Logos in [assets](assets), one per crate.

## Roadmap to GO

Owner Beto, QC Zeto, coordinator Leto, expiry 31 Dec 2026 18:00 WIB:
soak voyage for hours on test-vm with random kills, public link via
MotherShip relay with TLS, bundle into the MotherShip one-liner,
approval UI for plan and publish, phone status and rollback, PoD
signing wired into launch end to end. A NO-GO on any gate means
find the fix that turns it GO, never shelve the lane.

MIT, NeuGI team.
