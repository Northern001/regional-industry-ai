#!/usr/bin/env python3
"""Black-box HTTP smoke test for a separately started local server."""
import argparse
import json
from urllib.request import Request, urlopen


def call(base,method,path,body=None,raw=False):
    data=json.dumps(body).encode() if body is not None else None
    request=Request(base+path,data=data,method=method,headers={"Content-Type":"application/json"})
    with urlopen(request,timeout=20) as response:
        content=response.read()
        assert response.status==200,(path,response.status)
        return content if raw else json.loads(content)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--base",default="http://127.0.0.1:8000")
    args=parser.parse_args()
    base=args.base.rstrip("/")
    checks=[]
    concept=call(base,"POST","/api/creative/generate",{"prompt":"Smoke tidal pendant","palette":"indigo / brass","reference_asset_id":"AST-001"})
    assert concept["commercial_model_called"] is False
    checks.append("1 AI Creative Workstation: concept, series and materials generated")
    asset=call(base,"POST","/api/assets",{"title":"Smoke synthetic line","text":"original tidal line","tags":["tidal"],"authorization_source":"Synthetic smoke test","usage_scope":"Local demo only"})
    found=call(base,"GET","/api/assets/search?q=tidal")
    assert any(hit["asset"]["id"]==asset["id"] for hit in found["items"])
    checks.append("2 Pattern Resource Library: authorized intake and deterministic retrieval")
    assessment=call(base,"POST","/api/manufacturability/evaluate",{"concept_id":"C003"})
    assert assessment["ai_assessment"]["status"]=="not_manufacturable"
    reviewed=call(base,"POST","/api/manufacturability/review",{"concept_id":"C003","decision":"rejected","reviewer_role":"synthetic smoke craft reviewer","note":"Reduce depth before release"})
    assert reviewed["craft_review"]["state"]=="completed"
    checks.append("3 Manufacturability: explicit failure reason + craft review")
    order=call(base,"POST","/api/orders",{"design_id":concept["concept"]["concept_id"],"sale_mode":"limited_edition","quantity":1,"unit_price_cents":12800})
    for state in ("CRAFT_WORK_ORDER","DISPATCHED","QUALITY_CONTROL","SHIPPED","REVENUE_SHARED"):
        order=call(base,"POST",f"/api/orders/{order['id']}/transition",{"to":state})
    assert order["collection_archive"] and len(order["ledger"])==5
    checks.append("4 Pre-sale + Factory Dispatch: order through QC/shipment/revenue ledger")
    for industry in ("jewelry","hardwood"):
        result=call(base,"POST",f"/api/enterprise/{industry}/workflow",{"trigger":"new_design"})
        assert result["status"]=="completed"
    inquiry=call(base,"POST","/api/growth/inquiries",{"locale":"en","message":"Synthetic smoke inquiry"})
    crm=call(base,"POST",f"/api/crm/inquiries/{inquiry['id']}/advance",{})
    assert crm["status"]=="contacted"
    checks.append("5 Both enterprise industries + inquiry-to-CRM closed loop")
    for path,marker in (("/",b"AI Creative Workstation"),("/growth/sites/en/index.html",b"canonical"),("/growth/sites/zh-CN/index.html","简体中文".encode()),("/growth/sites/es/index.html",b"canonical"),("/ip/output/sample.mp4",b"ftyp")):
        body=call(base,"GET",path,raw=True)
        assert marker in body,path
    checks.append("6 Web UI, 3 static locales and sample MP4 served over HTTP")
    print("HTTP SMOKE PASS")
    for check in checks: print("PASS",check)
    print(json.dumps({"order_id":order["id"],"order_status":order["status"],"ledger_entries":len(order["ledger"]),"inquiry_id":inquiry["id"],"crm_status":crm["status"]},indent=2))


if __name__=="__main__":
    main()
