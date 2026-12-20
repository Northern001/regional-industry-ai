"""C2M state machine, traceable subrecords, refunds, disputes, and cent ledger."""
import copy
from decimal import Decimal, ROUND_HALF_UP

from .errors import DomainError

STATES = ["ORDER_PLACED", "CRAFT_WORK_ORDER", "DISPATCHED", "QUALITY_CONTROL", "SHIPPED", "REVENUE_SHARED"]
NEXT = dict(zip(STATES, STATES[1:]))
SHARE_BASIS_POINTS = {"artisan": 5500, "platform": 1500, "ip_licensor": 1000, "enterprise_service": 2000}
SALE_MODES = {
    "co_design": "Customer and studio iterate on a synthetic design brief.",
    "limited_edition": "A numbered edition with a persistent collection archive.",
    "licensed_collection": "An original-IP licensed derivative with quality review.",
}


def calculate_shares(total_cents, basis_points=None):
    if not isinstance(total_cents, int) or total_cents < 0:
        raise DomainError("total_cents must be a non-negative integer", 422)
    rates = basis_points or SHARE_BASIS_POINTS
    if sum(rates.values()) != 10000:
        raise DomainError("share basis points must total 10000", 500)
    # Largest remainder method: deterministic, exact, and never loses a cent.
    raw = {key: Decimal(total_cents * points) / Decimal(10000) for key, points in rates.items()}
    result = {key: int(value) for key, value in raw.items()}
    remainder = total_cents - sum(result.values())
    order = sorted(rates, key=lambda key: (-(raw[key] - result[key]), key))
    for key in order[:remainder]:
        result[key] += 1
    return result


class OrderService:
    def __init__(self):
        self.orders = {}
        self._sequence = 0

    def create(self, payload):
        mode = payload.get("sale_mode", "limited_edition")
        if mode not in SALE_MODES:
            raise DomainError("unknown sale_mode", 422)
        design_id = str(payload.get("design_id", "")).strip()
        if not design_id:
            raise DomainError("design_id is required", 422)
        try:
            quantity = int(payload.get("quantity", 1))
            unit_price_cents = int(payload.get("unit_price_cents", 12800))
        except (TypeError, ValueError):
            raise DomainError("quantity and unit_price_cents must be integers", 422)
        if quantity < 1 or quantity > 99 or unit_price_cents < 1:
            raise DomainError("quantity must be 1..99 and price positive", 422)
        self._sequence += 1
        order_id = f"ORD-{self._sequence:04d}"
        total = quantity * unit_price_cents
        archive = None
        if mode == "limited_edition":
            archive = {
                "collection_id": f"COL-{order_id}", "edition_number": quantity,
                "edition_size": 99, "provenance": "Synthetic demo archive; original concept only.",
                "design_id": design_id,
            }
        order = {
            "id": order_id, "design_id": design_id, "industry": payload.get("industry", "jewelry"),
            "customer_alias": payload.get("customer_alias", "Synthetic Buyer"),
            "synthetic": True, "sale_mode": mode, "quantity": quantity,
            "unit_price_cents": unit_price_cents, "total_cents": total,
            "currency": "CNY", "status": "ORDER_PLACED", "collection_archive": archive,
            "history": [{"from": None, "to": "ORDER_PLACED", "note": "Pre-sale payment recorded"}],
            "work_order": None, "dispatch": None, "quality_control": None,
            "shipment": None, "dispute": None,
            "ledger": [{"entry": "customer_payment", "amount_cents": total, "status": "ORDER_PLACED"}],
        }
        self.orders[order_id] = order
        return copy.deepcopy(order)

    def get(self, order_id):
        if order_id not in self.orders:
            raise DomainError("order not found", 404)
        return copy.deepcopy(self.orders[order_id])

    def _mutable(self, order_id):
        self.get(order_id)
        return self.orders[order_id]

    def _move(self, order, destination, note):
        previous = order["status"]
        order["status"] = destination
        order["history"].append({"from": previous, "to": destination, "note": note})

    def transition(self, order_id, destination):
        order = self._mutable(order_id)
        expected = NEXT.get(order["status"])
        if destination != expected:
            raise DomainError(f"invalid transition {order['status']} -> {destination}; expected {expected}", 409)
        self._move(order, destination, "Deterministic stage acceptance")
        if destination == "CRAFT_WORK_ORDER":
            order["work_order"] = {"id": f"WO-{order_id}", "routing": ["material_issue", "craft", "self_check"], "synthetic": True}
        elif destination == "DISPATCHED":
            order["dispatch"] = {"id": f"DSP-{order_id}", "cell": "SYN-CELL-01", "capacity_reserved": order["quantity"]}
        elif destination == "QUALITY_CONTROL":
            order["quality_control"] = {"id": f"QC-{order_id}", "result": "pass", "checks": ["dimensions", "surface", "edition_mark"]}
        elif destination == "SHIPPED":
            order["shipment"] = {"id": f"SHP-{order_id}", "carrier": "SYNTHETIC-CARRIER", "tracking": f"DEMO-{order_id}"}
        elif destination == "REVENUE_SHARED":
            for role, amount in calculate_shares(order["total_cents"]).items():
                order["ledger"].append({"entry": f"revenue_share:{role}", "amount_cents": amount, "status": destination})
        return copy.deepcopy(order)

    def refund(self, order_id, reason="customer refund"):
        order = self._mutable(order_id)
        if order["status"] not in {"ORDER_PLACED", "CRAFT_WORK_ORDER", "DISPATCHED", "QUALITY_CONTROL", "SHIPPED", "DISPUTED"}:
            raise DomainError(f"cannot refund from {order['status']}", 409)
        self._move(order, "REFUNDED", reason)
        order["ledger"].append({"entry": "refund", "amount_cents": -order["total_cents"], "status": "REFUNDED"})
        return copy.deepcopy(order)

    def dispute(self, order_id, reason):
        order = self._mutable(order_id)
        if order["status"] not in {"DISPATCHED", "QUALITY_CONTROL", "SHIPPED"}:
            raise DomainError(f"cannot dispute from {order['status']}", 409)
        order["dispute"] = {"reason": reason, "status": "open"}
        self._move(order, "DISPUTED", reason)
        return copy.deepcopy(order)

    def resolve_dispute(self, order_id, resolution, note):
        order = self._mutable(order_id)
        if order["status"] != "DISPUTED":
            raise DomainError("order is not disputed", 409)
        if resolution not in {"refund", "quality_control"}:
            raise DomainError("resolution must be refund or quality_control", 422)
        order["dispute"].update({"status": "resolved", "resolution": resolution, "note": note})
        if resolution == "refund":
            return self.refund(order_id, note)
        self._move(order, "QUALITY_CONTROL", note)
        order["quality_control"] = {"id": f"QC-R-{order_id}", "result": "pass", "checks": ["reinspection"]}
        return copy.deepcopy(order)
