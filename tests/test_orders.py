import unittest

from app.errors import DomainError
from app.orders import NEXT, OrderService, STATES


class OrderStateTests(unittest.TestCase):
    def setUp(self):
        self.service=OrderService()
        self.order=self.service.create({"design_id":"CON-TEST","sale_mode":"limited_edition","quantity":2,"unit_price_cents":101})

    def test_full_c2m_path_subrecords_and_ledger(self):
        order=self.order
        self.assertEqual(order["collection_archive"]["edition_number"],2)
        for destination in STATES[1:]:
            order=self.service.transition(order["id"],destination)
            self.assertEqual(order["status"],destination)
        self.assertIsNotNone(order["work_order"])
        self.assertIsNotNone(order["dispatch"])
        self.assertEqual(order["quality_control"]["result"],"pass")
        self.assertIsNotNone(order["shipment"])
        share_entries=[e for e in order["ledger"] if e["entry"].startswith("revenue_share:")]
        self.assertEqual(sum(e["amount_cents"] for e in share_entries),202)
        self.assertEqual(len(order["history"]),6)

    def test_skip_and_replay_rejected(self):
        with self.assertRaises(DomainError):
            self.service.transition(self.order["id"],"DISPATCHED")
        self.service.transition(self.order["id"],"CRAFT_WORK_ORDER")
        with self.assertRaises(DomainError):
            self.service.transition(self.order["id"],"CRAFT_WORK_ORDER")

    def test_refund_reverses_customer_payment(self):
        order=self.service.refund(self.order["id"],"synthetic cancellation")
        self.assertEqual(order["status"],"REFUNDED")
        self.assertEqual(sum(e["amount_cents"] for e in order["ledger"]),0)
        with self.assertRaises(DomainError):
            self.service.refund(order["id"])

    def test_dispute_to_reinspection_then_completion(self):
        oid=self.order["id"]
        self.service.transition(oid,"CRAFT_WORK_ORDER")
        self.service.transition(oid,"DISPATCHED")
        disputed=self.service.dispute(oid,"synthetic finish issue")
        self.assertEqual(disputed["dispute"]["status"],"open")
        reinspected=self.service.resolve_dispute(oid,"quality_control","synthetic reinspection")
        self.assertEqual(reinspected["status"],"QUALITY_CONTROL")
        self.assertEqual(reinspected["dispute"]["status"],"resolved")
        self.assertEqual(reinspected["quality_control"]["checks"],["reinspection"])
        self.service.transition(oid,"SHIPPED")
        self.assertEqual(self.service.transition(oid,"REVENUE_SHARED")["status"],"REVENUE_SHARED")

    def test_dispute_to_refund(self):
        oid=self.order["id"]
        self.service.transition(oid,"CRAFT_WORK_ORDER")
        self.service.transition(oid,"DISPATCHED")
        self.service.dispute(oid,"synthetic dispute")
        refunded=self.service.resolve_dispute(oid,"refund","synthetic accepted refund")
        self.assertEqual(refunded["status"],"REFUNDED")
        self.assertEqual(refunded["ledger"][-1]["amount_cents"],-202)

    def test_three_transaction_models(self):
        for mode in ("co_design","limited_edition","licensed_collection"):
            order=self.service.create({"design_id":"CON-X","sale_mode":mode})
            self.assertEqual(order["sale_mode"],mode)
            self.assertEqual(bool(order["collection_archive"]),mode=="limited_edition")

    def test_invalid_quantity_rejected(self):
        with self.assertRaises(DomainError):
            self.service.create({"design_id":"X","quantity":0})


if __name__=="__main__":
    unittest.main()
