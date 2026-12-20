"""A deterministic creative adapter: no external or commercial model is called."""
import hashlib

from .errors import DomainError


class DeterministicCreativeAdapter:
    name = "local-deterministic-demo-v1"
    commercial_model_called = False

    def generate(self, payload, asset_library):
        prompt = str(payload.get("prompt", "")).strip()
        if not prompt:
            raise DomainError("prompt is required", 422)
        style = payload.get("style", "contemporary craft")
        palette = payload.get("palette", "indigo / brass")
        reference_id = payload.get("reference_asset_id")
        if reference_id and reference_id not in asset_library.assets:
            raise DomainError("reference_asset_id not found", 404)
        digest = hashlib.sha256(f"{prompt}|{style}|{palette}|{reference_id}".encode()).hexdigest()[:10]
        base = {
            "concept_id": f"CON-{digest}",
            "title": f"{prompt} — {style}",
            "narrative": f"Original synthetic study combining {prompt} with {style}; no protected motif is claimed.",
            "palette": [part.strip() for part in palette.split("/")],
            "adapter": self.name,
            "commercial_model_called": False,
            "reference_asset_id": reference_id,
        }
        return {
            "adapter": self.name,
            "commercial_model_called": False,
            "concept": base,
            "series_extensions": [
                {**base, "concept_id": f"{base['concept_id']}-A", "title": base["title"] + " / wearable"},
                {**base, "concept_id": f"{base['concept_id']}-B", "title": base["title"] + " / interior"},
            ],
            "material_preview": [
                {"material": "brushed brass", "roughness": 0.42, "preview_css": "linear-gradient(135deg,#8c642c,#e3c078,#76501f)"},
                {"material": "oiled walnut", "roughness": 0.68, "preview_css": "linear-gradient(135deg,#3b241b,#78513a,#291914)"},
            ],
            "transaction_modes": ["co_design", "limited_edition", "licensed_collection"],
        }
