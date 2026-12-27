"""Actual loopback server and Chromium smoke test. No CARLA claims."""
import argparse, json, os, re, socket, subprocess, sys, time
from pathlib import Path
import httpx
from playwright.sync_api import sync_playwright

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--profile',choices=['classical','hybrid'],default='classical');a=p.parse_args();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=False)
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    log=(out/'server.log').open('wb');proc=subprocess.Popen([sys.executable,'-m','aether_adas.research.api.simulation_center','--runs',str(out/'runs'),'--port',str(port)],stdout=log,stderr=subprocess.STDOUT);url=f'http://127.0.0.1:{port}';checks=[];errors=[]
    def ck(name,v):checks.append({'check':name,'passed':bool(v)});assert v,name
    try:
        with httpx.Client(base_url=url,timeout=10) as c:
            for i in range(100):
                try:
                    r=c.get('/');break
                except httpx.ConnectError:time.sleep(.1)
            ck('HTTP home',r.status_code==200);token=re.search("const token='([^']+)'",r.text).group(1);h={'X-Aether-Token':token}
            ck('reject rebinding host',c.get('/',headers={'Host':'evil.test'}).status_code==403)
            ck('reject unsigned mutation',c.post('/api/v2/experiments/start',json={}).status_code==403)
            ck('reject invalid frames',c.post('/api/v2/experiments/start',json={'frames':1},headers=h).status_code==422)
            ck('reject boolean seed',c.post('/api/v2/experiments/start',json={'seed':True},headers=h).status_code==422)
            ck('reject unapproved weights',c.post('/api/v2/experiments/start',json={'profile':'hybrid'},headers=h).status_code==422)
            ck('experimental pilot requires opt-in',c.post('/api/v2/experiments/start',json={'source':'carla','dedicated':True,'driver':'aether_pilot','approve_experimental':True,'frames':400},headers=h).status_code==409)
            ck('reject non-dedicated CARLA',c.post('/api/v2/experiments/start',json={'source':'carla'},headers=h).status_code==422)
            ck('no server path means no launch',c.post('/api/v2/simulation/server/start',json={},headers=h).status_code==409)
            ck('external server cannot be stopped',c.post('/api/v2/simulation/server/stop',json={},headers=h).status_code==409)
            ck('corridor path required',c.post('/api/v2/experiments/start',json={'source':'carla','dedicated':True,'town':'Hannover-Braunschweig'},headers=h).status_code==409)
            pf=c.get('/api/v2/simulation/preflight').json();ck('preflight reports unavailable',not pf['connected']);(out/'preflight.json').write_text(json.dumps(pf,indent=2))
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)))
                # Chromium network policy in the execution sandbox blocks loopback navigations.
                # Fulfil the browser requests via the actual HTTP client to the running server,
                # not mock data. Test the direct HTTP connection separately above.
                def bridge(route):
                    request=route.request;path=request.url.split('http://aether.test',1)[1]
                    if request.method=='OPTIONS':route.fulfill(status=204,headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'GET,POST,OPTIONS'});return
                    resp=c.request(request.method,path,headers={'X-Aether-Token':request.headers.get('x-aether-token',''),'Content-Type':request.headers.get('content-type','application/json')},content=request.post_data_buffer)
                    route.fulfill(status=resp.status_code,headers={'Content-Type':resp.headers.get('content-type','application/octet-stream'),'Access-Control-Allow-Origin':'*'},body=resp.content)
                page.route('http://aether.test/**',bridge);page.set_content(r.text.replace('<head>','<head><base href="http://aether.test/">',1),wait_until='load');page.locator('#frames').fill('33');page.locator('#profile').select_option(a.profile)
                if a.profile=='hybrid':page.locator('#approve').check()
                page.locator('#start').click();page.wait_for_function("document.querySelector('#counts').textContent.includes('processed / 33')",timeout=30000)
                active=c.get('/api/v2/simulation/capabilities').json()['active_run'];ck('browser start creates run',bool(active));path=f'/api/v2/experiments/{active}';ck('concurrent run rejected',c.post('/api/v2/experiments/start',json={},headers=h).status_code==409)
                ck('pause request accepted',c.post(path+'/pause',json={},headers=h).status_code==200)
                for i in range(100):
                    st=c.get(path).json()
                    if st['state']=='PAUSED':break
                    time.sleep(.1)
                ck('worker acknowledges pause',st['state']=='PAUSED');before=st['processed'];time.sleep(.4);ck('pause freezes progress',c.get(path).json()['processed']==before)
                ck('resume request accepted',c.post(path+'/resume',json={},headers=h).status_code==200)
                page.wait_for_function("document.querySelector('#state').textContent==='COMPLETED'",timeout=90000);st=c.get(path).json();ck('fixture completed',st['state']=='COMPLETED');ck('all frames accounted',st['processed']==st['requested_frames']==33);ck('fixture never passes CARLA gate',st['result']['carla_acceptance_gate'] is False);f=c.get(path+'/latest').json();ck('latest frame identity',f['seq']==32);ck('camera previews available',len(f['images'])>=4);ck('preview serves jpeg',c.get(path+'/preview/'+f['images'][0]).headers['content-type'].startswith('image/jpeg'));ck('path validation',c.get(path+'/preview/not_an_image.jpg').status_code==404);ck('metrics downloadable',c.get(path+'/report/metrics').status_code==200);ck('CSV downloadable',c.get(path+'/report/csv').status_code==200);ck('complete replay timeline',len(c.get(path+'/timeline').json())==33);ck('replay frame endpoint',c.get(path+'/frame/0').json()['seq']==0);ck('report path rejected',c.get(path+'/report/unknown').status_code==404)
                page.wait_for_function("document.querySelectorAll('.view.available img').length>=5",timeout=10000)
                if a.profile=='hybrid':
                    ck('actual hybrid inference calls',st['result']['detector_camera_calls']==132 and st['result']['relative_depth_inferences']==66);page.wait_for_function("document.querySelector('#relative').classList.contains('available')",timeout=10000)
                page.wait_for_function("!document.querySelector('#replayControls').hidden",timeout=10000);page.locator('#seek').fill('0');page.wait_for_function("document.querySelector('#seq').textContent==='0'",timeout=10000);ck('browser replay seek',True);page.locator('#seek').fill('32');page.wait_for_function("document.querySelector('#seq').textContent==='32'",timeout=10000);page.screenshot(path=str(out/'simulation_center.png'),full_page=True);ck('no browser exceptions',not errors);ck('label identifies fixture','NOT CARLA' in page.locator('#identity').inner_text());browser.close()
            def wait_idle():
                for _ in range(100):
                    if not c.get('/api/v2/simulation/capabilities').json()['busy']:return
                    time.sleep(.1)
                raise RuntimeError('worker did not exit after terminal state')
            wait_idle()
            # Record/replay & cancellation exercise worker lifecycle, with no simulator required.
            r=c.post('/api/v2/experiments/start',json={'mode':'record_replay','frames':12,'fault':'all_blackout'},headers=h);rid=r.json()['run_id'];path=f'/api/v2/experiments/{rid}'
            for i in range(300):
                s=c.get(path).json()
                if s['state'] in ('COMPLETED','FAILED','BLOCKED'):break
                time.sleep(.1)
            ck('record/replay completed',s['state']=='COMPLETED');ck('missing frame included in denominator',s['result']['frames_expected']==12 and s['result']['coverage']<1);ck('fault not reported as full coverage',s['result']['success_fraction']<1)
            wait_idle()
            r=c.post('/api/v2/experiments/start',json={'frames':120},headers=h);rid=r.json()['run_id'];path=f'/api/v2/experiments/{rid}';ck('stop request accepted',c.post(path+'/stop',json={},headers=h).status_code==200)
            for i in range(100):
                s=c.get(path).json()
                if s['state']=='CANCELLED':break
                time.sleep(.1)
            ck('worker acknowledges stop',s['state']=='CANCELLED' and not s['gate_passed'])
            wait_idle()
            # Real client preflight (no client installed here). No fake CARLA runs.
            r=c.post('/api/v2/experiments/start',json={'source':'carla','dedicated':True},headers=h);rid=r.json()['run_id'];path=f'/api/v2/experiments/{rid}'
            for i in range(100):
                s=c.get(path).json()
                if s['state'] in ('BLOCKED','FAILED'):break
                time.sleep(.1)
            ck('CARLA explicit blocked state',s['state']=='BLOCKED' and s['captured']==0 and not s['gate_passed']);ck('CARLA blocked reason preserved','CARLA client missing' in s['reason']);ck('no fabricated metrics',c.get(path+'/report/metrics').status_code==404)
    finally:
        proc.terminate();proc.wait(timeout=30);log.close();(out/'checks.json').write_text(json.dumps({'checks':checks,'passed':sum(x['passed'] for x in checks),'browser_errors':errors,'evidence':'fixture_HTTP_and_browser_via_test_bridge_only'},indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
