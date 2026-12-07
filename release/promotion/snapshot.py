#!/usr/bin/env python3
"""Create, check, sign, and promote coherent package snapshots.

A snapshot is the exact package set recorded from a pacman local database.
Promotion publishes a channel pointer with one rename, so readers see the
previous pointer or the new one.

Stable accepts only a snapshot that testing already points at, and only with
an approval name. Private keys stay outside git.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

SCHEMA = 1
CHANNELS = ("testing", "rolling", "stable")


class SnapshotError(Exception):
    pass


def parse_desc(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("%") and line.endswith("%") and len(line) > 2:
            current = line.strip("%")
            sections[current] = []
        elif current is not None and line:
            sections[current].append(line)
    return sections


def load_pacman_local(db: Path) -> tuple[list[dict], int | None]:
    if not db.is_dir():
        raise SnapshotError(f"pacman local database not found: {db}")
    packages = []
    install_dates = []
    for entry in sorted(path for path in db.iterdir() if path.is_dir()):
        desc_path = entry / "desc"
        if not desc_path.is_file():
            continue
        fields = parse_desc(desc_path.read_text())
        name = one(fields, "NAME")
        version = one(fields, "VERSION")
        if not name or not version:
            raise SnapshotError(f"{entry.name} is missing a name or version")
        if "INSTALLDATE" in fields and fields["INSTALLDATE"]:
            install_dates.append(int(fields["INSTALLDATE"][0]))
        packages.append(
            {
                "name": name,
                "version": version,
                "arch": one(fields, "ARCH"),
                "base": one(fields, "BASE"),
                "depends": fields.get("DEPENDS", []),
                "provides": fields.get("PROVIDES", []),
                "license": fields.get("LICENSE", []),
            }
        )
    if not packages:
        raise SnapshotError(f"no packages in {db}")
    packages.sort(key=lambda item: item["name"])
    names = [item["name"] for item in packages]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise SnapshotError("duplicate package names: " + ", ".join(duplicates))
    return packages, max(install_dates) if install_dates else None


def one(fields: dict[str, list[str]], key: str) -> str:
    values = fields.get(key, [])
    return values[0] if values else ""


def canonical_packages(packages: list[dict]) -> bytes:
    return json.dumps(packages, sort_keys=True, separators=(",", ":")).encode()


def snapshot_id(packages: list[dict]) -> str:
    return hashlib.sha256(canonical_packages(packages)).hexdigest()


def dependency_name(depend: str) -> str:
    for operator in ("<=", ">=", "=", "<", ">"):
        if operator in depend:
            return depend.split(operator, 1)[0]
    return depend


def unmet_dependencies(packages: list[dict]) -> list[str]:
    names = {item["name"] for item in packages}
    provides = set(names)
    for item in packages:
        for provide in item["provides"]:
            provides.add(provide)
            provides.add(dependency_name(provide))
    missing = []
    for item in packages:
        for depend in item["depends"]:
            if depend in provides or dependency_name(depend) in provides:
                continue
            missing.append(f"{item['name']} depends on {depend}, which is absent from the snapshot")
    return missing


def manifest_document(packages: list[dict], label: str, built_at: int | None) -> dict:
    document = {
        "schema": SCHEMA,
        "id": snapshot_id(packages),
        "source": {"kind": "pacman-local", "label": label},
        "packages": packages,
    }
    if built_at is not None:
        document["installed_at"] = built_at
    return document


def write_manifest(document: dict, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "manifest.json"
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")
    return path


def load_manifest(snapshot: Path) -> dict:
    path = snapshot / "manifest.json"
    if not path.is_file():
        raise SnapshotError(f"missing manifest: {path}")
    document = json.loads(path.read_text())
    if document.get("schema") != SCHEMA:
        raise SnapshotError(f"unsupported snapshot schema: {document.get('schema')}")
    packages = document.get("packages")
    if not isinstance(packages, list) or not packages:
        raise SnapshotError("snapshot has no packages")
    expected = snapshot_id(packages)
    if document.get("id") != expected:
        raise SnapshotError(f"snapshot id {document.get('id')} does not match its packages")
    missing = unmet_dependencies(packages)
    if missing:
        raise SnapshotError("\n".join(missing))
    return document


def gpg(home: Path, args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    command = [
        "gpg",
        "--homedir",
        str(home),
        "--batch",
        "--yes",
        "--pinentry-mode",
        "loopback",
        "--passphrase",
        "",
        *args,
    ]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if check and result.returncode != 0:
        raise SnapshotError(result.stderr.strip() or result.stdout.strip() or "gpg failed")
    return result


def sign_manifest(snapshot: Path, gpg_home: Path) -> Path:
    manifest = snapshot / "manifest.json"
    if not manifest.is_file():
        raise SnapshotError(f"missing manifest: {manifest}")
    signature = snapshot / "manifest.json.sig"
    gpg(gpg_home, ["--detach-sign", "--armor", "--output", str(signature), str(manifest)])
    return signature


def signature_is_valid(snapshot: Path, gpg_home: Path) -> bool:
    signature = snapshot / "manifest.json.sig"
    manifest = snapshot / "manifest.json"
    if not signature.is_file():
        return False
    result = gpg(gpg_home, ["--verify", str(signature), str(manifest)], check=False)
    return result.returncode == 0


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".pointer-")
    try:
        with os.fdopen(descriptor, "w") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        Path(temporary).unlink(missing_ok=True)
        raise


def promote(snapshot: Path, channel: str, channels_root: Path, gpg_home: Path, approved_by: str) -> Path:
    if channel not in CHANNELS:
        raise SnapshotError(f"unknown channel: {channel}")
    document = load_manifest(snapshot)
    if not signature_is_valid(snapshot, gpg_home):
        raise SnapshotError("snapshot signature did not verify")
    if channel == "stable":
        testing = read_pointer(channels_root / "testing" / "pointer.json")
        if testing.get("snapshot_id") != document["id"]:
            raise SnapshotError("stable promotion requires the testing channel to already point at this snapshot")
        if not approved_by.strip():
            raise SnapshotError("stable promotion requires an approval name")
    pointer = {
        "channel": channel,
        "snapshot_id": document["id"],
        "manifest_sha256": hashlib.sha256((snapshot / "manifest.json").read_bytes()).hexdigest(),
        "package_count": len(document["packages"]),
    }
    if approved_by.strip():
        pointer["approved_by"] = approved_by.strip()
    destination = channels_root / channel / "pointer.json"
    atomic_write(destination, json.dumps(pointer, indent=2, sort_keys=True) + "\n")
    return destination


def read_pointer(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text())


def create_snapshot(db: Path, output_root: Path, label: str) -> Path:
    packages, installed_at = load_pacman_local(db)
    missing = unmet_dependencies(packages)
    if missing:
        raise SnapshotError("\n".join(missing))
    document = manifest_document(packages, label, installed_at)
    destination = output_root / document["id"]
    if destination.exists():
        current = json.loads((destination / "manifest.json").read_text())
        if current.get("id") != document["id"] or current.get("packages") != document["packages"]:
            raise SnapshotError(f"snapshot {document['id']} already exists with different contents")
        return destination
    write_manifest(document, destination)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description="Create and promote coherent ANVEX snapshots.")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create")
    create.add_argument("--pacman-db", type=Path, required=True)
    create.add_argument("--output", type=Path, required=True)
    create.add_argument("--label", default="anvex-live-0.1.0-dev")

    verify = sub.add_parser("verify")
    verify.add_argument("snapshot", type=Path)

    sign = sub.add_parser("sign")
    sign.add_argument("snapshot", type=Path)
    sign.add_argument("--gpg-home", type=Path, required=True)

    promote_cmd = sub.add_parser("promote")
    promote_cmd.add_argument("snapshot", type=Path)
    promote_cmd.add_argument("--channel", required=True, choices=CHANNELS)
    promote_cmd.add_argument("--channels-root", type=Path, required=True)
    promote_cmd.add_argument("--gpg-home", type=Path, required=True)
    promote_cmd.add_argument("--approved-by", default="")

    args = parser.parse_args()
    try:
        if args.command == "create":
            path = create_snapshot(args.pacman_db, args.output, args.label)
            print(path)
        elif args.command == "verify":
            document = load_manifest(args.snapshot)
            print(f"{document['id']} {len(document['packages'])} packages")
        elif args.command == "sign":
            print(sign_manifest(args.snapshot, args.gpg_home))
        else:
            print(promote(args.snapshot, args.channel, args.channels_root, args.gpg_home, args.approved_by))
    except SnapshotError as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
