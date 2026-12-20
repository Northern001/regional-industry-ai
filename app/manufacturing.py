"""YAML-driven AI pre-check plus explicit craftsperson review records."""
import copy


class ManufacturabilityService:
    def __init__(self, rules, cases):
        self.rules = rules
        self.cases = {case["concept_id"]: case for case in cases}
        self.assessments = {}

    def evaluate(self, concept_id):
        concept = self.cases[concept_id]
        violations = []
        for rule in self.rules["rules"]:
            if concept["process"] not in rule["processes"]:
                continue
            if rule["key"] not in concept["features"]:
                continue
            value = concept["features"][rule["key"]]
            breached = ("min" in rule and value < rule["min"]) or ("max" in rule and value > rule["max"])
            if breached:
                values = {"value": value, **rule}
                violations.append({
                    "rule": rule["key"],
                    "reason": rule["reason"].format(**values),
                    "suggestion": rule["suggestion"].format(**values),
                })
        status = "not_manufacturable" if violations else "manufacturable"
        result = {
            "concept_id": concept_id,
            "name": concept["name"],
            "ai_assessment": {
                "adapter": "yaml-rule-demo-v1",
                "status": status,
                "violations": violations,
                "suggestions": [item["suggestion"] for item in violations],
                "equipment": self.rules["equipment"][concept["industry"]],
            },
            "craft_review": {"state": "pending", "reviewer_role": None, "decision": None, "note": None},
        }
        self.assessments[concept_id] = result
        return copy.deepcopy(result)

    def review(self, concept_id, payload):
        if concept_id not in self.assessments:
            self.evaluate(concept_id)
        decision = payload.get("decision")
        if decision not in {"approved", "rejected"}:
            raise ValueError("decision must be approved or rejected")
        reviewer = str(payload.get("reviewer_role", "")).strip()
        note = str(payload.get("note", "")).strip()
        if not reviewer or not note:
            raise ValueError("reviewer_role and note are required")
        assessment = self.assessments[concept_id]
        assessment["craft_review"] = {
            "state": "completed", "reviewer_role": reviewer,
            "decision": decision, "note": note,
        }
        return copy.deepcopy(assessment)
