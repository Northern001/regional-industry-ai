"""Dependency-light application service and explicit HTTP route contract."""
import json
from pathlib import Path
import re

import yaml

from .authorization import AssetLibrary
from .creative import DeterministicCreativeAdapter
from .enterprise import EnterpriseService
from .errors import DomainError
from .growth import CRMService
from .manufacturing import ManufacturabilityService
from .orders import OrderService, SALE_MODES

ROOT = Path(__file__).resolve().parents[1]
ROUTES = [
    ("GET", "/api/health", "health"),
    ("GET", "/api/bootstrap", "bootstrap"),
    ("POST", "/api/creative/generate", "creative_generate"),
    ("GET", "/api/assets", "assets_list"),
    ("POST", "/api/assets", "assets_add"),
    ("GET", "/api/assets/search", "assets_search"),
    ("GET", "/api/manufacturability/concepts", "manufacturing_concepts"),
    ("POST", "/api/manufacturability/evaluate", "manufacturing_evaluate"),
    ("POST", "/api/manufacturability/review", "manufacturing_review"),
    ("GET", "/api/commerce/modes", "commerce_modes"),
    ("GET", "/api/orders", "orders_list"),
    ("POST", "/api/orders", "orders_create"),
    ("GET", "/api/orders/{order_id}", "orders_get"),
    ("POST", "/api/orders/{order_id}/transition", "orders_transition"),
    ("POST", "/api/orders/{order_id}/refund", "orders_refund"),
    ("POST", "/api/orders/{order_id}/dispute", "orders_dispute"),
    ("POST", "/api/orders/{order_id}/resolve", "orders_resolve"),
    ("GET", "/api/enterprise/{industry}/knowledge", "enterprise_knowledge"),
    ("POST", "/api/enterprise/{industry}/agent", "enterprise_agent"),
    ("POST", "/api/enterprise/{industry}/workflow", "enterprise_workflow"),
    ("POST", "/api/growth/inquiries", "growth_inquiry"),
    ("GET", "/api/crm/inquiries", "crm_list"),
    ("POST", "/api/crm/inquiries/{inquiry_id}/advance", "crm_advance"),
    ("GET", "/api/ip/pipeline", "ip_pipeline"),
]


def load_yaml(relative):
    with (ROOT / relative).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


class Application:
    def __init__(self):
        self.assets = AssetLibrary()
        self.creative = DeterministicCreativeAdapter()
        with (ROOT / "data/manufacturing_cases.json").open(encoding="utf-8") as handle:
            cases = json.load(handle)
        self.manufacturing = ManufacturabilityService(load_yaml("config/craft_rules.yaml"), cases)
        self.orders = OrderService()
        self.enterprise = EnterpriseService(load_yaml("config/enterprise.yaml"))
        self.crm = CRMService()
        self._compiled = [
            (method, re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", template) + "$"), handler)
            for method, template, handler in ROUTES
        ]
        self._seed()

    def _seed(self):
        self.assets.add({
            "title": "Synthetic tidal geometry", "text": "original flowing arcs and openwork brass study",
            "tags": ["tidal", "brass", "original"], "industry": "jewelry", "modality": "tag_set",
            "authorization_source": "Original synthetic data authored for this repository",
            "usage_scope": "Internal demo retrieval and design reference; no exclusive cultural claim",
        })
        self.assets.add({
            "title": "Synthetic ridge relief", "text": "abstract layered walnut contours for a machining study",
            "tags": ["ridge", "walnut", "original"], "industry": "hardwood", "modality": "text",
            "authorization_source": "Original synthetic data authored for this repository",
            "usage_scope": "Internal demo retrieval and design reference; no external asset upload",
        })

    def handle(self, method, path, payload=None, query=None):
        payload = payload or {}
        query = query or {}
        for route_method, pattern, handler_name in self._compiled:
            match = pattern.match(path)
            if route_method == method and match:
                try:
                    result = getattr(self, handler_name)(payload=payload, query=query, **match.groupdict())
                    return 200, result
                except DomainError as exc:
                    return exc.status, {"error": exc.message}
                except (KeyError, ValueError) as exc:
                    message = str(exc).strip("'") or "invalid request"
                    return 400, {"error": message}
        return 404, {"error": "route not found"}

    def health(self, **_):
        return {"status": "ok", "dataset": "synthetic", "version": "phase-1-vertical-slice"}

    def bootstrap(self, **_):
        return {
            "assets": len(self.assets.assets), "concepts": len(self.manufacturing.cases),
            "orders": len(self.orders.orders), "industries": sorted(self.enterprise.configurations),
            "adapter": self.creative.name, "commercial_model_called": False,
        }

    def creative_generate(self, payload, **_):
        return self.creative.generate(payload, self.assets)

    def assets_list(self, **_):
        return {"items": list(self.assets.assets.values())}

    def assets_add(self, payload, **_):
        return self.assets.add(payload)

    def assets_search(self, query, **_):
        raw_tags = query.get("tags", "")
        tags = raw_tags.split(",") if isinstance(raw_tags, str) and raw_tags else []
        return {"items": self.assets.search(query.get("q", ""), tags, query.get("industry") or None)}

    def manufacturing_concepts(self, **_):
        return {"items": list(self.manufacturing.cases.values()), "assessments": list(self.manufacturing.assessments.values())}

    def manufacturing_evaluate(self, payload, **_):
        concept_id = payload.get("concept_id")
        if concept_id not in self.manufacturing.cases:
            raise DomainError("concept_id not found", 404)
        return self.manufacturing.evaluate(concept_id)

    def manufacturing_review(self, payload, **_):
        return self.manufacturing.review(payload.get("concept_id"), payload)

    def commerce_modes(self, **_):
        return {"modes": [{"id": key, "description": value} for key, value in SALE_MODES.items()],
                "limited_edition": {"numbering": "per-order synthetic edition", "archive": "persistent in demo order record"}}

    def orders_create(self, payload, **_):
        return self.orders.create(payload)

    def orders_list(self, **_):
        return {"items": [self.orders.get(order_id) for order_id in self.orders.orders]}

    def orders_get(self, order_id, **_):
        return self.orders.get(order_id)

    def orders_transition(self, order_id, payload, **_):
        return self.orders.transition(order_id, payload.get("to"))

    def orders_refund(self, order_id, payload, **_):
        return self.orders.refund(order_id, payload.get("reason", "customer refund"))

    def orders_dispute(self, order_id, payload, **_):
        reason = str(payload.get("reason", "")).strip()
        if not reason:
            raise DomainError("reason is required", 422)
        return self.orders.dispute(order_id, reason)

    def orders_resolve(self, order_id, payload, **_):
        return self.orders.resolve_dispute(order_id, payload.get("resolution"), payload.get("note", "resolved"))

    def enterprise_knowledge(self, industry, query, **_):
        return {"items": self.enterprise.knowledge(industry, query.get("q", ""))}

    def enterprise_agent(self, industry, payload, **_):
        return self.enterprise.agent(industry, payload.get("task", ""))

    def enterprise_workflow(self, industry, payload, **_):
        return self.enterprise.workflow(industry, payload.get("trigger"))

    def growth_inquiry(self, payload, **_):
        return self.crm.create_inquiry(payload)

    def crm_list(self, **_):
        return {"items": list(self.crm.inquiries.values())}

    def crm_advance(self, inquiry_id, **_):
        return self.crm.advance(inquiry_id)

    def ip_pipeline(self, **_):
        manifest_path = ROOT / "ip/output/pipeline_manifest.json"
        if not manifest_path.exists():
            raise DomainError("sample not generated; run py -3 scripts/generate_ip_sample.py", 404)
        with manifest_path.open(encoding="utf-8") as handle:
            return json.load(handle)
