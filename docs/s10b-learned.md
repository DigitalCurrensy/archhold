# S10b learned and earned

Read on 2026-11-30 from DigitalCurrensy/archhold main `27fad8e6257c0f072e3c131e951b1a190fdf8c59`. Alignment commit `ea6604c3d64ea128d154703ddc9fd42f57dcbd3a`. Local result: 47 passed, 0 failed (35 in tests.test_kernel, 12 in tests.test_align).

## Skills

The roof order in `src/archhold/arch.py` already decides missing, thin, wide, weak, crack, load, then ok. New commands call that order. They do not replace it.

## Loops

`PYTHONPATH=src python3 -m unittest tests.test_kernel tests.test_align` is the local check. `.githooks/pre-commit` runs the alignment tests in CI mode because `.github/workflows/check.yml` already calls that hook.

## Graphs

Caller csv goes through `load_catalog` to `hold`, then either the existing line printer or `receipt_document`. Envelope and traction stop before any network write.

## Prompts

The law block in `AGENTS.md` is the 2026-11-30 block with the repo name archhold.

## Decisions

concept_id stays absent. Ledger `049670cca086fa75bb7c0738ff573dfcd756de7c` `MASTER.json` repo index says untriaged and Concept UNKNOWN. Inventing an integer would fail the ledger check and would be a false row.

The envelope copy is schema-house main `a67042a42e52fc0a8d9c16b9f56814faf17b6c23` file `docs/contracts/DciEventEnvelope.v2.1.schema.json` sha256 `f04833d6239e7fe665cdd06ca7c1c369ffb4550428706bdc55438f471182510f`. Instance version is 2. The product enum has no archhold value, so `envelope_refusal` returns accepted false.

House pins are the 11 main SHAs re-read from the GitHub branches API on 2026-11-30. They match concept-ledger draft PR 33 commit `e9c3a54e4bc4c6b755da63c475d3e6a4de2bb947`.

## Mistakes

The open schema-house PR 22 schema is document v2, not the merged document 2.1.0. Pinning PR 22 would have hashed the wrong file. The merged main file is the one in `vendor/schema-house`.

## Gates

`manifest_gaps` reports `missing required fields: concept_id`. That is the dci-check validate failure this tree can prove without the private package installed. `git ls-remote` to the private houses returns Repository not found from this checkout, so `dci-check pins --all-houses` cannot pass here.

## Contracts

Envelope provenance.sha256 is the SHA-256 of the canonical JSON object after that field is removed. `schema_roundtrip_fixture` checks the rule with product workflow and livemode false. That object is a hash fixture, not an archhold event.

Traction integers are 0. `apply_traction.py` at concept-ledger commit `2cfc785e62b2` refuses an unknown concept id and a source path that does not name data-house.

## Design tokens

No UI surface. S3b screenshots are not produced. Palette, contrast, and Lighthouse numbers are not claimed.

## Integrations

No auth vendor. No HTTP client. `verify` still calls local openssl on the worked line. No Stripe key. No remote D1 command.

## Revenue

revenue_cents and revenue_cents_mtd are the integer 0. paying_customers is the integer 0. There is no invoice in `src/archhold/letter.py`.

## Open questions

The founder has to add a concept ledger row before concept_id can be a positive integer. schema-house has to add a product enum value before an archhold envelope can be valid. data-house has to publish an export before traction can be applied. @aio-geo/cli was not run. A public HTTP page does not exist in this repo.

## Unbuilt

No web UI, no gateway client, and no Pages site. Those would be new products, not a gap in the roof check.

## 12-lens

product: one rectangular roof check, ok is not a keep.
contract: envelope v2.1 vendored, traction refused, manifest pins present, concept_id absent.
security: no secret, no private key, public verify key only.
privacy: subject_is_minor false, export_class internal_only, no Aubrei Smith record.
money: integer cents, both counts 0.
UX: command lines only, no screens.
performance: the existing kernel tests still run in well under a second.
license: Apache-2.0, no new dependency.
ops: draft PR, no deploy.
GTM: price FOUNDER_FILL, no LLM ranking sale.
eval: tests.test_kernel plus tests.test_align.
rollback: git revert of the merge commit.

Run S10b: save what we learned, winning prompts, patterns, and fixes to project memory.
