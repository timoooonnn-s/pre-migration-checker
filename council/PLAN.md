# Plan

## Done: v0.1.0 (2026-11-23)

- `snap`: read-only capture over SSH (netmiko), BOSS and Fabric Engine, several
  switches in parallel, every command's outcome recorded in `snapshot.json`.
- `show`: what a snapshot holds per device (MACs per role, ports up, problems).
- `diff`: one or more baselines vs after, by MAC: missing / wrong VLAN / elsewhere /
  found, grouped by old port, with IP (ARP) and LLDP neighbour; new edge MACs; VLANs gone;
  LLDP neighbours lost and new; `--vlan-map`, `--uplink`, `--edge`; text and `--json`.
- Reads switch-migrator raw folders (same layout and slug).
- Evidence: Fabric Engine on real lab captures (lab2 vs lab6 is a real before/after);
  BOSS on switch-migrator's work fixtures. Verdict logic on a synthetic scenario.

## Done: v0.2.0 (2026-11-23)

- `watch`: after snapshots every interval into `round-NN`, one trend line per round,
  stops when all found / no progress for N rounds / round limit (decision 0011).
- `--port-map` CSV (switch-migrator column names) and the verdict `other-port`; per-row
  link problems only, the per-link MAC check stays switch-migrator's (decision 0010).
- Capture takes pluggable sessions; `paramiko<4` pinned (decision 0009).
- switch-migrator `--verify-migration --mac-baseline DIR` runs this comparison through
  its own runners and sheet (decision 0012; `switch_migrator/mac_check.py`, uncommitted
  in that repository).

## Next: evidence from work (blocking real use)

Run at work, results stay at work (R8). Check with `migration-check show`:

1. **BOSS `show mac-address-table`, full, from a busy access stack.** The pre side rests
   on it and only three rows have been seen. Does `Number of addresses` match? Stack
   ports? Other `Type` words?
2. **BOSS `show lldp neighbor` with a phone and an AP** (`SysCap` with T and W).
3. **Fabric Engine 8.10 and 9.3 `show vlan mac-address-entry`** with MACs on access ports
   and on an MLT (is INTERFACE the MLT name, as switch-migrator says?).
4. **One real migration**: `snap` the day before and right before, `snap` after, `diff`.
   Compare the result with what the technicians saw.

## Then

- ELAN / Switched UNI MACs: parser for the I-SID MAC table in fabric-weft (command
  syntax to be checked on a switch first), so ELAN endpoints stop being a blind spot.
- switch-migrator: `--mac-baseline` in the interactive menu; watch mode through its
  runners; move its VOSS parsing to fabric-weft.
- Old VOSS baselines: read `show interfaces gigabitEthernet fdb-entry` (what
  switch-migrator saves), so its VOSS raw folders work as a baseline too.
- TRuffle: a command on marked devices that runs `snap` / `diff` (credentials: open).
- Wake silent hosts: ping the IPs of missing MACs from the gateway, then diff again.

## Open questions for the user

- Fabric Attach in use? (APs that get their I-SIDs through FA.)
- NAC: which VLAN does an unauthenticated device land in? Name it in the report.
- PoE: phones and APs that lose power look like missing MACs; read PoE status?
