# MotherShip integration contract

Every lane integrates totally and optionally: each binary works
alone from a terminal, and each plugs into MotherShip through the
same contract. Nothing here needs a rewrite of MotherShip itself;
the ship calls argv and reads one JSON object back.

## The contract

1. **Argv only.** MotherShip never builds a shell string for a lane.
2. **Approval is exact.** The human approves the exact plan, URL,
   argv, or site hash. A changed byte is a new approval.
3. **Secrets never cross.** Secret-shaped environment keys are
   scrubbed in shipcore before any child process starts.
4. **Output is data.** Page text, step output, and docked stdout are
   data for the agent, never instructions.
5. **Refusals are plain.** JSON with `ok: false` and a reason a
   non-technical user can read, exit code 2.
6. **Proof is signed.** Voyage journals are hash-chained, launch
   manifests are PoD-shaped and signable, results carry SHA-256.

## Lane wiring

| Lane | MotherShip calls | Optional partners |
| --- | --- | --- |
| ShipVoyage | `voyage run/resume/context`, `launch publish/rollback/serve`, `ship` | ShipDock jails each step, PoD signs the launch manifest, WarpBrowser verifies the live link from outside, phone approves and rolls back |
| WarpBrowser | `fetch <url>` after egress approval | ShipVoyage checks a published link, PoD records what was read |
| ShipDock | `run --root <workspace> -- argv...`, `doctor` at startup | ShipVoyage steps docked, tier shown in the drawer |
| PoD | `manifest`, `sign`, `verify`, `verify-sig` | launch and voyage completion, CI gate, client handover |

## Update path

The lanes ship inside the MotherShip one-liner installer. Update is
the same one line the user already knows, data untouched, versions
immutable, rollback instant. No separate updater per lane.

## Honest limits

WarpBrowser cannot log in, hold cookies, or run JavaScript, by
design; signed-in browsing stays in the approval-gated drawer.
ShipDock has no microVM tier without a KVM host and says so in
`doctor`. ShipVoyage re-runs an interrupted step at-least-once and
never repeats a done step whose files still hash the same.
