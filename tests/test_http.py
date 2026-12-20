import json
from http.server import ThreadingHTTPServer
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.api import Application
from run import Handler


class LiveHTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        Handler.app=Application()
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self,method,path,body=None):
        data=json.dumps(body).encode() if body is not None else None
        request=Request(self.base+path,data=data,method=method,headers={"Content-Type":"application/json"})
        try:
            with urlopen(request,timeout=10) as response:
                content_type=response.headers.get("Content-Type","")
                raw=response.read()
                return response.status,json.loads(raw) if "json" in content_type else raw
        except HTTPError as exc:
            return exc.code,json.loads(exc.read())

    def test_four_main_flows_end_to_end_over_real_http(self):
        status,concept=self.request("POST","/api/creative/generate",{"prompt":"HTTP tidal study","palette":"indigo / brass"})
        self.assertEqual(status,200)
        self.assertTrue(concept["concept"]["concept_id"].startswith("CON-"))

        asset={"title":"HTTP synthetic orbit","text":"original orbital brass arcs","tags":["orbit"],"authorization_source":"Synthetic HTTP test","usage_scope":"Demo only"}
        status,created=self.request("POST","/api/assets",asset)
        self.assertEqual(status,200)
        status,found=self.request("GET","/api/assets/search?q=orbital")
        self.assertTrue(any(hit["asset"]["id"]==created["id"] for hit in found["items"]))
        status,_=self.request("POST","/api/assets",{"title":"bad","text":"bad"})
        self.assertEqual(status,422)

        status,assessment=self.request("POST","/api/manufacturability/evaluate",{"concept_id":"C002"})
        self.assertEqual(assessment["ai_assessment"]["status"],"not_manufacturable")
        status,review=self.request("POST","/api/manufacturability/review",{"concept_id":"C002","decision":"rejected","reviewer_role":"synthetic reviewer","note":"HTTP review: thicken before release"})
        self.assertEqual(review["craft_review"]["state"],"completed")

        status,order=self.request("POST","/api/orders",{"design_id":concept["concept"]["concept_id"],"sale_mode":"limited_edition","quantity":1,"unit_price_cents":12800})
        self.assertEqual(status,200)
        for destination in ("CRAFT_WORK_ORDER","DISPATCHED","QUALITY_CONTROL","SHIPPED","REVENUE_SHARED"):
            status,order=self.request("POST",f"/api/orders/{order['id']}/transition",{"to":destination})
            self.assertEqual(status,200)
            self.assertEqual(order["status"],destination)
        self.assertEqual(len([e for e in order["ledger"] if e["entry"].startswith("revenue_share:")]),4)

    def test_static_ui_sites_video_and_docs_contract(self):
        for path,marker in (("/",b"AI Creative Workstation"),("/app.js",b"/api/creative/generate"),("/growth/sites/en/index.html",b"canonical"),("/growth/sites/zh-CN/index.html","简体中文".encode()),("/ip/output/sample.mp4",b"ftyp")):
            status,body=self.request("GET",path)
            self.assertEqual(status,200,path)
            self.assertIn(marker,body)

    def test_growth_and_two_industries_over_http(self):
        for industry in ("jewelry","hardwood"):
            status,result=self.request("POST",f"/api/enterprise/{industry}/workflow",{"trigger":"new_inquiry"})
            self.assertEqual(status,200)
            self.assertEqual(result["industry"],industry)
        status,inquiry=self.request("POST","/api/growth/inquiries",{"locale":"zh-CN","message":"合成询盘"})
        self.assertEqual(status,200)
        status,crm=self.request("POST",f"/api/crm/inquiries/{inquiry['id']}/advance",{})
        self.assertEqual(crm["status"],"contacted")


if __name__=="__main__":
    unittest.main()
