# Supplier SKU capture

Workflow reference for Alligator Pricing MCP V2. Start with `capture_supplier_sku` and follow the current action and reference returned by the server. The published supplier strategy provides the applicable steps and source rules.

Submit SKU_WEBSITE as {website:{...},manual?:{...}}. Use the current capturePlan. Keep complete original grids, method-specific charges, tier boundaries, images, parts and login states. Read pricing for table formats and special offers. Never browse S&S.

For a visible browser handoff, execute `capturePlan.navigation` in order and return `website.navigation_evidence` in the same order. Use `{stepId,url,quote}` with a short public excerpt from the exact page. Omit an unavailable step and report its missing fields.

- `READ_METHOD_TABS`: open the named section, then each actual method tab or option. Add canonical `methods` to the step with the original method names, setup, run, inclusion, units and applicability that the current product supports. Keep unverified amounts or conditions under review. Keep summaries out of the same method's detailed rows.
- `OPEN_REQUIRED_PAGE`: check the exact official page in the plan. Submit only the URL and excerpt for that step. Apply a general fee to the SKU only if a separate product-page observation establishes that method and applicability.
- `SNAPSHOT_BEFORE_SWITCH`: capture canonical `grids` for the current displayed state before clicking the named control. Keep quantity tiers, codes, currency, login state, and visible service or applicability for each grid. Read the new state after switching. If `linkedVariantPage` is true, follow only the product’s own method link, verify the same style on that page and record the actual visited URL. Keep distinct decoration methods and blank prices separate, and submit each value once.
- Existing `requiredPage` and `currencyEvidence` also apply. When a navigation step covers the exact legacy required page, submit that evidence once. If the plan requires US site and freight origin evidence, capture the market and ship-from line for the same product; do not submit a freight request or infer a currency without that evidence.
