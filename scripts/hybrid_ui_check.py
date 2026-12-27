"""Local API and actual Chromium interaction smoke tests (optional playwright)."""
import argparse,json
from pathlib import Path
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright
from aether_adas.research.api.hybrid_studio import create_app

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--dashboard',required=True,type=Path);p.add_argument('--report',required=True,type=Path);p.add_argument('--chromium',default='/usr/bin/chromium');p.add_argument('--screenshot',type=Path);a=p.parse_args();checks=[]
    with TestClient(create_app(a.root,a.dashboard)) as c:
        for path in ('/','/api/v2/status','/api/v2/experiments','/api/v2/experiments/nominal_hybrid','/api/v2/neural-smoke'):
            r=c.get(path);assert r.status_code==200,(path,r.status_code);checks.append(path)
        assert c.get('/api/v2/experiments/invalid').status_code==404;checks.append('unknown experiment rejected')
        assert len(c.get('/api/v2/experiments').json())==3;checks.append('three actual experiment summaries')
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.chromium,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda err:errors.append(str(err)));page.set_content(a.dashboard.read_text(encoding='utf-8'),wait_until='load');page.wait_for_selector('#streams img');assert '100.0%' in page.locator('#metrics').inner_text();checks.append('nominal actual metrics rendered');page.select_option('#case','2');assert '51.9%' in page.locator('#metrics').inner_text();checks.append('stress actual failure rendered');page.locator('#frame').fill('3');assert page.locator('#frameLabel').inner_text().startswith('18') or page.locator('#frameLabel').inner_text()!='0 / 80';checks.append('frame preview changed');page.click('#roadTab');page.select_option('#video','4');assert '20' in page.locator('#roadMetrics').inner_text();assert page.locator('#roadImages img').count()==4;checks.append('road-video neural previews rendered');
        if a.screenshot:page.screenshot(path=str(a.screenshot),full_page=True)
        browser.close()
    assert not errors,errors;a.report.write_text(json.dumps({'passed':True,'checks':checks,'page_errors':errors,'note':'offline browser and in-process FastAPI HTTP tests, not live CARLA'},indent=2));print(checks)
if __name__=='__main__':main()
