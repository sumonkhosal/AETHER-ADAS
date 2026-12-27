"""Loopback-only browser for completed hybrid experiments (not a live simulator)."""
import argparse,json,re
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse


def create_app(root, dashboard):
    root=Path(root).resolve();dashboard=Path(dashboard).resolve()
    app=FastAPI(title='AETHER Hybrid Research Studio',version='0.2.0')
    @app.get('/')
    def home():
        if not dashboard.is_file():raise HTTPException(404,'Export dashboard first')
        return FileResponse(dashboard,media_type='text/html',headers={'Cache-Control':'no-store'})
    @app.get('/api/v2/status')
    def status():return {'mode':'RECORDED_EVIDENCE','live_carla_connected':False,'carla_acceptance_passed':False,'real_vehicle_control':False,'risk':'UNAVAILABLE','source':'saved measured experiments'}
    @app.get('/api/v2/experiments')
    def experiments():return [{'id':p.name,'metrics':json.loads((p/'results/metrics.json').read_text())} for p in sorted(root.iterdir()) if p.is_dir() and p.resolve().is_relative_to(root) and (p/'results/metrics.json').is_file()]
    @app.get('/api/v2/experiments/{eid}')
    def experiment(eid:str):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,120}',eid):raise HTTPException(404)
        p=(root/eid/'results').resolve()
        if not p.is_relative_to(root) or not (p/'metrics.json').is_file():raise HTTPException(404)
        return {'metrics':json.loads((p/'metrics.json').read_text()),'frames':json.loads((p/'frames.json').read_text())}
    @app.get('/api/v2/neural-smoke')
    def neural():return json.loads((root/'video_smoke/results.json').read_text())
    return app


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path('runs/hybrid'));p.add_argument('--dashboard',type=Path,default=Path('runs/hybrid_dashboard.html'));p.add_argument('--port',type=int,default=8898);a=p.parse_args();import uvicorn;uvicorn.run(create_app(a.root,a.dashboard),host='127.0.0.1',port=a.port)
if __name__=='__main__':main()
