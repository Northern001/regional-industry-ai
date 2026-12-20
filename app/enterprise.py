"""One implementation serving jewelry and hardwood through YAML configuration."""
from .authorization import tokens
from .errors import DomainError


class EnterpriseService:
    def __init__(self, configurations):
        self.configurations = configurations
        self.runs = []

    def config(self, industry):
        if industry not in self.configurations:
            raise DomainError("industry must be jewelry or hardwood", 404)
        return self.configurations[industry]

    def knowledge(self, industry, query):
        config = self.config(industry)
        query_tokens = set(tokens(query))
        ranked = []
        for item in config["knowledge_base"]:
            score = len(query_tokens.intersection(tokens(item["title"] + " " + item["content"])))
            ranked.append({**item, "score": score})
        return sorted(ranked, key=lambda item: (-item["score"], item["id"]))

    def agent(self, industry, task):
        config = self.config(industry)
        if not str(task).strip():
            raise DomainError("task is required", 422)
        evidence = self.knowledge(industry, task)[:2]
        return {
            "industry": industry, "agent": config["agent_name"], "task": task,
            "adapter": "local-retrieval-workflow-demo-v1", "commercial_model_called": False,
            "evidence_ids": [item["id"] for item in evidence],
            "plan": config["agent_steps"],
            "data_boundary": config["data_boundary"],
        }

    def workflow(self, industry, trigger):
        config = self.config(industry)
        allowed = config["workflow"]["triggers"]
        if trigger not in allowed:
            raise DomainError(f"trigger must be one of {allowed}", 422)
        run = {
            "id": f"WF-{industry.upper()}-{len(self.runs) + 1:03d}",
            "industry": industry, "trigger": trigger,
            "steps": [{"name": step, "status": "completed"} for step in config["workflow"]["steps"]],
            "status": "completed", "synthetic": True,
        }
        self.runs.append(run)
        return dict(run)
