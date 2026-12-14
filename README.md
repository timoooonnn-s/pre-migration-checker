> [!IMPORTANT]
> **Project Moved**
> 
> Further development in this repository has been discontinued. This project has evolved into a sub-feature of **[switch-migrator](https://github.com/timoooonnn-s/switch-migrator)**. Please check out the main project there for future updates.


# migration-check

**Snapshot the switches before a change and after it, then compare by what matters:**
which end-device MACs, LLDP neighbours, VLANs and active ports are missing or new.

```
7 of 212 edge MACs not seen after the change
  missing         5  seen nowhere
  wrong VLAN      1  seen, but only in another VLAN
  elsewhere       1  same VLAN, but only over an uplink or through the fabric
  found         205  on an access port, same VLAN

MISSING (5), by old port
  old-access-01 port 7: 2 MAC(s) (LLDP SEP001122334455)
      00:11:22:00:00:11  VLAN 735   10.7.35.10
```

Read-only: only `show` commands are sent. BOSS (ERS) and Fabric Engine / VOSS.
Python ≥ 3.11 · standard library + [fabric-weft](../fabric-engine-parser) · netmiko only for `snap`.

## Install

```bash
python3.11 -m venv .venv && . .venv/bin/activate
pip install -e ../fabric-engine-parser      # or from the internal mirror
pip install -e '.[capture]'                 # '.[dev]' to work on it
```

### One-file bundle (no git on the target)

```bash
python3 tools/make-bundle.py     # -> dist/pre-migration-checker-bundle-<version>-fabric-weft-<version>.py
```

One self-extracting text file with migration-check **and** fabric-weft (read
from `../fabric-engine-parser`, unpacked to `vendor/fabric-weft/`, only its
`src/`, `pyproject.toml` and `README.md`). On the target:

```bash
python3 pre-migration-checker-bundle-<...>.py         # new ./pre-migration-checker, or update the copy you are in
python3 pre-migration-checker-bundle-<...>.py --list  # what is inside
```

It prints the install line - `pip install -e vendor/fabric-weft -e '.[capture]'`
into a Python 3.11+ `.venv`. netmiko and paramiko still come from pip. This
bundle is for migration-check on its own: switch-migrator's bundle carries its
own copy of migration-check and fabric-weft for its MAC check. An update rewrites only what changed, removes what an earlier bundle
installed and this one dropped (`.pre-migration-checker-files`), and never
touches snapshots, results, `.venv` or `.git`; a SHA-256 stops a damaged
attachment before anything is written. The name carries both versions; the same
contents under an existing name are a no-op, different contents are refused
until one of them is bumped (`--force` overrides). `vendor/` and the file list
are git-ignored, so unpacking into a checkout adds nothing untracked.

## Use

```bash
# the day before, and again right before the window: two baselines are better than one
migration-check snap snapshots/pre-day-before --label pre --inventory switches.yaml
migration-check snap snapshots/pre --label pre --device 10.1.1.10=old-access-01 --platform boss
migration-check show snapshots/pre          # is the baseline complete? MACs per role per switch

# after the change
migration-check snap snapshots/post --label post --device 10.2.0.41=leaf-01 --platform fe
migration-check diff --before snapshots/pre-day-before --before snapshots/pre \
                     --after snapshots/post --json result.json
```

- `--inventory` takes switch-migrator's `switches.yaml` or a CSV (`name,host,platform`).
- The password is asked for, or read from `MIGRATION_CHECK_PASSWORD`; the user name from
  `--username`, `MIGRATION_CHECK_USERNAME` or your login. Neither is ever written.
- `diff` also reads switch-migrator `--save-raw` folders (same layout). For a folder
  whose files do not tell the platform: `--assume-platform boss|fe`.
- Exit codes: `0` clean, `1` something to look at, `2` could not run.

**A device that has not sent a frame since the change is in no MAC table yet** and shows
as missing until it does. So instead of one `diff`, let `watch` take the after snapshots:

```bash
migration-check watch snapshots/post --before snapshots/pre --device 10.2.0.41=leaf-01 \
                --platform fe --interval 120 --rounds 15 --stable 3
# round  1  23:41:05  not found   31 of 212  (missing 27, wrong VLAN 1, elsewhere 3)
# round  2  23:43:09  not found   12 of 212  (missing 8, wrong VLAN 1, elsewhere 3)  back since last round 19
# ...
# stopped after round 5: the number not found stopped falling
```

Each round is a normal snapshot (`snapshots/post/round-NN`); the last round's full
report is printed.

### With the cabling sheet: `--port-map`

```bash
migration-check diff --before snapshots/pre --after snapshots/post --port-map Cabling.csv
```

A CSV with the columns 'Old switch', 'Old port', 'New switch', 'New port' (switch-migrator's
`--csv` export of the Cabling sheet works as it is). It adds the verdict **other port**:
the MAC is back on an access port, but not on the one its row says. Two of those next to
each other are swapped cables. Rows whose new port is down or unknown are listed. The
.xlsx sheet is read by switch-migrator (below), not here.

### From switch-migrator

`switch-migrator --verify-migration cabling.xlsx --mac-baseline output-pre/raw` runs this
comparison as part of its verification: it reads the new switches through its own
connections (legacy SSH for old ERS, console server, `--offline`), uses the sheet as the
port map and writes `mac-check-<timestamp>.txt/.json` with its other reports
(decision 0012). For very old BOSS gear, take the baseline that way too: plain netmiko
may not connect where switch-migrator does (decision 0009).

## How it decides

- **The MAC is the key, not the port** (decision 0003): BOSS `7` becomes FE `1/41`, three
  old stacks become two new switches. All devices of a snapshot are one scope.
- **Only edge MACs are compared** (0004). MACs learned over uplinks, through the fabric,
  or behind a WLAN AP are counted per device but not compared. LLDP decides: a neighbour
  advertising Bridge or Router (and not Telephone or WLAN) makes a port an uplink.
  Override with `--uplink DEVICE:PORT` / `--edge DEVICE:PORT`.
- **Verdicts** (0005, 0010): found · other port (only with a port map) · elsewhere (same
  VLAN, but over an uplink / via another BEB: patched somewhere else) · wrong VLAN (port
  config, or NAC) · missing. `--vlan-map OLD=NEW` for VLANs renumbered on purpose.
- **Lenient and loud** (0007): an unread line, a rejected command or a missing file is a
  problem printed at the top and makes the exit code 1.

## What it cannot see (printed in every report)

- quiet devices (above) · MACs behind ELAN / Switched UNI endpoints on Fabric Engine ·
  devices that fail NAC · anything that is not in a MAC table (power, link without traffic).

## Development

```bash
pytest && ruff check . && ruff format --check . && mypy
```

`council/` holds the team, the rules and the plan; `docs/decisions/` the why;
`tests/fixtures/README.md` where each capture came from. **Snapshots are work data and
never go into this repository** (`.gitignore` blocks `snapshots/`).
