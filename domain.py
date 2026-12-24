"""Pure catalog, purchasing-brief and pricing rules. All money is integer INR paise."""

from collections.abc import Mapping
from operator import ge, gt, le, lt


# A fixed schema makes the brief safe to merge with an interpreted turn or form edit.
SPEC_FIELDS = {
    "ram_gb": ("RAM", "ram_strict", "min"),
    "ssd_gb": ("SSD", "ssd_strict", "min"),
    "weight_g": ("weight", "weight_strict", "max"),
}
CAP_FIELDS = {
    "total_paise": ("order budget", "total_strict"),
    "unit_paise": ("per-laptop budget", "unit_strict"),
}
THRESHOLDS = {
    "at_most": (le, "≤"),
    "under": (lt, "<"),
    "at_least": (ge, "≥"),
    "over": (gt, ">"),
}
PREFERENCE_FIELDS = {"weight_g", "price_paise", "ram_gb", "ssd_gb"}
TEXT_FIELDS = ("team", "purpose", "unsupported")
MAX_INTEGER = (1 << 53) - 1  # Every value sent as a JSON number must round-trip in the browser.


def empty_brief():
    return {
        "quantity": None, "team": None, "purpose": None,
        "ram_gb": None, "ssd_gb": None, "weight_g": None,
        "total_paise": None, "unit_paise": None, "pending_paise": None,
        "ram_strict": False, "ssd_strict": False, "weight_strict": False,
        "total_strict": False, "unit_strict": False, "pending_strict": False,
        "flexible": False, "preferences": [], "unsupported": None,
    }


def _integer(value, label, minimum=0):
    if type(value) is not int or not minimum <= value <= MAX_INTEGER:
        qualifier = "positive" if minimum == 1 else "nonnegative"
        raise ValueError(f"{label} must be a {qualifier} whole number within the supported range.")


def _check_keys(data, allowed, label):
    if not isinstance(data, Mapping):
        raise ValueError(f"{label} must be an object.")
    unknown = set(data) - set(allowed)
    if unknown:
        raise ValueError(f"{label} has an unknown field: {', '.join(sorted(map(str, unknown)))}.")


def _preference(raw):
    _check_keys(raw, {"field", "mode", "value"}, "Preference")
    field, mode, value = raw.get("field"), raw.get("mode"), raw.get("value")
    if not isinstance(field, str) or field not in PREFERENCE_FIELDS:
        raise ValueError("Preference field must be RAM, SSD, weight or unit price.")
    if not isinstance(mode, str) or mode not in ("min", "max", *THRESHOLDS):
        raise ValueError("Preference mode must specify an ordering or a supported threshold.")
    if mode in THRESHOLDS:
        _integer(value, "Preference threshold")
    elif value is not None:
        raise ValueError("An ordering preference does not take a threshold.")
    return {"field": field, "mode": mode, "value": value}


def validate_brief(raw):
    """Return a new normalized brief. Missing fields are unknown, never inferred."""
    brief = empty_brief()
    _check_keys(raw, brief, "Buying brief")
    brief.update(raw)
    for field in ("quantity", *SPEC_FIELDS, *CAP_FIELDS, "pending_paise"):
        if brief[field] is not None:
            _integer(brief[field], field, minimum=1 if field == "quantity" or field in SPEC_FIELDS else 0)
    for field in ("flexible", "ram_strict", "ssd_strict", "weight_strict", "total_strict",
                  "unit_strict", "pending_strict"):
        if type(brief[field]) is not bool:
            raise ValueError(f"{field} must be true or false.")
    for field in TEXT_FIELDS:
        value = brief[field]
        if value is not None:
            if not isinstance(value, str):
                raise ValueError(f"{field} must be text.")
            brief[field] = value.strip() or None
    if not isinstance(brief["preferences"], list):
        raise ValueError("Preferences must be a list in priority order.")
    brief["preferences"] = [_preference(item) for item in brief["preferences"]]
    if brief["flexible"] and any(brief[key] is not None for key in (*CAP_FIELDS, "pending_paise")):
        raise ValueError("Choose a flexible budget or specify budget limits.")
    for field, flag in (("ram_gb", "ram_strict"), ("ssd_gb", "ssd_strict"),
                        ("weight_g", "weight_strict"), ("total_paise", "total_strict"),
                        ("unit_paise", "unit_strict"), ("pending_paise", "pending_strict")):
        if brief[field] is None:
            brief[flag] = False
    return brief


def validate_catalog(rows):
    """Validate the entire batch before returning rows. Unknown specs may be null."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("Catalog must be a nonempty list of products.")
    fields = {"sku", "name", "stock", "price_paise", "version", *SPEC_FIELDS}
    seen = set()
    catalog = []
    for index, row in enumerate(rows, start=1):
        label = f"Catalog row {index}"
        _check_keys(row, fields, label)
        missing = fields - row.keys()
        if missing:
            raise ValueError(f"{label} is missing {', '.join(sorted(missing))}.")
        product = dict(row)
        for field in ("sku", "name"):
            if not isinstance(product[field], str) or not product[field].strip():
                raise ValueError(f"{label} {field} must be nonempty text.")
            product[field] = product[field].strip()
        sku = product["sku"]
        if sku.casefold() in seen:
            raise ValueError(f"{label} has duplicate SKU {sku}.")
        seen.add(sku.casefold())
        for field in ("stock", "price_paise", "version", *SPEC_FIELDS):
            if field in SPEC_FIELDS and product[field] is None:
                continue
            _integer(product[field], f"{label} ({sku}) {field}", minimum=0 if field == "stock" else 1)
        if product["stock"] * product["price_paise"] > MAX_INTEGER:
            raise ValueError(f"{label} ({sku}) stock × price_paise exceeds the exact quote range.")
        catalog.append(product)
    return catalog


def money(paise):
    sign = "−" if paise < 0 else ""
    rupees, remainder = divmod(abs(paise), 100)
    decimals = f".{remainder:02d}" if remainder else ""
    return f"{sign}₹{rupees:,}{decimals}"


def _value(field, number):
    if field == "price_paise":
        return money(number)
    return f"{number:,} {'g' if field == 'weight_g' else 'GB'}"


def _field_name(field):
    return "unit price" if field == "price_paise" else SPEC_FIELDS[field][0]


def _preference_text(preference):
    field, mode = preference["field"], preference["mode"]
    if mode == "min":
        return {"weight_g": "lightest laptop", "price_paise": "lowest price",
                "ram_gb": "least RAM", "ssd_gb": "least SSD capacity"}[field]
    if mode == "max":
        return {"weight_g": "heaviest laptop", "price_paise": "highest price",
                "ram_gb": "most RAM", "ssd_gb": "most SSD capacity"}[field]
    return f"{_field_name(field)} {THRESHOLDS[mode][1]} {_value(field, preference['value'])}"


def _spec_limit(brief, field):
    name, flag, direction = SPEC_FIELDS[field]
    if direction == "min":
        op = "over" if brief[flag] else "at_least"
    else:
        op = "under" if brief[flag] else "at_most"
    return op, f"{name} {THRESHOLDS[op][1]} {_value(field, brief[field])}"


def brief_summary(brief):
    brief = validate_brief(brief)
    items = []
    if brief["team"]:
        items.append(f"Prepared for {brief['team']}")
    if brief["purpose"]:
        items.append(f"Intended use: {brief['purpose']}")
    if brief["quantity"] is not None:
        items.append(f"{brief['quantity']:,} laptop{'s' if brief['quantity'] != 1 else ''}")
    if brief["flexible"]:
        items.append("Flexible budget")
    for field, (label, strict) in CAP_FIELDS.items():
        if brief[field] is not None:
            items.append(f"{label.capitalize()} {'<' if brief[strict] else '≤'} {money(brief[field])}")
    if brief["pending_paise"] is not None:
        items.append(f"Budget {'<' if brief['pending_strict'] else '≤'} {money(brief['pending_paise'])} (basis to confirm)")
    for field in SPEC_FIELDS:
        if brief[field] is not None:
            items.append(f"Required: {_spec_limit(brief, field)[1]}")
    for preference in brief["preferences"]:
        items.append(f"Preferred: {_preference_text(preference)}")
    if brief["unsupported"]:
        items.append(f"Unverified requirement: {brief['unsupported']}")
    return items


def question(brief):
    return _pending_question(validate_brief(brief))


def _pending_question(brief):
    if brief["unsupported"]:
        return (f"The catalog cannot verify “{brief['unsupported']}”. "
                "Which listed hardware requirement can replace it, or would you like to remove it?")
    if brief["quantity"] is None:
        return "How many laptops do you need?"
    if brief["pending_paise"] is not None:
        return f"Does the {money(brief['pending_paise'])} budget apply to the whole order or to each laptop?"
    if not brief["flexible"] and all(brief[field] is None for field in CAP_FIELDS):
        return "What is your budget for the whole order or each laptop, or is your budget flexible?"
    if not brief["preferences"] and all(brief[field] is None for field in SPEC_FIELDS):
        if "travel" in (brief["purpose"] or "").lower():
            return "For travel, would you prefer the lightest available laptop or the lowest order total?"
        return "What should I prioritize: a lower price, a lighter laptop, or a specific RAM or SSD requirement?"
    return None


def _failures(brief, product):
    quantity = brief["quantity"]
    failures = []
    if product["stock"] < quantity:
        failures.append(f"Only {product['stock']:,} in stock for {quantity:,} requested.")
    for field, (name, _, _) in SPEC_FIELDS.items():
        if brief[field] is None:
            continue
        operator, limit = _spec_limit(brief, field)
        observed = product[field]
        if observed is None:
            failures.append(f"Catalog {name} is unknown. Required {limit}.")
        elif not THRESHOLDS[operator][0](observed, brief[field]):
            failures.append(f"Actual {name} is {_value(field, observed)}. Required {limit}.")
    for field, (label, strict) in CAP_FIELDS.items():
        cap = brief[field]
        if cap is None:
            continue
        amount = product["price_paise"] * (quantity if field == "total_paise" else 1)
        if amount > cap:
            failures.append(f"{money(amount)} is {money(amount - cap)} over the {label} of {money(cap)}.")
        elif amount == cap and brief[strict]:
            failures.append(f"{money(amount)} equals the {label}, which must be strictly under {money(cap)}.")
    return failures


def _rank_key(brief, product):
    keys = []
    for preference in brief["preferences"]:
        value = product[preference["field"]]
        mode = preference["mode"]
        if value is None:
            keys.append((1, 0))
        elif mode in THRESHOLDS:
            passes = THRESHOLDS[mode][0](value, preference["value"])
            keys.append((0, 0 if passes else 1))
        else:
            keys.append((0, value if mode == "min" else -value))
    return (*keys, product["price_paise"] * brief["quantity"], product["sku"])


def _fit(brief, product):
    facts = []
    required = [_spec_limit(brief, field)[1] for field in SPEC_FIELDS if brief[field] is not None]
    if required:
        facts.append(f"Meets required {' and '.join(required)}.")
    for preference in brief["preferences"]:
        field, mode = preference["field"], preference["mode"]
        observed = product[field]
        if observed is None:
            facts.append(f"The catalog does not list {_field_name(field)} for this preference.")
        elif mode in THRESHOLDS:
            passed = THRESHOLDS[mode][0](observed, preference["value"])
            limit = preference["value"]
            if passed:
                facts.append(f"Meets preferred {_preference_text(preference)} at {_value(field, observed)}.")
            elif observed == limit:
                facts.append(f"{_value(field, observed)} is at the boundary of your strict "
                             f"preference for {_preference_text(preference)}.")
            else:
                direction = "above" if observed > limit else "below"
                facts.append(f"{_field_name(field).capitalize()} is {_value(field, observed)}, "
                             f"{_value(field, abs(observed - limit))} {direction} your preferred "
                             f"{_value(field, limit)}.")
        else:
            facts.append(f"{_field_name(field).capitalize()} is {_value(field, observed)} "
                         f"for your preference of {_preference_text(preference)}.")
    if brief["total_paise"] is not None:
        left = brief["total_paise"] - product["price_paise"] * brief["quantity"]
        facts.append(f"{money(left)} remaining in the order budget.")
    return facts


def _alternatives(brief, products):
    """Test each proposed single-field relaxation against ALL constraints."""
    proposals = []
    quantity = brief["quantity"]
    for field, (label, strict) in CAP_FIELDS.items():
        cap = brief[field]
        if cap is None:
            continue
        candidates = []
        for product in products:
            amount = product["price_paise"] * (quantity if field == "total_paise" else 1)
            needed = amount + int(brief[strict])
            if needed <= cap or needed > MAX_INTEGER:
                continue
            changed = {**brief, field: needed}
            if not _failures(changed, product):
                candidates.append((needed, _rank_key(changed, product), product))
        if candidates:
            needed, _, product = min(candidates, key=lambda option: (option[0], option[1]))
            label_text = (f"Raise the {label} by {money(needed - cap)} to {money(needed)} "
                          f"for {quantity:,} × {product['name']}.")
            proposals.append({"label": label_text, "patch": {field: needed}})

    candidates = []
    for product in products:
        capacity = min(product["stock"], quantity - 1)
        if brief["total_paise"] is not None:
            spendable = brief["total_paise"] - int(brief["total_strict"])
            capacity = min(capacity, spendable // product["price_paise"])
        if capacity < 1:
            continue
        changed = {**brief, "quantity": capacity}
        if not _failures(changed, product):
            candidates.append((-capacity, _rank_key(changed, product), product))
    if candidates:
        neg_quantity, _, product = min(candidates, key=lambda option: (option[0], option[1]))
        reduced = -neg_quantity
        total = money(reduced * product["price_paise"])
        proposals.append({"label": f"Reduce from {quantity:,} to {reduced:,} laptops for "
                                   f"{reduced:,} × {product['name']} at {total}.",
                          "patch": {"quantity": reduced}})
    return proposals


def evaluate(brief, products):
    """Filter, order and explain all matches. The interface limits the visible shortlist."""
    brief = validate_brief(brief)
    result = {"eligible": [], "excluded": [], "alternatives": [], "eligible_count": 0}
    if _pending_question(brief):
        return result
    for product in products:
        reasons = _failures(brief, product)
        if reasons:
            result["excluded"].append({"product": product, "reasons": reasons})
        else:
            result["eligible"].append({"product": product,
                                       "total_paise": product["price_paise"] * brief["quantity"],
                                       "reasons": _fit(brief, product)})
    eligible = result["eligible"]
    eligible.sort(key=lambda entry: _rank_key(brief, entry["product"]))
    result["eligible_count"] = len(eligible)
    if not eligible:
        result["alternatives"] = _alternatives(brief, products)
    else:
        top = eligible[0]
        for entry in eligible[1:]:
            difference = entry["total_paise"] - top["total_paise"]
            if difference:
                direction = "less" if difference < 0 else "more"
                entry["reasons"].append(f"{money(abs(difference))} {direction} for the order "
                                        f"than {top['product']['name']}.")
    return result
