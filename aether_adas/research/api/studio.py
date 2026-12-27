"""Local-only AETHER experiment browser. Serves measured replay artifacts, not live CARLA."""
import argparse,json,re
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse,HTMLResponse

ID=re.compile(r'^[A-Za-z0-9_-]{1,120}$')

def create_app(root:Path):
    root=Path(root).resolve()
    app=FastAPI(title='AETHER Research Studio (experimental replay)',version='0.1.0',docs_url='/docs')
    def result_dir(eid):
        if not ID.fullmatch(eid): raise HTTPException(404,'unknown experiment')
        p=(root/eid/'results').resolve()
        if not p.is_relative_to(root) or not (p/'metrics.json').is_file(): raise HTTPException(404,'unknown experiment')
        return p
    @app.get('/',response_class=HTMLResponse)
    def home(): return Path(__file__).with_name('studio.html').read_text(encoding='utf-8')
    @app.get('/api/v2/status')
    def status(): return {'mode':'RECORDED_REPLAY','live_carla_connected':False,'route_validated':False,'real_vehicle_control':False,'evidence':'synthetic or explicitly labeled recording','modules':{'F00':'active','M07':'declared rig geometry','M14':'stereo metric estimate, unvalidated','M08':'occupancy evidence, not validated occupancy','M01':'experimental VO only','M16':'evaluation','M05':'record/replay; live CARLA unverified','M02/M03/M04/M06/M09/M10/M11/M12/M13/M15/M17':'not integrated into pilot'}}
    @app.get('/api/v2/experiments')
    def experiments():
        items=[]
        if root.is_dir():
            for p in sorted(root.iterdir()):
                if p.is_dir() and ID.fullmatch(p.name) and (p/'results'/'metrics.json').is_file() and p.resolve().is_relative_to(root):
                    m=json.loads((p/'results'/'metrics.json').read_text(encoding='utf-8')); items.append({'id':p.name,'source':m['source'],'frames':m['frames_expected']})
        return items
    @app.get('/api/v2/experiments/{eid}')
    def experiment(eid:str):
        p=result_dir(eid); m=json.loads((p/'metrics.json').read_text(encoding='utf-8')); rows=json.loads((p/'frames.json').read_text(encoding='utf-8')); view=[]
        for r in rows:
            pose=r.get('pose_envelope'); pos=None if pose is None else pose['payload']['T_odom_base']['translation_m']
            view.append({'seq':r['seq'],'stamp_ns':r['stamp_ns'],'status':r['status'],'vo':r['vo'],'depth_status':r.get('depth_status'),'bev_status':r.get('bev_status'),'depth_valid_fraction':r.get('depth_valid_fraction'),'timing_ms':r['timing_ms'],'position':pos})
        return {'metrics':m,'frames':view}
    @app.get('/api/v2/experiments/{eid}/frame/{seq}/{stream}')
    def frame(eid:str,seq:int,stream:str):
        if seq<0 or stream not in ('rgb','depth','bev'): raise HTTPException(404,'unknown stream')
        p=result_dir(eid)/'preview'/f'{seq:08d}_{stream}.jpg'
        if not p.is_file(): raise HTTPException(404,'frame unavailable')
        return FileResponse(p,media_type='image/jpeg',headers={'Cache-Control':'no-store'})
    return app

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',required=True,type=Path); p.add_argument('--port',type=int,default=8898); a=p.parse_args(); import uvicorn; uvicorn.run(create_app(a.root),host='127.0.0.1',port=a.port)
if __name__=='__main__': main()
