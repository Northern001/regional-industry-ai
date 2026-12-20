import unittest

from app.api import Application
from app.authorization import AssetLibrary
from app.errors import DomainError
from app.orders import calculate_shares


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.library = AssetLibrary()
        self.valid = {"title":"Synthetic asset","text":"original tidal brass arcs","tags":["tidal"],"authorization_source":"Original synthetic demo","usage_scope":"Internal demo only"}

    def test_valid_asset_and_reproducible_search(self):
        self.library.add(self.valid)
        first = self.library.search("tidal brass", ["tidal"])
        second = self.library.search("tidal brass", ["tidal"])
        self.assertEqual(first, second)
        self.assertEqual(first[0]["score"], 7)
        self.assertEqual(first[0]["asset"]["authorization_source"], "Original synthetic demo")

    def test_missing_authorization_source_rejected(self):
        del self.valid["authorization_source"]
        with self.assertRaisesRegex(DomainError, "authorization_source"):
            self.library.add(self.valid)

    def test_missing_usage_scope_rejected(self):
        del self.valid["usage_scope"]
        with self.assertRaisesRegex(DomainError, "usage_scope"):
            self.library.add(self.valid)

    def test_api_returns_422_for_missing_rights(self):
        status, body = Application().handle("POST", "/api/assets", {"title":"x","text":"y"})
        self.assertEqual(status, 422)
        self.assertIn("authorization_source", body["error"])

    def test_tag_modality_and_industry_filter(self):
        self.library.add({**self.valid,"modality":"tag_set","industry":"jewelry"})
        self.assertEqual(len(self.library.search(tags=["tidal"],industry="jewelry")),1)
        self.assertEqual(self.library.search(tags=["absent"],industry="jewelry"),[])


class CreativeTests(unittest.TestCase):
    def test_deterministic_concept_series_material_and_modes(self):
        app = Application()
        payload = {"prompt":"Tidal dialogue","style":"minimal geometry","palette":"indigo / brass","reference_asset_id":"AST-001"}
        first = app.handle("POST","/api/creative/generate",payload)
        second = app.handle("POST","/api/creative/generate",payload)
        self.assertEqual(first,second)
        data=first[1]
        self.assertEqual(len(data["series_extensions"]),2)
        self.assertEqual(len(data["material_preview"]),2)
        self.assertEqual(set(data["transaction_modes"]),{"co_design","limited_edition","licensed_collection"})
        self.assertFalse(data["commercial_model_called"])

    def test_reference_must_exist(self):
        status,_=Application().handle("POST","/api/creative/generate",{"prompt":"x","reference_asset_id":"missing"})
        self.assertEqual(status,404)


class ShareTests(unittest.TestCase):
    def test_standard_shares(self):
        self.assertEqual(calculate_shares(10000),{"artisan":5500,"platform":1500,"ip_licensor":1000,"enterprise_service":2000})

    def test_rounding_preserves_every_cent(self):
        shares=calculate_shares(101)
        self.assertEqual(sum(shares.values()),101)
        self.assertEqual(shares["artisan"],56)

    def test_every_small_amount_reconciles(self):
        for cents in range(250):
            self.assertEqual(sum(calculate_shares(cents).values()),cents)

    def test_invalid_rates_rejected(self):
        with self.assertRaises(DomainError):
            calculate_shares(100,{"a":1})


if __name__ == "__main__":
    unittest.main()
