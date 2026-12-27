"""Actual loopback HTTP smoke test; starts and stops the server, no public exposure."""
import argparse,json,subprocess,sys,time,urllib.request,urllib.error
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 url='http://127.0.0.1:8898'; results=[]
 with (a.out/'pilot_http_server.log').open('w',encoding='utf-8') as log:
  proc=subprocess.Popen([sys.executable,'-m','aether_adas.research.api.studio','--root',str(a.root),'--port','8898'],stdout=log,stderr=subprocess.STDOUT)
  try:
   for _ in range(60):
    try:
     with urllib.request.urlopen(url+'/api/v2/status',timeout=1) as r: assert r.status==200
     break
    except OSError:
     if proc.poll() is not None: raise RuntimeError('server exited')
     time.sleep(.1)
   else: raise RuntimeError('server did not start')
   def get(path,expected=200):
    try:
     with urllib.request.urlopen(url+path,timeout=5) as r: code=r.status; data=r.read()
    except urllib.error.HTTPError as e: code=e.code;data=e.read()
    assert code==expected,(path,code); results.append({'path':path,'status':code,'bytes':len(data)});return data
   assert b'AETHER' in get('/')
   st=json.loads(get('/api/v2/status')); assert not st['live_carla_connected']
   ex=json.loads(get('/api/v2/experiments'));assert ex
   for e in ex:
    base='/api/v2/experiments/'+e['id'];d=json.loads(get(base));assert len(d['frames'])==e['frames']
    for stream in ('rgb','depth','bev'): assert get(base+'/frame/0/'+stream).startswith(b'\xff\xd8')
   get('/api/v2/experiments/unknown',404);get('/api/v2/experiments/'+ex[0]['id']+'/frame/99999/rgb',404)
  finally:proc.terminate();proc.wait(timeout=10)
 report={'http_checks_passed':len(results),'checks':results,'server_stopped':True,'public_hosting':False,'browser_rendering':'not verified; Chromium network request blocked by administrator policy in separate attempt'}
 (a.out/'pilot_http_report.json').write_text(json.dumps(report,indent=2)); print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
if __name__=='__main__':main()
