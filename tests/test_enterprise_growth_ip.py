import json
from pathlib import Path
import unittest

from app.api import Application, ROOT
from scripts.generate_sites import generate


class EnterpriseGrowthTests(unittest.TestCase):
    def setUp(self):
        self.app=Application()

    def test_both_industries_share_kb_agent_workflow(self):
        for industry,expected_id in (("jewelry","JW-KB-01"),("hardwood","HW-KB-01")):
            with self.subTest(industry=industry):
                task="thickness" if industry=="jewelry" else "CNC relief"
                kb=self.app.enterprise.knowledge(industry,task)
                self.assertTrue(any(item["id"]==expected_id for item in kb))
                agent=self.app.enterprise.agent(industry,task)
                workflow=self.app.enterprise.workflow(industry,"new_design")
                self.assertEqual(agent["industry"],industry)
                self.assertFalse(agent["commercial_model_called"])
                self.assertEqual(workflow["status"],"completed")
                self.assertEqual(len(workflow["steps"]),4)
                self.assertIn("no ",agent["data_boundary"])

    def test_unknown_industry_rejected(self):
        status,_=self.app.handle("GET","/api/enterprise/unknown/knowledge")
        self.assertEqual(status,404)

    def test_static_multilingual_generation_and_seo(self):
        generate()
        for locale in ("en","zh-CN","es"):
            html=(ROOT/f"growth/sites/{locale}/index.html").read_text(encoding="utf-8")
            self.assertIn(f'<html lang="{locale}">',html)
            self.assertIn('name="description"',html)
            self.assertIn('rel="canonical"',html)
            self.assertEqual(html.count('rel="alternate"'),3)
            self.assertIn("/api/growth/inquiries",html)

    def test_inquiry_to_crm_closed_loop(self):
        status,inquiry=self.app.handle("POST","/api/growth/inquiries",{"locale":"es","message":"Consulta sintética","product":"wood study"})
        self.assertEqual(status,200)
        self.assertEqual(inquiry["status"],"new")
        for expected in ("contacted","qualified","proposal","closed"):
            status,advanced=self.app.handle("POST",f"/api/crm/inquiries/{inquiry['id']}/advance",{})
            self.assertEqual(status,200)
            self.assertEqual(advanced["status"],expected)
        self.assertEqual(len(advanced["history"]),5)
        status,listing=self.app.handle("GET","/api/crm/inquiries")
        self.assertEqual(listing["items"][0]["id"],inquiry["id"])


class IPArtifactTests(unittest.TestCase):
    def test_pipeline_manifest_has_every_real_stage(self):
        manifest=json.loads((ROOT/"ip/output/pipeline_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual([s["stage"] for s in manifest["stages"]],["script","storyboard","character_assets","ai_footage_synthetic_demo","voiceover","subtitles","content_review","final_cut"])
        for stage in manifest["stages"]:
            self.assertTrue((ROOT/"ip/output"/stage["artifact"]).is_file(),stage["artifact"])
        self.assertTrue(manifest["synthetic_demo"])
        self.assertFalse(manifest["commercial_model_called"])
        self.assertEqual(manifest["content_review"]["status"],"approved")

    def test_mp4_and_original_svg_assets_are_real_files(self):
        video=ROOT/"ip/output/sample.mp4"
        self.assertGreater(video.stat().st_size,10000)
        self.assertEqual(video.read_bytes()[4:8],b"ftyp")
        for name in ("farsight.svg","farsound.svg","shared-emblem.svg"):
            svg=(ROOT/"ip/assets"/name).read_text(encoding="utf-8")
            self.assertIn("<svg",svg)
            self.assertIn("original",svg.lower())


if __name__=="__main__":
    unittest.main()
