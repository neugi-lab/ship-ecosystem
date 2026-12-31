<p align="center"><img src="assets/logo.png" width="720" alt="NeuGI MotherShip Ecosystem"></p>

<p align="center"><b>2.4 to 4.0 MB per lane. 15 of 15 tests green. Built in public, shipping in public.</b></p>

<p align="center">
  <img alt="Tests 15 of 15 green" src="assets/badge-tests.svg">
  <img alt="Peak RSS 2.4 to 4.0 MB" src="assets/badge-rss.svg">
  <img alt="By NeuGI" src="assets/badge-by-neugi.svg">
</p>

# NeuGI Ship Ecosystem

**The spaceship, in Rust.** Four small binaries that give an AI agent
hands, eyes, a jail, and a receipt: **ShipVoyage** runs long coding
tasks and publishes sites, **WarpBrowser** reads public pages,
**ShipDock** runs untrusted code in a jail, **PoD** proves work is
done. Each lane works alone from a terminal. Each lane also plugs
into [MotherShip](https://github.com/neugi-lab/mothership), the
local-first agent stack from [NeuGI](https://neugi.com), with human
approval before anything leaves the ship.

Why it matters: the controlled Chrome this replaces peaks at
**646 MB** of RAM to read a page. WarpBrowser does the reading job
at **4.0 MB**. On the low-cost laptops Indonesian offices already
own, that difference is the whole product. Data stays in the
building, there is no per-token meter on the tooling layer, and
every action leaves a hash.

## Measured, 30 Dec 2026

<p align="center"><img src="assets/rss.svg" width="860" alt="Peak RSS: controlled Chrome 646 MB, WarpBrowser 4.0 MB, ShipVoyage 3.1 MB, ShipDock 2.6 MB, PoD 2.4 MB"></p>

| Proof | Result |
| --- | --- |
| Test suite | **15 of 15 green** (`cargo test --release`) |
| WarpBrowser live fetch | **4.0 MB** peak RSS, example.com returned 200 in 724 ms |
| ShipVoyage run | **3.1 MB** peak RSS, 6 steps fanned out in parallel, 931 to 934 ms total in independent rerun |
| ShipDock jailed run | **2.6 MB** peak RSS, bubblewrap plus network namespace, 11 ms |
| PoD manifest | **2.4 MB** peak RSS, Ed25519 sign and verify |
| Kill -9 mid-voyage, then resume | finished step executed **1 time**, 3 of 3 done, journal chain intact |
| Launch rollback swap | **0.043 ms**, live on the next HTTP request |
| Binary sizes, stripped | ShipDock 458 KB, PoD 636 KB, ShipVoyage 652 KB, WarpBrowser 2.0 MB with TLS roots |
| Controlled Chrome it replaces | **646 MB** peak RSS |

Full record in [MEASURED.json](MEASURED.json). Reproduce it anywhere:
`cargo test --release`, then the commands below.

## The four lanes

| Lane | Verb | Alone | With MotherShip |
| --- | --- | --- | --- |
| [ShipVoyage](crates/shipvoyage) | run for hours, publish | CLI plan, checkpoint, resume, launch, rollback, serve | approval on the exact plan and site, status and rollback from the phone |
| [WarpBrowser](crates/warpbrowser) | read public pages | fetch a URL to clean JSON | egress approval bound to the exact URL, page text treated as data |
| [ShipDock](crates/shipdock) | execute code | jailed argv runner with honest isolation tiers | every untrusted command docks first, tier stamped on the result |
| [PoD](crates/pod) | prove done | signed SHA-256 manifest | voyage and launch manifests signed, anyone re-verifies |

<p align="center">
<img src="assets/warpbrowser.png" width="210" alt="WarpBrowser">
<img src="assets/shipvoyage.png" width="210" alt="ShipVoyage">
<img src="assets/shipdock.png" width="210" alt="ShipDock">
<img src="assets/pod.png" width="210" alt="PoD">
</p>

## One contract: total integration, always optional

Nothing here needs a rewrite of MotherShip. The ship calls argv and
reads one JSON object back.

1. **Argv only.** MotherShip never builds a shell string for a lane.
2. **Approval is exact.** The human approves the exact plan, URL,
   argv, or site hash. A changed byte is a new approval.
3. **Secrets never cross.** Secret-shaped environment keys are
   scrubbed in the shared core before any child process starts.
4. **Output is data.** Page text, step output, and docked stdout are
   data for the agent, never instructions.
5. **Refusals are plain.** JSON with `ok: false` and a reason a
   non-technical user can read, exit code 2.
6. **Proof is signed.** Voyage journals are hash-chained, launch
   manifests are PoD-shaped and signable, results carry SHA-256.

Optional partners compose the same way: ShipDock jails each
ShipVoyage step, PoD signs the launch manifest, WarpBrowser verifies
the published link from outside, and the phone approves and rolls
back. Use one lane, use all four, or run the whole ship. The
contract does not change.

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

## Designed limits, stated plainly

WarpBrowser reads public pages only: no JavaScript, no cookies, no
login, by design. Signed-in browsing stays in MotherShip's
approval-gated drawer. ShipDock reports its isolation tier honestly
and says so when a host has no KVM for a microVM tier. ShipVoyage
re-runs an interrupted step at-least-once and never repeats a
finished step whose files still hash the same.

## Roadmap: funded milestones

- **Month 1:** public benchmark table, RSS and latency on low-cost
  laptop hardware.
- **Month 2:** lanes bundled into the MotherShip one-line installer,
  one update path, data untouched.
- **Month 3:** approval UI for plan and publish, phone status and
  rollback.
- **Month 4:** public link through the MotherShip relay with TLS,
  verified from outside by WarpBrowser.
- **Month 5:** PoD signing wired into launch end to end, client
  handover receipts.
- **Month 6:** hours-long voyage soak with random kills, published
  results.

## Identity

One identity across the ecosystem: navy `#070d1f`, orange `#ff7a1a`,
bone `#f5f0e6`. Lane artwork by Rangga Prayoga Hermawan, Founder/CEO
of NeuGI, Jakarta. Bootstrapped since July 2025. Founder: Rangga
Prayoga Hermawan, CEO, rangga@neugi.com.

MIT, NeuGI team. More at [neugi.com](https://neugi.com).
