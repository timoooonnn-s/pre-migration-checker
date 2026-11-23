"""migration-check snap | show | diff.

Exit codes: 0 clean, 1 something to look at (a MAC not found, a VLAN gone, a problem
reading a snapshot), 2 the command could not run (bad option, unreadable snapshot).
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from migration_check import __version__
from migration_check.compare import LoadedSnapshot, compare, load
from migration_check.model import Platform
from migration_check.report import render_snapshot, render_text, to_json
from migration_check.roles import PortRef
from migration_check.snapshot import SnapshotError

EXIT_CLEAN, EXIT_FINDINGS, EXIT_ERROR = 0, 1, 2


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return int(args.run(args))
    except (SnapshotError, ValueError, OSError) as error:
        print(f"migration-check: {error}", file=sys.stderr)
        return EXIT_ERROR


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="migration-check",
        description="Snapshot switches before and after a change, then compare by MAC.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(required=True, metavar="COMMAND")

    snap = commands.add_parser("snap", help="save the switches' show output into a new folder")
    snap.add_argument("out", type=Path, help="new, empty folder for the snapshot")
    snap.add_argument("--label", help="e.g. pre, post, pre-day-before")
    snap.add_argument("--inventory", type=Path, help="switch-migrator switches.yaml, or CSV")
    snap.add_argument(
        "--device", action="append", default=[], metavar="HOST[=NAME]", help="repeatable"
    )
    snap.add_argument("--platform", type=Platform.from_name, help="for --device: boss | fe")
    snap.add_argument("--username", default=os.environ.get("MIGRATION_CHECK_USERNAME"))
    snap.add_argument("--workers", type=int, default=4, help="switches read in parallel")
    snap.set_defaults(run=_run_snap)

    show = commands.add_parser("show", help="what a snapshot holds, per device")
    show.add_argument("snapshot", type=Path)
    _add_reading_options(show)
    show.set_defaults(run=_run_show)

    diff = commands.add_parser("diff", help="compare snapshots: before (one or more) vs after")
    diff.add_argument(
        "--before", type=Path, action="append", required=True, help="repeatable: merged baseline"
    )
    diff.add_argument("--after", type=Path, required=True)
    diff.add_argument(
        "--vlan-map", action="append", default=[], metavar="OLD=NEW", help="renumbered VLANs"
    )
    diff.add_argument("--json", type=Path, help="also write the full result as JSON here")
    _add_reading_options(diff)
    diff.set_defaults(run=_run_diff)
    return parser


def _add_reading_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--platform", type=Platform.from_name, help="for folders whose files do not tell"
    )
    parser.add_argument(
        "--uplink",
        action="append",
        default=[],
        type=_port_ref,
        metavar="DEVICE:PORT",
        help="treat this port as an uplink (its MACs are not compared)",
    )
    parser.add_argument(
        "--edge",
        action="append",
        default=[],
        type=_port_ref,
        metavar="DEVICE:PORT",
        help="treat this port as an access port, whatever LLDP says",
    )


def _port_ref(text: str) -> PortRef:
    device, colon, port = text.rpartition(":")
    if not colon or not device or not port:
        raise argparse.ArgumentTypeError(f"{text!r}: expected DEVICE:PORT")
    return device, port


def _vlan_map(pairs: Sequence[str]) -> dict[int, int]:
    mapping = {}
    for pair in pairs:
        old, equals, new = pair.partition("=")
        if not equals or not old.strip().isdigit() or not new.strip().isdigit():
            raise ValueError(f"--vlan-map {pair!r}: expected OLD=NEW, e.g. 735=1735")
        mapping[int(old)] = int(new)
    return mapping


def _run_snap(args: argparse.Namespace) -> int:
    from migration_check.capture import capture, parse_target, read_inventory

    targets = read_inventory(args.inventory) if args.inventory else []
    if args.device:
        if args.platform is None:
            raise ValueError("--device needs --platform")
        targets += [parse_target(spec, args.platform) for spec in args.device]
    if not targets:
        raise ValueError("nothing to capture: give --inventory or --device")
    username = args.username or getpass.getuser()
    password = os.environ.get("MIGRATION_CHECK_PASSWORD") or getpass.getpass(
        f"password for {username}: "
    )
    meta = capture(
        targets,
        args.out,
        username=username,
        password=password,
        label=args.label,
        workers=args.workers,
        log=lambda line: print(line, file=sys.stderr),
    )
    loaded = load(args.out)
    print(render_snapshot(loaded), end="")
    print(f"saved: {meta.parent}", file=sys.stderr)
    return EXIT_FINDINGS if loaded.problems else EXIT_CLEAN


def _run_show(args: argparse.Namespace) -> int:
    loaded = load(args.snapshot, platform=args.platform, uplinks=args.uplink, edges=args.edge)
    print(render_snapshot(loaded), end="")
    return EXIT_FINDINGS if loaded.problems else EXIT_CLEAN


def _run_diff(args: argparse.Namespace) -> int:
    def read(path: Path) -> LoadedSnapshot:
        return load(path, platform=args.platform, uplinks=args.uplink, edges=args.edge)

    comparison = compare(
        [read(path) for path in args.before], read(args.after), vlan_map=_vlan_map(args.vlan_map)
    )
    print(render_text(comparison), end="")
    if args.json:
        args.json.write_text(json.dumps(to_json(comparison), indent=2) + "\n", encoding="utf-8")
    return EXIT_CLEAN if comparison.clean else EXIT_FINDINGS


if __name__ == "__main__":
    sys.exit(main())
