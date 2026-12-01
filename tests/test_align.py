# Copyright 2026 Digital Currensy Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Alignment tests. The roof kernel stays in test_kernel.py."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from archhold.align import (  # noqa: E402
    AS_OF,
    LEDGER_COMMIT,
    SCHEMA_SHA256,
    dash_violations,
    dumps,
    envelope_refusal,
    manifest_gaps,
    product_enum,
    receipt_document,
    schema_bytes_sha256,
    schema_roundtrip_fixture,
    source_violations,
    traction_status,
)
from archhold.record import record  # noqa: E402

PINS = {
    "schema-house": "a67042a42e52fc0a8d9c16b9f56814faf17b6c23",
    "api-house": "dbdf25ae145c1a7cc3f2cf13454ddb14bb142269",
    "data-house": "16d8b2d9c4f264e68ac900c30b3bbe482a7177e5",
    "model-house": "7b952c7b145afb69448824ffb8634badc53dd5ee",
    "media-house": "dbf36d9e9ed2f1ba7a145b0a3b99fbe1e0304b64",
    "infra-house": "518328609f1a9f1e9093300a15bdb4639e9c42ba",
    "eval-house": "db664586e9c44b2fb8888feff9b31ae60ec617fc",
    "compliance-house": "63f257e4b6f8bb923faba5e8df91e84bbe32bcbb",
    "gtm-house": "ff7ad6697ec955dc7a5cb93c7b10dcffa2af38cb",
    "ui-house": "3334fbf351bc34d6974c9f0704df794c67526b11",
    "ux-house": "81675ca5fb7d7497dce0b833e7b5e730389b9326",
}


class AlignTests(unittest.TestCase):
    def test_schema_bytes_match_provenance(self) -> None:
        self.assertEqual(schema_bytes_sha256(), SCHEMA_SHA256)
        provenance = json.loads((ROOT / "vendor" / "schema-house" / "PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertEqual(provenance["sha256"], SCHEMA_SHA256)
        self.assertEqual(provenance["sha"], "a67042a42e52fc0a8d9c16b9f56814faf17b6c23")
        self.assertEqual(provenance["repo"], "DigitalCurrensy/schema-house")

    def test_envelope_refuses_archhold(self) -> None:
        refused = envelope_refusal()
        self.assertFalse(refused["accepted"])
        self.assertNotIn("archhold", refused["products"])
        self.assertEqual(refused["products"], product_enum())
        self.assertIn("workflow", refused["products"])
        self.assertIn("clip", refused["products"])
        self.assertIn("hook", refused["products"])

    def test_fixture_envelope_roundtrip(self) -> None:
        fixture = schema_roundtrip_fixture()
        self.assertEqual(fixture["product"], "workflow")
        self.assertFalse(fixture["livemode"])
        self.assertEqual(fixture["payload"]["fixture"], 1)
        self.assertEqual(len(fixture["provenance"]["sha256"]), 64)
        again = dict(fixture)
        bare = dict(again["provenance"])
        digest = bare.pop("sha256")
        again["provenance"] = bare
        raw = json.dumps(again, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
        self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)

    def test_receipt_cents_are_zero(self) -> None:
        lines = ["missing span=missing roof=100 tensile=missing crack=false ucs=18.80243413 lithostatic=unset"]
        words = ["missing"]
        document = receipt_document("archhold", "Ok is not a keep. Full burial does not balance.", lines, words)
        self.assertIsInstance(document["revenue_cents"], int)
        self.assertEqual(document["revenue_cents"], 0)
        self.assertIsInstance(document["paying_customers"], int)
        self.assertEqual(document["paying_customers"], 0)
        self.assertFalse(document["keep"])
        self.assertFalse(document["stamp"])
        self.assertFalse(document["subject_is_minor"])
        self.assertEqual(document["export_class"], "internal_only")
        self.assertEqual(document["exit"], 1)
        payload = record("archhold", "missing", document["formula"], [{"line": lines[0], "word": "missing"}])
        raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        self.assertEqual(document["sha256"], hashlib.sha256(raw).hexdigest())

    def test_traction_refuses_without_concept_row(self) -> None:
        status = traction_status()
        self.assertFalse(status["accepted"])
        self.assertIsNone(status["concept_id"])
        self.assertEqual(status["revenue_cents_mtd"], 0)
        self.assertIsInstance(status["revenue_cents_mtd"], int)
        self.assertEqual(status["paying_customers"], 0)
        self.assertEqual(status["as_of"], AS_OF)
        self.assertIn(LEDGER_COMMIT, status["reason"])
        self.assertIn("data-house", status["reason"])

    def test_manifest_missing_concept_id(self) -> None:
        manifest = json.loads((ROOT / "dci.manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("concept_id", manifest)
        self.assertEqual(manifest_gaps(), ["missing required fields: concept_id"])
        binding = json.loads((ROOT / "contracts" / "ledger-binding.json").read_text(encoding="utf-8"))
        self.assertIsNone(binding["concept_id"])
        self.assertEqual(binding["status"], "untriaged")
        self.assertIn("UNKNOWN", binding["notes"])

    def test_house_pins_match_live_reads(self) -> None:
        manifest = json.loads((ROOT / "dci.manifest.json").read_text(encoding="utf-8"))
        pins = json.loads((ROOT / "contracts" / "house-pins.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest["houses"]), set(PINS))
        for name, sha in PINS.items():
            self.assertEqual(manifest["houses"][name]["sha"], sha)
            self.assertEqual(pins["houses"][name]["sha"], sha)
            self.assertEqual(manifest["houses"][name]["ref"], "refs/heads/main")

    def test_no_auth_vendor_or_network_client(self) -> None:
        self.assertEqual(source_violations(ROOT), [])
        tree = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "src").rglob("*.py"))
        self.assertNotIn("Aubrei", tree)
        self.assertNotIn("aubrei", tree.casefold())

    def test_no_typographic_dashes(self) -> None:
        self.assertEqual(dash_violations(ROOT), [])

    def test_law_block_names_archhold(self) -> None:
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("<!-- DCI-LAW:BEGIN 2026-11-30 -->", text)
        self.assertIn("<!-- DCI-LAW:END -->", text)
        self.assertIn("DigitalCurrensy/archhold", text)
        self.assertIn("BLOCKED AT STEP 0: Not attached to DigitalCurrensy/archhold.", text)
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)

    def test_receipt_and_refusal_commands(self) -> None:
        env = {**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": str(SRC)}
        receipt = subprocess.run(
            [sys.executable, "-m", "archhold", "receipt", str(ROOT / "examples" / "roof.csv")],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(receipt.returncode, 1, receipt.stderr)
        body = json.loads(receipt.stdout)
        self.assertEqual(body["word"], "missing")
        self.assertEqual(body["revenue_cents"], 0)
        self.assertFalse(body["keep"])
        envelope = subprocess.run(
            [sys.executable, "-m", "archhold", "envelope"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(envelope.returncode, 1, envelope.stderr)
        self.assertFalse(json.loads(envelope.stdout)["accepted"])
        traction = subprocess.run(
            [sys.executable, "-m", "archhold", "traction"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(traction.returncode, 1, traction.stderr)
        self.assertEqual(json.loads(traction.stdout)["revenue_cents_mtd"], 0)
        catalog = subprocess.run(
            [sys.executable, "-m", "archhold", str(ROOT / "examples" / "roof.csv")],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(catalog.returncode, 1, catalog.stderr)
        self.assertEqual(
            catalog.stdout.splitlines()[0],
            "ok span=45 roof=135 tensile=missing crack=false ucs=18.80243413 lithostatic=unset",
        )

    def test_dumps_has_no_space(self) -> None:
        self.assertNotIn(" ", dumps({"b": 1, "a": 0}))


if __name__ == "__main__":
    unittest.main()
