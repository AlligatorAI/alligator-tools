"""Read an already obtained PCNA product page. No network, CRM calls, files or net calculations."""
import argparse
from html.parser import HTMLParser
import json
import math
import re
import sys
from urllib.parse import urlsplit

PRICE = "pcan-price-model"  # The supplier spells the element ID this way.
DECORATION = ("pcna-deco-locations", "pdp-deco-locations", "pcna-list-locations")
LISTS = ("DecoratedPrice1", "DecoratedPrice2", "BlankPrice1", "BlankPrice2")
# Only these scalar fields and arrays may cross the page boundary.
COLUMNS = {
    "PCNATierPrice": "TierQuantity TierPrice CurrencyCode Custom1 ActivationDate ExpirationDate",
    "Locations": "LocationId LocationName DecorationPropertyList",
    "DecorationPropertyList": "DecorationId DecorationGeometry DecorationHeight DecorationWidth "
                              "DecorationDiameter DecorationUom",
    "Decorations": "decorationId decorationName defaultDecoration decorationUnitsIncludedUom "
                   "decorationUnitsIncluded decorationUnitsMax ChargeArray",
    "ChargeArray": "chargeId chargeName chargeDescription chargeType chargesPerLocation "
                   "chargesPerColor ChargePriceArray",
    "ChargePriceArray": "xMinQty xUom yMinQty yUom price discountCode priceEffectiveDate priceExpiryDate",
}


def select(data, fields):
    if not isinstance(data, dict):
        raise ValueError
    result = {}
    for key in fields.split():
        value = data.get(key)
        if value is None:
            continue
        if key in COLUMNS:
            if not isinstance(value, list) or len(value) > 1000:
                raise ValueError
            result[key] = [select(item, COLUMNS[key]) for item in value]
        elif isinstance(value, (str, int, float)) and len(str(value)) <= 2000:
            if isinstance(value, float) and not math.isfinite(value):
                raise ValueError
            if key.endswith("Date") and str(value).startswith("0001-01-01"):
                continue
            result[key] = value
        else:
            raise ValueError
    return result


def source(key, raw):
    data = json.loads(raw)
    if key == "pcna-list-locations" and isinstance(data, dict):
        data = data.get("list")
        if isinstance(data, str):
            data = json.loads(data)
    if key != PRICE:
        return select(data, "Locations Decorations")
    model = select(data, "CountryCode")
    for name in LISTS:
        if data.get(name):
            price = select(data[name], "PriceListName PriceListDiscountCode PCNATierPrice")
            if price.get("PCNATierPrice"):
                model[name] = price
    return model


class Page(HTMLParser):
    def __init__(self, product):
        super().__init__()
        self.product = product
        self.identities = set()
        self.page = {}
        self.blocks = {}
        self.parts = {}
        self.tables = []
        self.table = self.cell = self.field = None
        self.gaps = set()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        key = a.get("id")
        classes = a.get("class", "").split()
        if tag == "input" and key == "pcna-sku":
            self.identities.add(a.get("value", "").strip().upper())
        if tag == "input" and key in (PRICE, *DECORATION):
            group = PRICE if key == PRICE else "decoration"
            try:
                block = source(key, a.get("value", ""))
                if block and self.blocks.setdefault(group, block) != block:
                    self.gaps.add("conflicting_" + group)
            except (ValueError, TypeError, RecursionError):
                self.gaps.add("invalid_" + group)
        if tag == "h1" and "product-name" in classes:
            self.field = (tag, "name", [])
        elif tag == "div" and key in ("pdp-sku", "divDecoMethodAdSpot"):
            self.field = (tag, key, [])
        elif tag == "div" and a.get("data-test-selector") == "divSize":
            self.field = (tag, "sizes", [])
        if a.get("data-sku", "").upper() == self.product and a.get("data-colorname") and a.get("data-variantsku"):
            part = {"part_id": a["data-variantsku"], "color": a["data-colorname"].strip()}
            if a.get("data-size"):
                part["size"] = a["data-size"].strip()
            if self.parts.setdefault(part["part_id"], part) != part:
                self.gaps.add("conflicting_variant")
        if tag == "table" and "run-charges-table" in classes:
            self.table = []
        elif self.table is not None:
            if tag == "tr":
                self.table.append([])
            elif tag in ("td", "th") and self.table:
                self.cell = []

    def handle_data(self, data):
        if self.field:
            self.field[2].append(data)
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if self.field and self.field[0] == tag:
            _, key, contents = self.field
            self.field = None
            text = " ".join("".join(contents).split())
            if key == "pdp-sku":
                self.identities.add(text.upper())
            elif key == "name":
                self.page["name"] = text
            elif key == "sizes":
                self.page["product_info"] = {"sizes": split_names(text)}
            elif ":" in text:
                self.page["available_methods"] = split_names(text.partition(":")[2])
        if self.table is not None:
            if tag in ("th", "td") and self.cell is not None:
                self.table[-1].append(" ".join("".join(self.cell).split()))
                self.cell = None
            elif tag == "table":
                if self.table and self.table not in self.tables:
                    self.tables.append(self.table)
                self.table = self.cell = None


def split_names(value):
    return list(dict.fromkeys(item.strip() for item in value.split(",") if item.strip()))


def hxd_table(page, url, state, currency):
    """Use the finish-specific rows, never count the summary's run prices a second time."""
    method = {"name": "Apparel HXD", "sourceUrl": url, "setup": [], "run": []}

    def rate(name, kind, code_text, amount, **extra):
        code = re.fullmatch(r"Coded\s*\[([A-Z])\]", code_text, re.I)
        if amount.upper() == "FREE":
            price = 0
        elif re.fullmatch(r"\$\d+(?:\.\d{1,4})?", amount):
            price = float(amount[1:])
        else:
            page.gaps.add("hxd_amount")
            return
        row = dict(name=name, type=kind, price=price, price_basis="list", sourceUrl=url,
                   capture_login_state=state, **extra)
        if code:
            row["code"] = code[1].upper()
        if currency == "USD":
            row["currency"] = currency
        if not code or currency != "USD":
            row["needs_review"] = True
            page.gaps.add("hxd_price_basis")
        if row not in method[kind]:
            method[kind].append(row)

    for header, *rows in page.tables:
        if header == ["Apparel HXD"]:
            for row in rows:
                if len(row) == 3 and row[0] == "HXD Setup Charge":
                    rate(row[0], "setup", row[1], row[2])
                elif len(row) == 3 and row[0] == "Dimensioning fee":
                    method["notes"] = "Dimensioning fee " + row[2] + " " + row[1]
        elif len(header) == 4 and "First Location Starting at" in header[2] and \
                "Additional Location" in header[3] and "Starting at" in header[3]:
            for row in rows:
                if len(row) == 4 and row[0].startswith("HXD "):
                    for location, amount in zip(("first", "additional"), row[2:]):
                        rate(f"{row[0]} {location} location starting at", "run", row[1], amount,
                             starting_at=True, location=location, per="Per piece per location")
    if method["setup"] or method["run"]:
        page.page["methods"] = [method]
    if len(method["setup"]) != 1 or not method["run"]:
        page.gaps.add("hxd_tables")


def capture(html, url, product, state):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in ("pcna.com", "www.pcna.com") \
            or parsed.username is not None or parsed.port not in (None, 443) or parsed.query or parsed.fragment \
            or not parsed.path.startswith("/en-us/product/") or not re.fullmatch(r"[A-Z0-9._-]{1,64}", product):
        raise ValueError
    page = Page(product)
    page.feed(html)
    page.close()
    if page.identities != {product} or not page.page.get("name"):
        raise ValueError
    if page.parts:
        page.page["parts"] = list(page.parts.values())
    site = {"capture_login_state": state, "product_id": product}
    for group in (PRICE, "decoration"):
        if "conflicting_" + group not in page.gaps:
            site.update(page.blocks.get(group, {}))
    if not any(name in site for name in LISTS):
        page.gaps.add("price_tables")
    if not site.get("Locations") or not site.get("Decorations"):
        page.gaps.add("decoration")
    names = page.page.get("available_methods", [])
    if not names:
        page.gaps.add("method_list")
    if "Apparel HXD" in names or any(t[0] == ["Apparel HXD"] for t in page.tables):
        hxd_table(page, url, state, site.get("CountryCode"))
    known = {row.get("decorationName") for row in site.get("Decorations", [])}
    if set(names) - known - {row["name"] for row in page.page.get("methods", [])}:
        page.gaps.add("missing_methods")
    if page.gaps:
        page.page["capture_gaps"] = sorted(page.gaps)
    return {"supplier": "PCNA", "product_id": product, "url": url, "website": page.page, "site_json": site}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--url", required=True)
    cli.add_argument("--product-id", required=True)
    cli.add_argument("--login-state", choices=("LOGGED_OUT", "LOGGED_IN", "UNKNOWN"), default="UNKNOWN")
    args = cli.parse_args()
    try:
        raw = sys.stdin.buffer.read(8_000_001)
        if len(raw) > 8_000_000:
            raise ValueError
        result = capture(raw.decode("utf-8-sig"), args.url, args.product_id.upper(), args.login_state)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")))
    except (TypeError, ValueError, RecursionError):
        sys.exit("Could not verify this PCNA US product page. Check the canonical URL, style and HTML.")
