import re
import unittest

from app.api import ROOT, ROUTES


class DocumentationConsistencyTests(unittest.TestCase):
    def test_every_executable_route_is_documented_verbatim(self):
        docs=(ROOT/"docs/api.md").read_text(encoding="utf-8")
        for method,template,_ in ROUTES:
            with self.subTest(route=f"{method} {template}"):
                self.assertIn(f"`{method} {template}`",docs)

    def test_readme_commands_reference_real_entrypoints(self):
        readme=(ROOT/"README.md").read_text(encoding="utf-8")
        for relative in ("run.py","scripts/generate_sites.py","scripts/generate_ip_sample.py","scripts/verify.py","scripts/smoke_test.py","start_windows.bat","start_posix.sh"):
            self.assertTrue((ROOT/relative).is_file(),relative)
            self.assertIn(relative,readme)

    def test_required_operational_documents_exist(self):
        for relative in ("docs/deployment.md","docs/fde-delivery-manual.md","docs/licensing-contract-template.md","docs/derivative-quality-specifications.md","docs/ip-design-manual.md","docs/compliance.md","data/enterprise-profile.sample.yaml"):
            self.assertGreater((ROOT/relative).stat().st_size,100,relative)


class ComplianceTests(unittest.TestCase):
    def test_text_sources_have_no_common_secret_or_contact_patterns(self):
        patterns={
            "private key":re.compile(r"BEGIN (?:RSA |EC )?PRIVATE KEY"),
            "cloud access key":re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
            "assigned password":re.compile(r"(?i)\bpassword\s*=\s*['\"]?[^\s'\"]+"),
            "email-shaped identity":re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",re.I),
        }
        suffixes={".py",".json",".yaml",".html",".js",".css",".md",".srt",".svg",".txt",".bat",".sh"}
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix not in suffixes or ".venv" in path.parts:
                continue
            text=path.read_text(encoding="utf-8")
            for label,pattern in patterns.items():
                self.assertIsNone(pattern.search(text),f"{label} in {path.relative_to(ROOT)}")

    def test_seed_assets_have_explicit_rights(self):
        from app.api import Application
        for asset in Application().assets.assets.values():
            self.assertTrue(asset["synthetic"])
            self.assertTrue(asset["authorization_source"])
            self.assertTrue(asset["usage_scope"])

    def test_cultural_rights_boundary_is_explicit(self):
        combined=(ROOT/"docs/compliance.md").read_text(encoding="utf-8")+(ROOT/"docs/ip-design-manual.md").read_text(encoding="utf-8")
        self.assertIn("no exclusive",combined.lower())
        self.assertIn("religious",combined.lower())
        self.assertIn("traditional",combined.lower())


if __name__=="__main__":
    unittest.main()
