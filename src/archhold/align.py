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

"""Law alignment for one local roof check.

The csv record from record.py is unchanged. A receipt hashes that record.
An envelope is emitted only when the product is in the vendored v2.1 enum.
archhold is not in that enum, so the envelope command refuses.
Traction cents stay integers and are not posted: the ledger row is missing.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .record import file_word, record

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "vendor" / "schema-house" / "docs" / "contracts" / "DciEventEnvelope.v2.1.schema.json"
PROVENANCE_PATH = ROOT / "vendor" / "schema-house" / "PROVENANCE.json"
LEDGER_PATH = ROOT / "contracts" / "ledger-binding.json"
MANIFEST_PATH = ROOT / "dci.manifest.json"
PINS_PATH = ROOT / "contracts" / "house-pins.json"

SCHEMA_SHA256 = "f04833d6239e7fe665cdd06ca7c1c369ffb4550428706bdc55438f471182510f"
SCHEMA_COMMIT = "a67042a42e52fc0a8d9c16b9f56814faf17b6c23"
LEDGER_COMMIT = "049670cca086fa75bb7c0738ff573dfcd756de7c"
PRODUCER = "archhold"
PRODUCER_VERSION = "0.1.0"
AS_OF = "2026-11-30"

REQUIRED_MANIFEST = (
    "concept_id",
    "repo",
    "vertical",
    "houses",
    "pinned_shas",
    "lane_locks",
    "pqc_tls_enabled",
    "rollback_command",
    "ip_deposit",
)
KNOWN_HOUSES = (
    "schema-house",
    "api-house",
    "data-house",
    "model-house",
    "media-house",
    "infra-house",
    "eval-house",
    "compliance-house",
    "gtm-house",
    "ui-house",
    "ux-house",
)
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
EVENT_ID_RE = re.compile(r"^[0-9a-f]{32}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
TIME_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,6})?Z$")
EVENT_TYPE_RE = re.compile(r"^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$")
UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$"
)
SOURCE_RE = re.compile(r"^(?!.*\.\.)(?!.*://)(?!.*http)[a-z0-9][a-z0-9_.:/-]{0,80}$")
PAYLOAD_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
def _auth_markers() -> tuple[str, ...]:
    return (
        "better" + "-auth",
        "better" + "_auth",
        "Better" + " Auth",
        "next" + "-auth",
        "next" + "auth",
        "Auth" + "0",
        "auth" + "0",
        "@" + "clerk",
    )


def _net_markers() -> tuple[str, ...]:
    return (
        "import " + "urllib",
        "from " + "urllib",
        "import " + "requests",
        "import " + "httpx",
        "import " + "aiohttp",
        "import " + "socket",
        "from " + "socket",
        "http" + ".client",
    )
DASHES = ("\u2014", "\u2013")


class AlignError(ValueError):
    """The alignment object cannot be built."""


def _load(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise AlignError(f"{path.name} must be an object")
    return data


def schema_bytes_sha256() -> str:
    return hashlib.sha256(SCHEMA_PATH.read_bytes()).hexdigest()


def product_enum() -> list[str]:
    raw = _load(SCHEMA_PATH)["properties"]["product"]["enum"]
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        raise AlignError("product enum is missing")
    return list(raw)


def canonical_bytes(document: dict[str, Any]) -> bytes:
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def stamp_provenance(body: dict[str, Any]) -> dict[str, Any]:
    """SHA-256 of the canonical object after provenance.sha256 is removed."""

    provenance = dict(body["provenance"])
    provenance.pop("sha256", None)
    stamped = dict(body)
    stamped["provenance"] = provenance
    provenance = dict(provenance)
    provenance["sha256"] = hashlib.sha256(canonical_bytes(stamped)).hexdigest()
    stamped["provenance"] = provenance
    return stamped


def event_id_for(product: str, event_type: str, occurred_at: str, tenant_id: str, payload: dict[str, Any]) -> str:
    """First 32 hex digits of a producer-defined preimage. Not a customer id."""

    preimage = "\n".join(
        (
            product,
            event_type,
            occurred_at,
            tenant_id,
            canonical_bytes(payload).decode("utf-8"),
        )
    )
    return hashlib.sha256(preimage.encode("utf-8")).hexdigest()[:32]


def _problems(document: dict[str, Any], products: list[str]) -> list[str]:
    problems: list[str] = []
    required = (
        "envelope",
        "version",
        "event_id",
        "product",
        "event_type",
        "occurred_at",
        "ingested_at",
        "source",
        "tenant_id",
        "livemode",
        "consent",
        "minor_safe",
        "payload",
        "provenance",
    )
    for key in required:
        if key not in document:
            problems.append(f"missing {key}")
    extra = set(document) - set(required) - {"cents", "actor_ref"}
    if extra:
        problems.append("unknown keys " + ",".join(sorted(extra)))
    if document.get("envelope") != "dci.event.envelope":
        problems.append("envelope name")
    if document.get("version") != 2:
        problems.append("version")
    if not isinstance(document.get("event_id"), str) or not EVENT_ID_RE.fullmatch(document.get("event_id", "")):
        problems.append("event_id")
    if document.get("product") not in products:
        problems.append("product")
    if not isinstance(document.get("event_type"), str) or not EVENT_TYPE_RE.fullmatch(document.get("event_type", "")):
        problems.append("event_type")
    for key in ("occurred_at", "ingested_at"):
        value = document.get(key, "")
        if not isinstance(value, str) or not TIME_RE.fullmatch(value):
            problems.append(key)
    source = document.get("source", "")
    if not isinstance(source, str) or not SOURCE_RE.fullmatch(source) or len(source) > 81:
        problems.append("source")
    if not isinstance(document.get("tenant_id"), str) or not UUID_RE.fullmatch(document.get("tenant_id", "")):
        problems.append("tenant_id")
    if not isinstance(document.get("livemode"), bool):
        problems.append("livemode")
    consent = document.get("consent")
    if not isinstance(consent, dict):
        problems.append("consent")
    else:
        if consent.get("granted") is not True:
            problems.append("consent.granted")
        if not isinstance(consent.get("consent_id"), str) or not UUID_RE.fullmatch(consent.get("consent_id", "")):
            problems.append("consent.consent_id")
        scopes = consent.get("scopes")
        allowed = {"telemetry.product", "telemetry.analytics", "flywheel.eval", "graph.identity"}
        if not isinstance(scopes, list) or not scopes or len(scopes) > 32 or any(item not in allowed for item in scopes):
            problems.append("consent.scopes")
        recorded = consent.get("recorded_at", "")
        if not isinstance(recorded, str) or not TIME_RE.fullmatch(recorded):
            problems.append("consent.recorded_at")
    minor = document.get("minor_safe")
    if not isinstance(minor, dict):
        problems.append("minor_safe")
    else:
        if not isinstance(minor.get("subject_is_minor"), bool):
            problems.append("subject_is_minor")
        export = minor.get("export_class")
        if export not in {"internal_only", "aggregate_ok", "external_ok"}:
            problems.append("export_class")
        if minor.get("subject_is_minor") is True and export != "internal_only":
            problems.append("minor export")
    payload = document.get("payload")
    if not isinstance(payload, dict) or len(payload) > 32:
        problems.append("payload")
    elif any(not PAYLOAD_KEY_RE.fullmatch(key) or isinstance(value, float) or not isinstance(value, (str, int, bool, type(None))) for key, value in payload.items()):
        problems.append("payload value")
    if "cents" in document:
        cents = document["cents"]
        if not isinstance(cents, dict) or any(isinstance(value, bool) or not isinstance(value, int) for value in cents.values()):
            problems.append("cents")
    if "actor_ref" in document:
        if not UUID_RE.fullmatch(str(document["actor_ref"])):
            problems.append("actor_ref")
        scopes = consent.get("scopes") if isinstance(consent, dict) else []
        if "graph.identity" not in scopes:
            problems.append("actor scope")
    provenance = document.get("provenance")
    if not isinstance(provenance, dict):
        problems.append("provenance")
    else:
        digest = provenance.get("sha256", "")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            problems.append("sha256")
        else:
            check = dict(document)
            bare = dict(provenance)
            bare.pop("sha256", None)
            check["provenance"] = bare
            if hashlib.sha256(canonical_bytes(check)).hexdigest() != digest:
                problems.append("sha256 mismatch")
    return problems


def schema_roundtrip_fixture() -> dict[str, Any]:
    """One schema-valid object for the hash rule. It is not an archhold event."""

    payload = {"desk": "archhold", "fixture": 1}
    occurred = "2026-11-30T20:16:00Z"
    tenant = "00000000-0000-4000-8000-000000000001"
    body = {
        "envelope": "dci.event.envelope",
        "version": 2,
        "event_id": event_id_for("workflow", "schema.roundtrip", occurred, tenant, payload),
        "product": "workflow",
        "event_type": "schema.roundtrip",
        "occurred_at": occurred,
        "ingested_at": occurred,
        "source": "archhold.fixture",
        "tenant_id": tenant,
        "livemode": False,
        "consent": {
            "granted": True,
            "consent_id": "00000000-0000-4000-8000-000000000002",
            "scopes": ["telemetry.product"],
            "recorded_at": occurred,
        },
        "minor_safe": {"subject_is_minor": False, "export_class": "internal_only"},
        "payload": payload,
        "provenance": {"producer": PRODUCER, "producer_version": PRODUCER_VERSION},
    }
    stamped = stamp_provenance(body)
    problems = _problems(stamped, product_enum())
    if problems:
        raise AlignError("fixture refused: " + ", ".join(problems))
    return stamped


def envelope_refusal() -> dict[str, Any]:
    """Refuse an archhold envelope. The v2.1 enum has no archhold product."""

    products = product_enum()
    if schema_bytes_sha256() != SCHEMA_SHA256:
        raise AlignError("vendored schema hash moved")
    if "archhold" in products:
        raise AlignError("product enum now contains archhold; the writer needs a founder decision")
    return {
        "accepted": False,
        "products": products,
        "reason": "product archhold is not in the DciEventEnvelope v2.1 enum",
        "schema_commit": SCHEMA_COMMIT,
        "schema_sha256": SCHEMA_SHA256,
    }


def receipt_document(desk: str, formula: str, lines: list[str], words: list[str]) -> dict[str, Any]:
    """Hash the existing record. Money is 0 cents. This is not a stamp."""

    rows = [{"line": line, "word": item} for line, item in zip(lines, words)]
    payload = record(desk, file_word(words), formula, rows)
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return {
        "desk": desk,
        "exit": payload["exit"],
        "export_class": "internal_only",
        "formula": formula,
        "keep": False,
        "kind": "local_receipt",
        "paying_customers": 0,
        "revenue_cents": 0,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "stamp": False,
        "subject_is_minor": False,
        "word": payload["word"],
    }


def traction_status() -> dict[str, Any]:
    """Integer cents for this desk. Refused until a ledger row and a data-house export exist."""

    binding = _load(LEDGER_PATH)
    concept_id = binding.get("concept_id")
    accepted = isinstance(concept_id, int) and not isinstance(concept_id, bool) and concept_id > 0
    return {
        "accepted": accepted,
        "as_of": AS_OF,
        "concept_id": concept_id,
        "paying_customers": 0,
        "reason": "concept_id is UNKNOWN on ledger " + LEDGER_COMMIT + " and source.path must name a data-house export",
        "revenue_cents_mtd": 0,
    }


def manifest_gaps() -> list[str]:
    """Same required keys as dci-check. A missing concept_id stays a failure."""

    data = _load(MANIFEST_PATH)
    gaps: list[str] = []
    if "concept_id" not in data:
        gaps.append("missing required fields: concept_id")
    elif isinstance(data["concept_id"], bool) or not isinstance(data["concept_id"], int) or data["concept_id"] < 1:
        gaps.append("concept_id must be a positive integer")
    houses = data.get("houses")
    if not isinstance(houses, dict):
        gaps.append("houses")
        return gaps
    for name in KNOWN_HOUSES:
        value = houses.get(name)
        if not isinstance(value, dict) or not SHA_RE.fullmatch(str(value.get("sha", ""))):
            gaps.append(f"pin {name}")
    locks = data.get("lane_locks")
    if isinstance(locks, dict):
        seen: dict[str, str] = {}
        for lane, paths in locks.items():
            if not isinstance(paths, list):
                gaps.append(f"lane {lane}")
                continue
            for raw in paths:
                if raw in seen:
                    gaps.append(f"overlap {raw}")
                seen[raw] = lane
    if data.get("pqc_tls_enabled") is not False and data.get("pqc_tls_enabled") is not True:
        gaps.append("pqc_tls_enabled")
    deposit = data.get("ip_deposit")
    if not isinstance(deposit, dict) or not str(deposit.get("none_reason", "")).strip():
        gaps.append("ip_deposit")
    return gaps


def source_violations(root: Path | None = None) -> list[str]:
    """Auth vendors and network clients are refused in this library."""

    base = ROOT if root is None else root
    found: list[str] = []
    for path in (base / "src").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for marker in _auth_markers() + _net_markers():
            if marker in text:
                found.append(f"{path.relative_to(base)}:{marker}")
    return found


def dash_violations(root: Path | None = None) -> list[str]:
    base = ROOT if root is None else root
    found: list[str] = []
    for path in base.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if any(mark in text for mark in DASHES):
            found.append(str(path.relative_to(base)))
    return found


def dumps(document: dict[str, Any]) -> str:
    return json.dumps(document, separators=(",", ":"), sort_keys=True)
