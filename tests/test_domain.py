import copy
import json
import unittest
from pathlib import Path

from domain import brief_summary, empty_brief, evaluate, money, question, validate_brief, validate_catalog


DATA = Path(__file__).resolve().parents[1] / "data" / "catalog.json"
PRODUCTS = validate_catalog(json.loads(DATA.read_text(encoding="utf-8")))


def order(**changes):
    return validate_brief({
        "quantity": 4, "team": "Accounts", "ram_gb": 16, "ssd_gb": 512,
        "total_paise": 24_000_000,
        "preferences": [{"field": "weight_g", "mode": "at_most", "value": 1500}],
        **changes,
    })


def skus(result):
    return [entry["product"]["sku"] for entry in result["eligible"]]


class BriefTests(unittest.TestCase):
    def test_each_brief_has_its_own_preferences(self):
        first = empty_brief()
        first["preferences"].append({"field": "weight_g", "mode": "min"})
        self.assertEqual([], empty_brief()["preferences"])
        normalized = validate_brief(first)
        normalized["preferences"][0]["mode"] = "max"
        self.assertEqual("min", first["preferences"][0]["mode"])

    def test_ambiguity_is_a_question_not_a_default(self):
        brief = order(total_paise=None, pending_paise=24_000_000)
        self.assertIn("whole order or to each laptop", question(brief))
        self.assertEqual([], evaluate(brief, PRODUCTS)["eligible"])
        self.assertIn("confirm", " ".join(brief_summary(brief)))
        self.assertIsNone(question(order()))

    def test_discovery_and_unknown_mandatory_need(self):
        self.assertIn("How many", question(empty_brief()))
        self.assertIn("budget", question({"quantity": 4}))
        self.assertIn("travel", question({"quantity": 4, "flexible": True, "purpose": "Travel"}))
        unknown = order(unsupported="verified battery life of 12 hours")
        self.assertIn("battery", question(unknown))
        self.assertEqual(0, evaluate(unknown, PRODUCTS)["eligible_count"])

    def test_invalid_quantity_budget_and_preferences(self):
        invalid = [
            {"quantity": value} for value in [0, -1, 2.5, "2", True, 2**63]
        ] + [
            {"total_paise": -1}, {"total_paise": 4.5}, {"total_strict": 1},
            {"unknown": True}, {"preferences": "light"},
            {"preferences": [{"field": "battery", "mode": "min"}]},
            {"preferences": [{"field": "weight_g", "mode": "under"}]},
            {"preferences": [{"field": "ram_gb", "mode": "max", "value": 8}]},
            {"preferences": [{"field": [], "mode": []}]},
            {"flexible": True, "unit_paise": 1_000_000},
        ]
        for raw in invalid:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                validate_brief(raw)

    def test_summary_retains_comparators_and_priority(self):
        brief = order(ram_strict=True, weight_g=1500, weight_strict=True)
        summary = " ".join(brief_summary(brief))
        for text in ["Accounts", "4 laptops", "> 16 GB", "< 1,500 g", "≤ ₹240,000", "Preferred"]:
            self.assertIn(text, summary)

    def test_money_uses_no_rounding(self):
        for value, text in [(0, "₹0"), (1, "₹0.01"), (110, "₹1.10"), (24_000_000, "₹240,000")]:
            with self.subTest(value=value):
                self.assertEqual(text, money(value))


class CatalogTests(unittest.TestCase):
    def test_seed_matches_the_six_fixture_rows(self):
        self.assertEqual([f"L-{n}" for n in range(101, 107)], [p["sku"] for p in PRODUCTS])
        self.assertEqual([8, 4, 3, 12, 0, 6], [p["stock"] for p in PRODUCTS])

    def test_invalid_catalog_reports_row_and_field(self):
        for field, value in [("price_paise", 0), ("stock", -1), ("stock", True),
                             ("weight_g", "thin"), ("ram_gb", -2), ("sku", ""), ("version", 0)]:
            with self.subTest(field=field):
                bad = [PRODUCTS[0], {**PRODUCTS[1], field: value}]
                with self.assertRaisesRegex(ValueError, f"row 2.*{field}"):
                    validate_catalog(bad)
        with self.assertRaisesRegex(ValueError, "row 2.*duplicate SKU"):
            validate_catalog([PRODUCTS[0], {**PRODUCTS[0], "sku": PRODUCTS[0]["sku"].lower()}])
        bad = dict(PRODUCTS[0])
        del bad["stock"]
        with self.assertRaisesRegex(ValueError, "row 1.*missing stock"):
            validate_catalog([bad])
        with self.assertRaisesRegex(ValueError, "row 1.*stock.*price_paise"):
            validate_catalog([{**PRODUCTS[0], "price_paise": 2**53 - 1, "stock": 2}])


class MatchingTests(unittest.TestCase):
    def test_worked_shortlist_totals_and_reasons(self):
        result = evaluate(order(), PRODUCTS)
        self.assertEqual(["L-102", "L-101"], skus(result))
        self.assertEqual([23_400_000, 20_800_000], [m["total_paise"] for m in result["eligible"]])
        self.assertEqual(2, result["eligible_count"])
        self.assertIn("₹26,000 less", " ".join(result["eligible"][1]["reasons"]))
        exclusions = {m["product"]["sku"]: " ".join(m["reasons"]) for m in result["excluded"]}
        self.assertIn("₹4,000 over", exclusions["L-106"])
        self.assertIn("₹244,000", exclusions["L-106"])
        self.assertIn("3 in stock", exclusions["L-103"])
        self.assertIn("₹288,000", exclusions["L-103"])
        self.assertIn("0 in stock", exclusions["L-105"])
        self.assertIn("RAM", exclusions["L-104"])
        self.assertIn("SSD", exclusions["L-104"])
        self.assertEqual([], result["alternatives"])

    def test_total_budget_boundaries(self):
        self.assertIn("L-102", skus(evaluate(order(total_paise=23_400_000), PRODUCTS)))
        self.assertNotIn("L-102", skus(evaluate(order(total_paise=23_399_999), PRODUCTS)))
        self.assertNotIn("L-102", skus(evaluate(order(total_paise=23_400_000, total_strict=True), PRODUCTS)))

    def test_per_unit_and_dual_caps(self):
        self.assertEqual(["L-102", "L-101"], skus(evaluate(order(unit_paise=6_000_000, total_paise=None), PRODUCTS)))
        self.assertEqual(["L-101"], skus(evaluate(order(unit_paise=6_000_000, total_paise=21_000_000), PRODUCTS)))

    def test_strict_hardware_boundaries_and_unknown_attributes(self):
        self.assertEqual(["L-102"], skus(evaluate(order(weight_g=1360), PRODUCTS)))
        self.assertEqual([], skus(evaluate(order(weight_g=1360, weight_strict=True), PRODUCTS)))
        for field, strict in [("ram_gb", "ram_strict"), ("ssd_gb", "ssd_strict")]:
            with self.subTest(field=field):
                self.assertEqual([], skus(evaluate(order(**{strict: True}), PRODUCTS[:2])))
                missing = validate_catalog([{**PRODUCTS[1], field: None}])
                result = evaluate(order(), missing)
                self.assertEqual([], skus(result))
                self.assertIn("unknown", " ".join(result["excluded"][0]["reasons"]))

    def test_directions_and_ranked_thresholds(self):
        cheapest = {"field": "price_paise", "mode": "min", "value": None}
        lightest = {"field": "weight_g", "mode": "min", "value": None}
        common = {"quantity": 4, "total_paise": 24_000_000}
        self.assertEqual("L-102", skus(evaluate({**common, "preferences": [lightest, cheapest]}, PRODUCTS))[0])
        self.assertEqual("L-104", skus(evaluate({**common, "preferences": [cheapest, lightest]}, PRODUCTS))[0])
        for mode, threshold, expected in [
            ("at_most", 1360, "L-102"), ("under", 1360, "L-101"),
            ("at_least", 1680, "L-101"), ("over", 1360, "L-101"),
        ]:
            with self.subTest(mode=mode):
                pref = [{"field": "weight_g", "mode": mode, "value": threshold}]
                self.assertEqual(expected, skus(evaluate(order(preferences=pref), PRODUCTS))[0])

    def test_unknown_preference_ranks_last_and_sku_breaks_ties(self):
        a, b = ({**PRODUCTS[1], "sku": sku} for sku in ["A", "B"])
        c = {**a, "sku": "C", "weight_g": None, "price_paise": 100}
        self.assertEqual(["A", "B", "C"], skus(evaluate(order(), [c, b, a])))

    def test_unattainable_specs_have_no_budget_or_quantity_option(self):
        result = evaluate(order(ram_gb=64, total_paise=None, flexible=True), PRODUCTS)
        self.assertEqual([], result["eligible"])
        self.assertEqual([], result["alternatives"])
        self.assertEqual(6, len(result["excluded"]))

    def test_five_units_counteroffers_validate_and_do_not_mutate(self):
        brief = order(quantity=5)
        old = copy.deepcopy(brief)
        result = evaluate(brief, PRODUCTS)
        self.assertEqual(old, brief)
        self.assertEqual([], skus(result))
        self.assertEqual([{"total_paise": 26_000_000}, {"quantity": 4}],
                         [a["patch"] for a in result["alternatives"]])
        self.assertIn("₹20,000", result["alternatives"][0]["label"])
        self.assertEqual(["L-101"], skus(evaluate({**brief, "total_paise": 26_000_000}, PRODUCTS)))
        for alternative in result["alternatives"]:
            self.assertTrue(evaluate({**brief, **alternative["patch"]}, PRODUCTS)["eligible"])

    def test_strict_counteroffers_change_by_one_paise_where_necessary(self):
        brief = order(total_paise=20_800_000, total_strict=True)
        options = evaluate(brief, PRODUCTS)["alternatives"]
        self.assertEqual([{"total_paise": 20_800_001}, {"quantity": 3}], [o["patch"] for o in options])
        strict_unit = order(unit_paise=5_200_000, unit_strict=True, total_paise=None)
        options = evaluate(strict_unit, PRODUCTS)["alternatives"]
        self.assertEqual([{"unit_paise": 5_200_001}], [o["patch"] for o in options])

    def test_single_change_cannot_relax_two_caps(self):
        too_low = order(unit_paise=100, total_paise=200)
        self.assertEqual([], evaluate(too_low, PRODUCTS)["alternatives"])
        empty_stock = [{**p, "stock": 0} for p in PRODUCTS]
        self.assertEqual([], evaluate(order(), empty_stock)["alternatives"])


if __name__ == "__main__":
    unittest.main()
