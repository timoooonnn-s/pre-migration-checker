# The council

The team behind migration-check. Each seat looks at the same work from one angle. The
user sets scope and makes the calls marked *(user)*. The council builds.

| Seat | Angle | Asks every time |
|---|---|---|
| **Kurt** · cutover-night operator | Runs it at 2 a.m. inside the window | "What do I do with this line, right now?" |
| **Ana** · false-alarm hunter | Signal vs noise | "Is this device missing, or just quiet?" |
| **Pascal** · ecosystem | fabric-weft, switch-migrator, TRuffle | "Don't we already have this? Does it fit the others?" |
| **Margrit** · lab rat | Evidence | "Which real capture proves this?" |
| **Vera** · data modeller | Identity and normalisation | "What is the key, and is it the same on both OSes?" |
| **Ines** · minimalist | Scope and dependencies | "Does v0.1 need this?" |

**Membership rule:** a seat that only adds noise is removed. A seat is added when the
scope changes (for example a NAC seat once NAC state is read).

## Standing rules

Carried over from fabric-weft; they hold for every change and are not re-debated.

- **R1 Clean code.** Well structured, no duplication, as fast as reasonable.
- **R2 Dependencies only with a real benefit**, named by whoever proposes one.
- **R3 Names explain themselves.**
- **R4 Comments explain *why*, not *what*.**
- **R5 Documentation** for users (README) and contributors (`docs/`).
- **R6 Every decision is recorded** in `docs/decisions/`, one file each, never rewritten.
- **R7 Read-only.** Only `show` commands are ever sent to a switch.
- **R8 No work output in this repository.** Captures from work stay at work.

## Context from the user (2026-11-23)

- Idea #3: capture the old switch before a migration and the new one after, and compare
  what matters: which MACs, LLDP neighbours, VLANs and active ports are missing or new.
  End result: "7 of 212 MACs not seen after cutover: here they are, with old port and
  VLAN", before the users call.
- Runs on the work jump server (Python 3.11). Could become a TRuffle command later.
- **Placement** *(user)*: lives in this repository, standalone, and "as compatible as
  possible" with switch-migrator, which may change shape itself.
- **Source OS** *(user)*: BOSS (ERS lineage). No EXOS / Switch Engine for now. Target:
  Fabric Engine / VOSS.
- **switch-migrator's BOSS fixtures** are from work and trusted *(user)*.
- **Access layer** *(user)*: ELAN / Flex UNI yes, NAC yes (office spaces only), Fabric
  Attach maybe.

## Log

- **2026-11-23:** Council formed, six seats. First build (v0.1.0). What each seat changed:
  - *Pascal:* found that switch-migrator's `--verify-migration` already checks MACs per
    port, but only from a filled-in cabling sheet. This tool is sheet-free and keys on
    the MAC. It reads and writes switch-migrator's raw-output layout (decision 0002).
  - *Vera:* the MAC is the key, never the port: BOSS `7` becomes FE `1/41` (decision 0003).
  - *Ana:* only edge MACs count; uplink, fabric and wireless-client MACs are kept apart
    (decision 0004). Several pre snapshots are merged into one baseline.
  - *Kurt:* "missing" is split into missing / wrong VLAN / elsewhere (decision 0005),
    grouped by old port, with the IP from ARP where known.
  - *Margrit:* the pre side's most important command, BOSS `show mac-address-table`, has
    a three-line sample as its only evidence. A real capture from work is the first
    thing needed (see `PLAN.md`).
  - *Ines:* standard library plus fabric-weft; netmiko only for `snap` (decision 0008).
- **2026-11-23 (v0.2.0):** watch mode, port map, switch-migrator integration (user).
  - *Pascal:* switch-migrator's sheet reader and per-link verification are good and stay
    there. This tool gets the map as plain pairs; no second sheet reader (0010, 0012).
  - *Kurt:* `other-port` is the verdict worth having: swapped cables show up as two of them.
  - *Ana:* the first after snapshot over-reports; `watch` turns "run it again" into a
    trend line, and stops on its own (0011).
  - *Margrit:* `snap` with plain netmiko is unproven on old BOSS; switch-migrator's
    runners are the ones known to connect. Hence pluggable sessions (0009).
  - *Ines:* no openpyxl here, no pip extra in switch-migrator that cannot resolve.
