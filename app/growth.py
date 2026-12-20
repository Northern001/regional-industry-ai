"""Static-site inquiry intake and a small traceable CRM funnel."""
import copy
from .errors import DomainError

CRM_NEXT = {"new": "contacted", "contacted": "qualified", "qualified": "proposal", "proposal": "closed"}


class CRMService:
    def __init__(self):
        self.inquiries = {}
        self._sequence = 0

    def create_inquiry(self, payload):
        message = str(payload.get("message", "")).strip()
        locale = payload.get("locale", "en")
        if not message:
            raise DomainError("message is required", 422)
        if locale not in {"en", "zh-CN", "es"}:
            raise DomainError("locale must be en, zh-CN, or es", 422)
        self._sequence += 1
        inquiry_id = f"INQ-{self._sequence:04d}"
        inquiry = {
            "id": inquiry_id, "locale": locale, "product": payload.get("product", "synthetic craft"),
            # A role alias is enough for the demo; no real contact data is collected.
            "contact_alias": payload.get("contact_alias", "Synthetic Visitor"),
            "message": message, "status": "new", "synthetic": True,
            "history": [{"from": None, "to": "new", "note": "Static multilingual site inquiry"}],
        }
        self.inquiries[inquiry_id] = inquiry
        return copy.deepcopy(inquiry)

    def advance(self, inquiry_id):
        if inquiry_id not in self.inquiries:
            raise DomainError("inquiry not found", 404)
        inquiry = self.inquiries[inquiry_id]
        destination = CRM_NEXT.get(inquiry["status"])
        if not destination:
            raise DomainError("inquiry is already closed", 409)
        previous = inquiry["status"]
        inquiry["status"] = destination
        inquiry["history"].append({"from": previous, "to": destination, "note": "CRM follow-up accepted"})
        return copy.deepcopy(inquiry)
