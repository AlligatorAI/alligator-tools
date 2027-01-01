# Decoration candidate: source-to-field guide

Read this for `preflight_decoration_method` and `sync_decoration_method`. The MCP tool's **current input schema** is authoritative for field names, enums, limits, and required nested objects. This guide explains what source evidence belongs in each object; it is not a second validator or a pricing engine.

## Identity and evidence

- Preflight takes `schemaVersion=1`, stable `requestKey`, `name`, exact `factory` name, `sources`, `candidate` and optional `spoilageTiers`. Only sync adds `factoryScope`, `factoryId`, `note` and any update IDs or separate-method flag. The authenticated MCP account determines company ownership; do not add account or company fields.
- `sources[]`: one entry per distinct located excerpt, with `/external/<unique-id>` `sourceId`, `documentName`, `documentKey` from the completed upload, original `pageNumber`, verbatim `text`, and a 0–1 `region` on the canonical CRM page image. Every priced cell and every charge must first cite a matching located source. Every printed price needs a distinct source ID and rectangle. The only exception is the single shared stitch increment described below.
- Evidence inside a matrix, cell, charge, input, or rule repeats the matching source ID, page number, and excerpt exactly. Preserve the original file and coordinates so the CRM can highlight the source when a user hovers a price or fee.

## Preflight before factory writes

For each requested method upload the original or reuse the verified archive, map its canonical page, and run the read-only preflight. Require at least one READY candidate for **this factory** before creating the factory or changing its profile, fees or terms. No READY candidate means no business writes. Recheck the same complete content after any edit. A separate factory-only request needs no method or placeholder.

- Page through `find_factories` and verify candidates with `get_factory`. Reuse a matching published global or company identity. For an authorized import with no match and one unambiguous factory name, use `create_company_factory` and read back `get_factory`. Resolve competing identities before writing.
- Read `get_factory_common_rules` and `get_factory_terms`. For new or changed data, call `sync_factory_common_data` once with `scope`, `factoryId`, `requestKey`, `profile`, `rules` and `terms`. Send contact, ordering and receiving attributes as `profile[]` entries with `ruleKey`, `ruleName`, `value` and `sourceRefs`. For factory-wide fees use `rules[]` with stable `ruleKey` and `variantKey`, `ruleType=FEE`, `payloadSchemaVersion=1` and supported pricing evidence. An identical key pair replaces that company item. Preserve conflicting existing entries until resolved. Method-specific fees stay with their method.
- Copy the current `version`, `eqpEnabled` and `notes` into `terms` unless the user explicitly requested a change. Omit `specialCodes` to retain the encrypted value. Read back both common rules and terms. Check only whether a code exists. Never include code text in a report, common rule or method note.

## Prices and inputs

- `inputDefinitions[]` records user-supplied calculation dimensions such as quantity, colors, stitches, or size. Do not add a dimension merely because the CRM supports it.
- `priceMatrices[]` records source price tables: actual currency, scope, applicability, axes, quantity rows, and cells. Quantity belongs to the row ranges in the input; CRM displays quantity across the table. Current publication supports one base matrix, or the specifically validated light/dark pair that can be derived exactly from one base matrix. Distinct named services with independent price tables, such as DTF, Embroidery, and Screen Printing, are separate method candidates by default; ask only if the source leaves their identity ambiguous. Other independent tables cannot be combined into one published method under the current contract. Never invent a conversion rule.
- Each cell distinguishes an available source price, an unknown amount, and an explicit not-offered item. Missing or unclear is not zero; an explicit zero is not automatically a free quote. Do not extend a bounded range or fill a gap from the preceding tier. At least one positive available base price is needed for atomic publication.
- Build `priceMatrices[].evidence` from the original table headings before mapping amounts. Include a distinct reference for every printed specification heading and quantity tier. For a FROM / TO layout use the printed heading words in reading order, such as `QUANTITY FROM TO`, and the two printed numbers separated by a space, such as `24 41`. Reference that same tier in `rows[].evidence`. Link the individual headings, such as `1 Color` and `2 Color`, to the matching input definition. Keep headers out of the first evidence slot of each price.
- Put quantity bounds in each row. For separate 1 and 2 color columns use two single-value axis ranges and two signatures, `colors=1-1` and `colors=2-2`, even when both cells show the same amount. Use `colors=1-2` only when the source actually prints a single 1–2 range. Each printed base price cites the exact value and a rectangle around that value alone. Check that every row contains one cell per printed specification. For multi-table sources keep evidence scoped to its own table.

- Preserve the difference between a single printed start and an explicit range in each row's evidence. For pricing, a standalone 72 followed by 144 covers 72–143. A printed 72–72 covers only 72. Check the last start above its printed quantity and each finite end at one piece beyond it. Apply this check only to order quantities. Keep color, stitch, size and piece specifications on their own axes.

## Screen printing

- Capture each row header verbatim as row evidence. Save both bounds for a printed range such as 60–70. A printed 610 pc + has no upper bound. Never shrink a range to its first quantity. When the confirmed rule assigns a shared endpoint to the later row, encode 30–40 and 40–50 as 30–39 and 40–50 while preserving both original headings. Leave gaps uncovered. Keep blank cells unknown with no amount. A quantity header cannot establish a zero price.
- Keep the original artwork color count per location. Preserve an explicit dark-garment underbase rule and its exact excerpt in the method rules. For one extra billable color per location, verify whether screens also include that color. Use the confirmed interpretation once. Never add a second offset to a published light/dark pair or assume an extra color for a free underbase.
- For one screen per billable color per location, use `AREA_FIXED`, `ONE_TIME_PER_AREA` and `metricReferences=["colors"]`. Keep new and pulled-screen reprint rates separate, including their source wording and applicability. When the contract cannot express a condition, preserve the evidence and flag the unresolved part for review. Do not publish two unconditional mandatory rates.
- “Screen Charge per Spot Color $15.00 per color” repeats the unit before and after the amount. Capture the full line once as a single spot-color screen fee. Do not count the two mentions twice. Keep halftone/process screens and resets separate, with their own applicability.
- “Screen charge $15 per spot color” means one screen for each billable color at each position. Keep the rate 15 (not the calculated total), scope AREA_FIXED, billingBasis ONE_TIME_PER_AREA, metricReferences ["colors"]. Use MANDATORY when the source establishes the fee applies. Keep unit wording in evidence, not in the free-text condition field. Resolve any actual restriction before sync. Verify Per color as separate location lines. Three billable colors on the left chest cost $15 × 3 = $45 and four on the back cost $15 × 4 = $60, totaling $105 independent of shirt count and sizes. Do not assume shared screens across products. Verify the saved mapping before using it. A screen charge is distinct from an ordinary flat setup fee.
- A requested ink change priced per location uses `AREA_FIXED`, `ONE_TIME_PER_AREA`, `metricReferences=[]` and `OPTIONAL`. Preserve any limit, separate large-order terms and overlapping conditions. Do not multiply a per-location fee by pieces. Keep placement, garment and service restrictions with each fee. A sleeve, pocket, fleece, front-only, puff or label charge must not become a default fee on every order.
- On readback compare the first, interior, last and next uncovered quantity for each bounded row. Check one light and one dark placement against the sheet, then check a second placement, reprint, optional charges and the first unsupported color. Report unresolved items if the stored rules cannot reproduce these conditions. Never publish or edit a customer quote as part of this check.

## Additional specification units

For each applicable method, variant and quantity tier, identify the highest finite base specification M from that table and the stated rate R per positive step X. Use the same metric and units for the requested specification S. Exclude quantity headers, prices and the surcharge row from M. Preserve the formula at import time. S is supplied at quote time.

- Additional steps = `ceil(max(0, S - M) / X)`. Extra cost = steps × R. At or below M use the ordinary matching base price. Above M add the extra cost to the price at M for the same tier, once per applicable billing basis. Do not extrapolate a missing base price.
- With M = 5,000 stitches and X = 1,000, 5,000 adds zero steps, 5,001 and 6,000 add one, 6,001 adds two. With four colors included at the top of a table and a rate per two additional colors, seven colors add two steps.
- For a stitch matrix use the last base range ending at M and one adjacent open range on `stitches` with `from=M+1`, `toAvailable=false`, `to=null`, `pricingMode=INCREMENT`, `stepSize=X`. Its cells contain the incremental rates for their quantity tiers. Cite each rate and base cell. Do not duplicate it as a charge or an unresolved thread surcharge.
- If the source prints one rate for **all** quantity tiers, record the complete sentence once in `sources[]`. Include the stitch boundary, amount and step (for example, “Over 5,000 stitches add $0.40 per 1K”). In each quantity row put one `stitches=5001-+` cell with that positive amount and the same first evidence reference. Keep the same source ID and exact rectangle. Seven quantity tiers and 21 printed base specifications mean 147 independent base locations and seven increment cells pointing to one additional location. Never create duplicate IDs for the same region or shift a rectangle to force acceptance.
- Distinct printed increments keep separate locations even when amounts match. Never share a base location or reuse a pooled rate across matrices. If the rate, step, threshold or coverage is uncertain, resolve that issue before preflight. Do not drop the increment and publish only the base grid.
- For other metrics retain the metric, threshold M, step X, rate R, upward rounding and source in the candidate. Use a verified executable mapping if available. The current CRM only supports incremental matrix ranges for stitches and blocks generic `rules[].calculation` with `CALCULATION_NOT_SUPPORTED`. If no faithful mapping exists, mark that method blocked and continue with other confirmed methods. Never omit the rate, substitute a flat fee or re-ask the rounding policy.
- If the table, threshold, rate or step cannot be identified, ask only for the missing fact. This rule concerns specification extensions. Keep separately metered services, order quantity breaks and machine-group Run charges distinct.

## Small orders

Keep the published quantity tiers. If the source specifies a price adjustment below the first tier, put one rule in that matrix's `gridRules`. Its `threshold` must equal the smallest printed quantity start, greater than 1. Reference the exact clause and its location in `sources`. At or above the threshold, use normal prices. Below it, look up the first tier while retaining the actual purchase quantity for all calculations.

| Printed term | Type and numeric field | At 30 items with an $8 run rate and a 36-item first tier |
| --- | --- | --- |
| Double the run price | `BELOW_MINIMUM_RUN_MULTIPLIER`, `multiplier=2` | 30 × $8 × 2 = $480 |
| Add 50% to the run price | `BELOW_MINIMUM_RUN_MULTIPLIER`, `multiplier=1.5` | 30 × $8 × 1.5 = $360 |
| Add $2 per item | `BELOW_MINIMUM_UNIT_SURCHARGE`, `amount=2` | 30 × ($8 + $2) = $300 |

For a multiplier, use a factor greater than 1. Convert a percentage increase to `1 + percent / 100`. At each location, multiply the first tier's base unit price plus any started stitch increments. With an $8 base and one $0.40 step, doubling gives $16.80 at 35 items and the normal $8.40 at 36.

```json
{"type":"BELOW_MINIMUM_RUN_MULTIPLIER","threshold":36,"multiplier":2,"evidence":[{"sourceId":"/external/minimum","pageNumber":1,"text":"Below 36 pieces double the run price"}]}
```

For a fixed per-item increase, use a positive `amount` in the price table's currency. Add it once per purchased item across all locations and repeat uses. Two $8 locations on 30 items cost $480 for processing plus $60 for the surcharge, or $540. “Per item” already establishes this scope.

```json
{"type":"BELOW_MINIMUM_UNIT_SURCHARGE","threshold":36,"amount":2,"evidence":[{"sourceId":"/external/minimum","pageNumber":1,"text":"Below 36 pieces add $2 per item"}]}
```

Supply only the matching numeric field, with up to six decimal places. Never repeat a small-order clause in `charges` or `rules`, invent a lower tier, or use a markup to fill an unavailable base price. Setup, separate Run charges, finishing and other fees keep their own quantities and rates. Verify the type, threshold, numeric field, evidence and absence of duplicate charges on readback. Never copy a different factory's terms. Omit `gridRules` when there is no such clause. Ask only about genuinely ambiguous scope. Stop the affected method if the stated formula cannot be represented, including a fixed fee explicitly billed per location or per order by this clause.

## Charges, rules, and spoilage

- Keep fees with an unsupported or unclear billing unit in `rules[]` as `category=NOTE` with `calculation=null`. Preserve the fee name, published amount or lack of a stated amount, the exact unit wording, any conditions and located source evidence. For example, a swatch revision at $5 each, a thread color change at $10 per combo, and a $20 logo change with an unspecified unit are three separate notes. Omit them from `charges[]`, even if the source states an amount. Verify that they appear in Notes and do not become selectable or automatic fees. Retain confirmed screen setup, separate Run charges and other supported calculations in their existing structured forms.

- `charges[]` records each identified fee independently, with name, amount or unavailable state, billing basis, scope, metric references, participation, condition, review state, and located evidence. `participation` describes whether the fee normally enters calculation; it does **not** certify that the source amount or formula was parsed correctly. Use the tool schema and actual source wording to choose `MANDATORY`, `OPTIONAL`, or `UNCONFIRMED`.
- Classify extraction separately: a fully supported fee becomes a structured charge; a fee requiring interpretation is shown to the user and resolved before sync; material that still cannot be parsed is saved only as sourced reference. User confirmation of the candidate does not make an unknown formula executable.
- For an explicitly per-piece, per-position charge, the supported shape is `scope=AREA_UNIT`, `billingBasis=PER_DECORATION_AREA`, `metricReferences=["quantity"]`. For a per-item product charge, use `PRODUCT_UNIT` and `PER_ITEM`. Do not infer these units from a fee name alone.
- For a machine-group Run charge, use a separate charge with `runChargeRule` only when the source establishes the group size, its rate tiers, and the remainder rate. Keep it separate from the base stitch price and other extras. CRM calculates it per decoration area; missing group tiers remain manual pricing. Follow the live tool schema rather than deriving a new formula in the Skill.
- For a separately metered service such as specialty thread outside the table extension, when the source clearly states an amount per fixed stitch count but does not establish which stitches count or how partial increments are charged, retain its known rate in a separate `stitchRateRule`: `amount` is the rate, `amountAvailable=true`, `stitchesPerRate` is the source denominator, `scope=AREA_UNIT`, `billingBasis=PER_DECORATION_AREA`, `metricReferences=["quantity"]`, `participation=UNCONFIRMED`, `stitchBasis=UNCONFIRMED`, and `roundingMode=UNCONFIRMED`. It remains visible with source evidence but does not auto-price. Do not copy the rate into a flat per-item fee.
- `rules[]` preserves source-backed terms and fees recorded for reference. A known amount alone does not establish the billing unit. `issues[]` records unresolved extraction questions; `unmappedEvidence[]` must be resolved before atomic sync.
- Use `spoilageTiers[]` only when the source's dimensions match the tool's color-based tier contract. Its percentage applies to purchased pieces, not to the number of positions. If spoilage varies by position count or another unsupported dimension, preserve the source text as an unsupported rule and leave automatic spoilage unconfigured.

## Before calling the write tool

- Apply the SKILL.md currency, cost and increment defaults before review. Do not present these defaults as open questions. Treat clearly named independent services as separate candidates.
- Check source coverage, charges and material uncertainties. For an import, preflight each complete candidate first. Sync and verify only READY methods. Ask only for a missing business decision. A review-only request allows no uploads or writes.
- Keep all arrays and fields required by the live tool schema. Do not truncate a source, price cell, fee, or rule to fit the request-size limit; stop and report the limit if the complete candidate cannot be sent.
- The CRM enforces ownership, schema, status, version, and pricing rules. The agent's review is an additional evidence check, not permission to override those controls.
