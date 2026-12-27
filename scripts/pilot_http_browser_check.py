"""Launch an actual loopback server and exercise the studio in Chromium (optional QA dependency)."""
import argparse, json, os, subprocess, sys, time, urllib.request
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--chromium',default='/usr/bin/chromium');p.add_argument('--port',type=int,default=8898);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    url=f'http://127.0.0.1:{a.port}'
    with (a.out/'pilot_http_server.log').open('w',encoding='utf-8') as log:
        proc=subprocess.Popen([sys.executable,'-m','aether_adas.research.api.studio','--root',str(a.root),'--port',str(a.port)],stdout=log,stderr=subprocess.STDOUT)
        try:
            for _ in range(50):
                try:
                    with urllib.request.urlopen(url+'/api/v2/status',timeout=1) as r: assert r.status==200
                    break
                except OSError:
                    if proc.poll() is not None: raise RuntimeError('server exited')
                    time.sleep(.1)
            else: raise RuntimeError('server did not start')
            from playwright.sync_api import sync_playwright
            errors=[]
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=a.chromium,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1150},device_scale_factor=1)
                page.on('pageerror',lambda e: errors.append(str(e)));page.goto(url);page.locator('#stats .value').first.wait_for();
                assert page.locator('#exp option').count()==13
                page.select_option('#exp','nominal_101_clear');page.wait_for_function("document.querySelector('#voinfo').textContent.includes('Tracking: INIT')")
                page.locator('#seek').fill('11');page.wait_for_function("document.querySelector('#frame').textContent.includes('12/12')")
                page.wait_for_function("['rgb','depth','bev'].every(id=>document.getElementById(id).complete && document.getElementById(id).naturalWidth>0)")
                assert 'Tracking: OK' in page.locator('#voinfo').inner_text();page.screenshot(path=str(a.out/'AETHER_STUDIO_NOMINAL.png'),full_page=True)
                page.select_option('#exp','fault_201_blackout');page.wait_for_function("document.querySelector('#voinfo').textContent.includes('Tracking: INIT')");page.locator('#seek').fill('11');page.wait_for_function("document.querySelector('#voinfo').textContent.includes('Tracking: LOST')");assert page.locator('#depthempty').is_visible();assert page.locator('#bevempty').is_visible();assert not page.locator('#depth').is_visible();page.screenshot(path=str(a.out/'AETHER_STUDIO_BLACKOUT.png'),full_page=True)
                assert not errors,errors
                browser.close()
            report={'server_started':True,'http_status':200,'real_browser':'Chromium headless','nominal_replay_pass':True,'blackout_replay_pass':True,'javascript_errors':errors,'live_carla_connected':False,'public_server':False};(a.out/'pilot_http_browser_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
        finally:
            proc.terminate();proc.wait(timeout=10)
if __name__=='__main__':main()
