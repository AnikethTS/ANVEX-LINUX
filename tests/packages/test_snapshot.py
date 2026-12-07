#!/usr/bin/env python3
"""Promotion rules for coherent snapshots."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from release.promotion.snapshot import (
    SnapshotError,
    create_snapshot,
    load_manifest,
    manifest_document,
    promote,
    sign_manifest,
    snapshot_id,
    unmet_dependencies,
    write_manifest,
)


def write_db(root: Path, packages: dict[str, dict]) -> Path:
    db = root / "local"
    for name, spec in packages.items():
        directory = db / f"{name}-{spec['version']}"
        directory.mkdir(parents=True)
        lines = [
            "%NAME%",
            name,
            "%VERSION%",
            spec["version"],
            "%ARCH%",
            "x86_64",
            "%BASE%",
            name,
            "%DEPENDS%",
            *spec.get("depends", []),
            "%PROVIDES%",
            *spec.get("provides", []),
        ]
        (directory / "desc").write_text("\n".join(lines) + "\n")
    return db


def generate_key(home: Path) -> None:
    home.mkdir()
    subprocess.run(
        [
            "gpg",
            "--homedir",
            str(home),
            "--batch",
            "--yes",
            "--pinentry-mode",
            "loopback",
            "--passphrase",
            "",
            "--quick-gen-key",
            "ANVEX Snapshot Test <snapshot-test@anvex.invalid>",
            "default",
            "sign",
            "0",
        ],
        check=True,
        capture_output=True,
        text=True,
    )


class SnapshotTests(unittest.TestCase):
    def test_closed_set_and_promotion_gates(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            db = write_db(
                root,
                {
                    "alpha": {"version": "1.0-1", "provides": ["alpha.so=1-64"]},
                    "beta": {"version": "2.0-1", "depends": ["alpha", "alpha.so=1-64"]},
                },
            )
            snapshot = create_snapshot(db, root / "snapshots", "test")
            document = load_manifest(snapshot)
            self.assertEqual(len(document["packages"]), 2)

            open_db = write_db(root / "open", {"gamma": {"version": "1-1", "depends": ["missing"]}})
            with self.assertRaises(SnapshotError):
                create_snapshot(open_db, root / "snapshots-open", "test")

            gpg_home = root / "gnupg"
            generate_key(gpg_home)
            sign_manifest(snapshot, gpg_home)
            channels = root / "channels"
            promote(snapshot, "testing", channels, gpg_home, "")
            with self.assertRaises(SnapshotError):
                promote(snapshot, "stable", channels, gpg_home, "")
            pointer = promote(snapshot, "stable", channels, gpg_home, "test-approver")
            self.assertEqual(pointer.read_text().count(document["id"]), 1)
            self.assertIn("test-approver", pointer.read_text())

            tampered = root / "tampered"
            broken = manifest_document(
                [{"name": "alone", "version": "1-1", "arch": "x86_64", "base": "alone", "depends": ["gone"], "provides": [], "license": []}],
                "test",
                None,
            )
            broken["id"] = snapshot_id(broken["packages"])
            write_manifest(broken, tampered)
            with self.assertRaises(SnapshotError):
                load_manifest(tampered)

    def test_live_image_snapshot_is_closed_and_signed(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        snapshots = repo / "repositories" / "upstream" / "snapshots"
        manifests = list(snapshots.glob("*/manifest.json"))
        self.assertEqual(len(manifests), 1)
        document = load_manifest(manifests[0].parent)
        self.assertGreater(len(document["packages"]), 100)
        self.assertEqual(unmet_dependencies(document["packages"]), [])
        public = repo / "repositories" / "signing" / "dev-snapshot.pub.asc"
        self.assertTrue(public.is_file())
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            subprocess.run(
                ["gpg", "--homedir", str(home), "--batch", "--import", str(public)],
                check=True,
                capture_output=True,
            )
            verified = subprocess.run(
                [
                    "gpg",
                    "--homedir",
                    str(home),
                    "--batch",
                    "--verify",
                    str(manifests[0].with_suffix(".json.sig")),
                    str(manifests[0]),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(verified.returncode, 0, verified.stderr)


if __name__ == "__main__":
    unittest.main()
