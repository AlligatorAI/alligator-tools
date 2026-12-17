# Decoration candidate: source-to-field guide

Read this when preparing a `sync_decoration_method` request. The MCP tool's **current input schema** is authoritative for field names, enums, limits, and required nested objects. This guide explains what source evidence belongs in each object; it is not a second validator or a pricing engine.

## Identity and evidence

- Request: `schemaVersion=1`, unique stable `requestKey`, `name`, exact `factory`, selected `factoryScope` and `factoryId`, `note`, and optional update IDs. The authenticated MCP account determines company ownership; do not add account or company fields.
- `sources[]`: one entry per distinct located excerpt, with `/external/<unique-id>` `sourceId`, `documentName`, `documentKey` from the completed upload, original `pageNumber`, verbatim `text`, and a 0–1 `region` on the canonical CRM page image. Every priced cell and every charge must first cite a matching located source. Do not reuse one source ID for multiple priced cells.
- Evidence inside a matrix, cell, charge, input, or rule repeats the matching source ID, page number, and excerpt exactly. Preserve the original file and coordinates so the CRM can highlight the source when a user hovers a price or fee.

## Factory data before method data

- Use `find_factories` with pagination to look for the processing factory. Verify a candidate with `get_factory`. If none matches and the user confirms the name, `create_company_factory` returns a company factory ID; read it back with `get_factory` before using it in a method. A published global factory takes precedence over creating a company duplicate.
- The factory identity is separate from factory-wide rules and decoration methods. Read `get_factory_common_rules` before saving each common item. Use `save_factory_common_rule` with a stable `ruleKey` and `variantKey`: `ruleType=ATTRIBUTE` with `payloadSchemaVersion=1` and `payload.value` for contact, ordering, receiving, or source-only notes; `ruleType=FEE` with `payload.amount`, `currency`, `calculationDimension`, and `participation` only when the factory-wide fee is sufficiently established. Include `sourceRefs` where the original evidence is available. An identical key pair replaces that one company item; a different pair adds another item. Read back effective rules after each save. Do not classify a method-specific fee as factory-wide just because it appears on the same page.
- `get_factory_terms` and `save_factory_terms` hold current-company EQP and special codes. Send the returned `version` when saving. Omit `specialCodes` to retain the encrypted value; readback reports only whether a code exists, never its content. Do not store special codes in common rules or method notes.

## Prices and inputs

- `inputDefinitions[]` records user-supplied calculation dimensions such as quantity, colors, stitches, or size. Do not add a dimension merely because the CRM supports it.
- `priceMatrices[]` records source price tables: actual currency, scope, applicability, axes, quantity rows, and cells. Quantity belongs to the row ranges in the input; CRM displays quantity across the table. Current publication supports one base matrix, or the specifically validated light/dark pair that can be derived exactly from one base matrix. Distinct named services with independent price tables, such as DTF, Embroidery, and Screen Printing, are separate method candidates by default; ask only if the source leaves their identity ambiguous. Other independent tables cannot be combined into one published method under the current contract. Never invent a conversion rule.
- Each cell distinguishes an available source price, an unknown amount, and an explicit not-offered item. Missing or unclear is not zero; an explicit zero is not automatically a free quote. Do not extend a bounded range or fill a gap from the preceding tier. At least one positive available base price is needed for atomic publication.

## Additional specification units

For each applicable method, variant and quantity tier, identify the highest finite base specification M from that table and the stated rate R per positive step X. Use the same metric and units for the requested specification S. Exclude quantity headers, prices and the surcharge row from M. Preserve the formula at import time. S is supplied at quote time.

- Additional steps = `ceil(max(0, S - M) / X)`. Extra cost = steps × R. At or below M use the ordinary matching base price. Above M add the extra cost to the price at M for the same tier, once per applicable billing basis. Do not extrapolate a missing base price.
- With M = 5,000 stitches and X = 1,000, 5,000 adds zero steps, 5,001 and 6,000 add one, 6,001 adds two. With four colors included at the top of a table and a rate per two additional colors, seven colors add two steps.
- For a stitch matrix use the last base range ending at M and one adjacent open range on `stitches` with `from=M+1`, `toAvailable=false`, `to=null`, `pricingMode=INCREMENT`, `stepSize=X`. Its cells contain the incremental rates for their quantity tiers. Cite each rate and base cell. Do not duplicate it as a charge or an unresolved thread surcharge.
- For other metrics retain the metric, threshold M, step X, rate R, upward rounding and source in the candidate. Use a verified executable mapping if available. The current CRM only supports incremental matrix ranges for stitches and blocks generic `rules[].calculation` with `CALCULATION_NOT_SUPPORTED`. If no faithful mapping exists, mark that method blocked and continue with other confirmed methods. Never omit the rate, substitute a flat fee or re-ask the rounding policy.
- If the table, threshold, rate or step cannot be identified, ask only for the missing fact. This rule concerns specification extensions. Keep separately metered services, order quantity breaks and machine-group Run charges distinct.

## Charges, rules, and spoilage

- `charges[]` records each identified fee independently, with name, amount or unavailable state, billing basis, scope, metric references, participation, condition, review state, and located evidence. `participation` describes whether the fee normally enters calculation; it does **not** certify that the source amount or formula was parsed correctly. Use the tool schema and actual source wording to choose `MANDATORY`, `OPTIONAL`, or `UNCONFIRMED`.
- Classify extraction separately: a fully supported fee becomes a structured charge; a fee requiring interpretation is shown to the user and resolved before sync; material that still cannot be parsed is saved only as sourced reference. User confirmation of the candidate does not make an unknown formula executable.
- For an explicitly per-piece, per-position charge, the supported shape is `scope=AREA_UNIT`, `billingBasis=PER_DECORATION_AREA`, `metricReferences=["quantity"]`. For a per-item product charge, use `PRODUCT_UNIT` and `PER_ITEM`. Do not infer these units from a fee name alone.
- For a machine-group Run charge, use a separate charge with `runChargeRule` only when the source establishes the group size, its rate tiers, and the remainder rate. Keep it separate from the base stitch price and other extras. CRM calculates it per decoration area; missing group tiers remain manual pricing. Follow the live tool schema rather than deriving a new formula in the Skill.
- For a separately metered service such as specialty thread outside the table extension, when the source clearly states an amount per fixed stitch count but does not establish which stitches count or how partial increments are charged, retain its known rate in a separate `stitchRateRule`: `amount` is the rate, `amountAvailable=true`, `stitchesPerRate` is the source denominator, `scope=AREA_UNIT`, `billingBasis=PER_DECORATION_AREA`, `metricReferences=["quantity"]`, `participation=UNCONFIRMED`, `stitchBasis=UNCONFIRMED`, and `roundingMode=UNCONFIRMED`. It remains visible with source evidence but does not auto-price. Do not copy the rate into a flat per-item fee.
- `rules[]` preserves source-backed terms or unsupported calculation conditions. Keep a charge in `charges[]` when its amount is identifiable even if its billing basis still needs review; use a sourced rule for conditions that cannot be represented as an executable charge. `issues[]` records unresolved extraction questions; `unmappedEvidence[]` must be resolved before atomic sync.
- Use `spoilageTiers[]` only when the source's dimensions match the tool's color-based tier contract. Its percentage applies to purchased pieces, not to the number of positions. If spoilage varies by position count or another unsupported dimension, preserve the source text as an unsupported rule and leave automatic spoilage unconfigured.

## Before calling the write tool

- Apply the SKILL.md currency, cost and increment defaults before review. Do not present these defaults as open questions. Treat clearly named independent services as separate candidates.
- Include source coverage, charges and any material uncertainties in the review. Reuse existing approvals and proceed to sync immediately once the presented candidate and target are confirmed.
- Keep all arrays and fields required by the live tool schema. Do not truncate a source, price cell, fee, or rule to fit the request-size limit; stop and report the limit if the complete candidate cannot be sent.
- The CRM enforces ownership, schema, status, version, and pricing rules. The agent's review is an additional evidence check, not permission to override those controls.
