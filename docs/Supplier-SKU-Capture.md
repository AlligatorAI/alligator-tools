# Supplier SKU capture

Workflow reference for Alligator Pricing MCP V2. Start with `capture_supplier_sku` and follow the current action and reference returned by the server. The published supplier strategy provides the applicable steps and source rules.

Submit SKU_WEBSITE as {website:{...},manual?:{...}}. Use the current capturePlan. Keep complete original grids, method-specific charges, tier boundaries, images, parts and login states. Read pricing for table formats and special offers. Never browse S&S.

For a visible browser handoff, execute `capturePlan.navigation` in order and return `website.navigation_evidence` in the same order. Use `{stepId,url,quote}` with a short public excerpt from the exact page. Omit an unavailable step and report its missing fields.

- `READ_METHOD_TABS`: open the named section, then each actual method tab or option. Add canonical `methods` to the step with the original method names, setup, run, inclusion, units and applicability that the current product supports. Keep unverified amounts or conditions under review. Keep summaries out of the same method's detailed rows.
- `OPEN_REQUIRED_PAGE`: check the exact official page in the plan. Submit only the URL and excerpt for that step. Apply a general fee to the SKU only if a separate product-page observation establishes that method and applicability.
- `SNAPSHOT_BEFORE_SWITCH`: capture canonical `grids` for the current displayed state before clicking the named control. Keep quantity tiers, codes, currency, login state, and visible service or applicability for each grid. Read the new state after switching. If `linkedVariantPage` is true, follow only the product’s own method link, verify the same style on that page and record the actual visited URL. Keep distinct decoration methods and blank prices separate, and submit each value once.
- Existing `requiredPage` and `currencyEvidence` also apply. When a navigation step covers the exact legacy required page, submit that evidence once. If the plan requires US site and freight origin evidence, capture the market and ship-from line for the same product; do not submit a freight request or infer a currency without that evidence.

## Supplier profile

At the `SUPPLIER_PROFILE` step, read the current `profile` reference. Submit one supplier-wide fee as `{"rule":{...}}` after approval. The example below shows only the pricing and conditions inside that rule.

### Custom supplier fees

Use one stable ruleKey/variantKey per policy. Never submit code, expressions or supplier-specific scripts. Preserve the exact originalText, official sourceUrl and discount code. Check whether the SKU already includes a fee. Use EVERY_PRODUCT, CONFIRMED and AUTOMATIC only when all terms are evidenced. Otherwise retain the evidence as NEEDS_CONFIRMATION / REFERENCE without ruleVersion or tierPolicy.

For custom automatic pricing add pricing.ruleVersion=1 to the verified USD schemaVersion=1 fee. All conditions must match. Compare QUANTITY or ORDER_AMOUNT (net goods × quoted quantity before charges and freight) with EQ, NE, LT, LTE, GT or GTE. Use EQ or NE for IS_REORDER (boolean) or PRODUCT_TYPE (BLANK includes third-party decoration, DECORATED means supplier decoration). Route mismatches must use NOT_APPLICABLE. Use BLOCK only for a documented hard limit. FIXED uses the existing billing units. For an explicit order adjustment on net goods use unit ORDER, base GOODS_COST and either model PERCENT with percent (10 adds 10%) or model MULTIPLIER with multiplier (2 adds one more goods cost). Omit amount and supplierCode for adjustments. Do not apply these to payments, original setup or decoration-only costs.

For less-than-minimum policies verify permission to use the first regular tier, the absolute floor, the fee, route and any exclusions. Use the selected SKU grid's MOQ, never hardcode a sample SKU's first tier. Only when verified, use pricing.tierPolicy=FIRST_TIER with both bounds below. For a fixed minimum replace the second value object with the positive integer count. For a proportion use the supplier's percent, rounded up to whole pieces at quote time. Only PRODUCT_TYPE can additionally restrict this policy. Do not use minimumUnits for the order floor. Example only, not evidence:

```json
{
  "pricing":{"schemaVersion":1,"ruleVersion":1,"tierPolicy":"FIRST_TIER","model":"FIXED","unit":"ORDER","currency":"USD","amount":60,"activation":"AUTOMATIC","freeUnits":0,"minimumUnits":0},
  "conditions":[
    {"field":"QUANTITY","operator":"LT","value":{"ref":"MOQ","percent":100},"onFailure":"NOT_APPLICABLE"},
    {"field":"QUANTITY","operator":"GTE","value":{"ref":"MOQ","percent":50},"onFailure":"BLOCK"}
  ]
}
```

Read back the saved rule and verify the source, revision, both bounds and fee. A successful save alone does not verify pricing. When authorized, preview below the floor, at the floor, immediately below MOQ and at MOQ. Do not duplicate the charge on the SKU.
