"""Export measured experiment previews into an offline, single-file portfolio demo."""
import argparse,base64,json
from pathlib import Path
from fastapi.testclient import TestClient
from aether_adas.research.api.studio import create_app

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
 with TestClient(create_app(a.root)) as c:
  status=c.get('/api/v2/status').json(); all_runs=c.get('/api/v2/experiments').json(); names=['nominal_101_clear','nominal_103_blur','fault_201_blackout']; runs=[r for r in all_runs if r['id'] in names]; assert len(runs)==3
  paths={'/api/v2/status':status,'/api/v2/experiments':runs};images={}
  for r in runs:
   base='/api/v2/experiments/'+r['id'];d=c.get(base).json();paths[base]=d
   for f in d['frames']:
    for stream in ('rgb','depth','bev'):
     url=f"{base}/frame/{f['seq']}/{stream}";resp=c.get(url)
     if resp.status_code==200:images[url]='data:image/jpeg;base64,'+base64.b64encode(resp.content).decode()
  html=c.get('/').text
 payload=json.dumps({'responses':paths,'images':images},separators=(',',':'),ensure_ascii=True).replace('<','\\u003c')
 injection="const embedded="+payload+";async function fetch(path){return {ok:Object.hasOwn(embedded.responses,path),json:async()=>embedded.responses[path]};}\n"
 html=html.replace('<script>','<script>'+injection,1).replace("n.src=base+'/'+id","n.src=embedded.images[base+'/'+id]||''").replace('local HTTP server','offline self-contained demo · 3 recorded experiments')
 a.out.write_text(html,encoding='utf-8');print(a.out,a.out.stat().st_size,len(images),'actual JPEGs')
if __name__=='__main__':main()
