"""Customer phrasing regressions. All provider fixtures stay in memory."""

import io
import json
import os
import unittest
from unittest.mock import patch

from domain import empty_brief
import language


class PurchaseLanguageTests(unittest.TestCase):
    def setUp(self):
        local = patch.dict(os.environ, SALES_LANGUAGE_MODE="local")
        local.start()
        self.addCleanup(local.stop)
        self.brief = {**empty_brief(), "quantity": 4, "total_paise": 24000000}
        self.products = [{"sku": "L-102", "name": "Carry 14"}, {"sku": "L-101", "name": "Ledger 16"}]

    def turn(self, words):
        return language.interpret(words, self.brief, self.products, None)

    def test_specification_corrections_never_replace_order_quantity(self):
        for sentence, expected in [
            ("Actually 512 GB SSD and 16 GB RAM", {"ssd_gb": 512, "ram_gb": 16}),
            ("Make it 16 GB RAM", {"ram_gb": 16}),
            ("Actually two kilograms maximum", {"weight_g": 2000}),
            ("Actually, five.", {"quantity": 5}),
        ]:
            with self.subTest(sentence=sentence):
                patch_values = self.turn(sentence)["patch"]
                for key, value in expected.items():
                    self.assertEqual(patch_values.get(key), value)
                if "quantity" not in expected:
                    self.assertNotIn("quantity", patch_values)

    def test_logically_inclusive_bounds_and_wrong_direction(self):
        for text in ["No more than 1.5 kg and no less than 16 GB RAM",
                     "At most 1.5 kg and at least 16 GB RAM"]:
            edit = self.turn(text)["patch"]
            self.assertEqual((edit["weight_g"], edit["ram_gb"]), (1500, 16))
            self.assertFalse(edit["weight_strict"] or edit["ram_strict"])
        for text in ["at most 16 GB RAM", "maximum 512 GB SSD", "minimum 2 kg"]:
            with self.subTest(text=text):
                self.assertEqual(self.turn(text)["intent"], "other")
        self.assertFalse(self.turn("We cannot go above INR 220000 total")["patch"]["total_strict"])

    def test_paired_preferences_and_mixed_mandatory_requirement(self):
        soft = self.turn("I prefer 16 GB RAM and 512 GB SSD.")["patch"]
        self.assertEqual([p["field"] for p in soft["preferences"]], ["ram_gb", "ssd_gb"])
        self.assertNotIn("ssd_gb", soft)
        mixed = self.turn("Prefer 16 GB RAM but require 512 GB SSD.")["patch"]
        self.assertEqual([p["field"] for p in mixed["preferences"]], ["ram_gb"])
        self.assertEqual(mixed["ssd_gb"], 512)
        tiers = self.turn("We need at least 16 GB RAM, preferably 32 GB RAM.")["patch"]
        self.assertEqual(tiers["ram_gb"], 16)
        self.assertEqual(tiers["preferences"][0]["value"], 32)

    def test_ambiguous_limits_and_selections_need_clarification(self):
        for words in ["Two laptops or three", "Two or three laptops",
                      "At least 32 GB RAM or 16 GB RAM",
                      "The budget is flexible, up to INR 120000 total"]:
            with self.subTest(words=words):
                self.assertEqual(self.turn(words)["patch"], {})
                self.assertEqual(self.turn(words)["intent"], "other")
        self.assertIsNone(self.turn("Pick Carry 14 or Ledger 16.")["reference"])

    def test_multifield_removal_and_unsupported_operating_system(self):
        self.brief.update(weight_g=1450, ram_gb=16)
        edit = self.turn("Drop the weight requirement and set RAM to 32 GB.")["patch"]
        self.assertIsNone(edit["weight_g"])
        self.assertEqual(edit["ram_gb"], 32)
        edit = self.turn("We need five laptops with 16 GB RAM and Windows 11 Pro.")["patch"]
        self.assertEqual(edit["quantity"], 5)
        self.assertIn("Windows 11 Pro", edit["unsupported"])

    def test_south_asian_currency_and_exact_fraction_precision(self):
        for text, expected in [("maximum INR 1.25 crore total", 1250000000),
                               ("INR 2.5 million total", 250000000),
                               ("strictly under INR 2,19,999.99 total", 21999999)]:
            with self.subTest(text=text):
                self.assertEqual(self.turn(text)["patch"]["total_paise"], expected)
        self.assertEqual(self.turn("INR 1.00000000000000000000000000001 total")["patch"], {})

    def test_malformed_provider_parts_fall_back_and_leave_requirements_intact(self):
        broken = {"candidates": [{"content": {"parts": ["invalid"]}}]}
        def fake_server(*args, **kwargs):
            return io.BytesIO(json.dumps(broken).encode())
        with patch.dict(os.environ, SALES_LANGUAGE_MODE="auto", GEMINI_API_KEY="fixture"), \
                patch("language.urllib.request.urlopen", side_effect=fake_server) as call:
            outcome = self.turn("Make that five.")
        self.assertEqual(call.call_count, 2)
        self.assertEqual(outcome["patch"], {"quantity": 5})
        self.assertIn("unavailable", outcome["mode"])

    def test_negated_selection_does_not_accept_provider_overrides(self):
        with patch.dict(os.environ, SALES_LANGUAGE_MODE="auto", GEMINI_API_KEY="fixture"), \
                patch("language._request_model") as fake:
            for sentence in ["Don't select Carry 14.", "Do not remove my budget cap."]:
                result = self.turn(sentence)
                self.assertEqual((result["intent"], result["patch"], result["reference"]), ("other", {}, None))
            fake.assert_not_called()
