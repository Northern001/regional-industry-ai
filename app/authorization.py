"""Authorized synthetic asset intake and reproducible multimodal-style retrieval."""
from collections import Counter
import re

from .errors import DomainError

TOKEN = re.compile(r"[\w-]+", re.UNICODE)


def tokens(value):
    return TOKEN.findall(value.lower())


class AssetLibrary:
    def __init__(self):
        self.assets = {}
        self._sequence = 0

    def add(self, payload):
        # These fields are intentional rights metadata, not optional labels.
        for field in ("authorization_source", "usage_scope"):
            if not str(payload.get(field, "")).strip():
                raise DomainError(f"{field} is required", 422)
        if not str(payload.get("title", "")).strip():
            raise DomainError("title is required", 422)
        if not str(payload.get("text", "")).strip():
            raise DomainError("text is required for the reproducible demo", 422)
        modality = payload.get("modality", "text")
        if modality not in {"text", "reference_image", "tag_set"}:
            raise DomainError("modality must be text, reference_image, or tag_set")
        raw_tags = payload.get("tags", [])
        if not isinstance(raw_tags, list):
            raise DomainError("tags must be a list")
        self._sequence += 1
        asset_id = f"AST-{self._sequence:03d}"
        asset = {
            "id": asset_id,
            "title": payload["title"].strip(),
            "text": payload["text"].strip(),
            "tags": sorted({str(tag).strip().lower() for tag in raw_tags if str(tag).strip()}),
            "modality": modality,
            "industry": payload.get("industry", "cross_industry"),
            "authorization_source": payload["authorization_source"].strip(),
            "usage_scope": payload["usage_scope"].strip(),
            "synthetic": True,
        }
        self.assets[asset_id] = asset
        return dict(asset)

    def search(self, query="", tags=None, industry=None):
        query_tokens = Counter(tokens(query))
        requested_tags = {tag.lower() for tag in (tags or [])}
        results = []
        for asset in self.assets.values():
            if industry and asset["industry"] != industry:
                continue
            asset_tokens = Counter(tokens(asset["title"] + " " + asset["text"] + " " + " ".join(asset["tags"])))
            lexical = sum(min(count, asset_tokens[token]) for token, count in query_tokens.items())
            tag_hits = len(requested_tags.intersection(asset["tags"]))
            if (query_tokens and not lexical) or (requested_tags and not tag_hits):
                continue
            score = lexical * 2 + tag_hits * 3
            if not query_tokens and not requested_tags:
                score = 1
            results.append({"asset": dict(asset), "score": score,
                            "explanation": f"2*{lexical} lexical + 3*{tag_hits} tag hits"})
        return sorted(results, key=lambda item: (-item["score"], item["asset"]["id"]))
