"""Local, manifest-verified archive creation; does not modify inputs."""
import argparse,hashlib,json,zipfile
from pathlib import Path

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()

def package(root,out,source_only=False):
    root=Path(root).resolve();out=Path(out).resolve();assert not out.is_relative_to(root)
    items=[];excluded=[]
    for p in sorted(root.rglob('*')):
        if not p.is_file():continue
        r=p.relative_to(root);s=r.as_posix()
        if any(x in r.parts for x in ('__pycache__','.pytest_cache','.hypothesis','.venv','.venv-hybrid','node_modules','.git')) or p.suffix in ('.pyc','.pyo'):continue
        if source_only and (s.startswith('04_Active_Development/models/') or s.startswith('04_Active_Development/videos/') or s.startswith('04_Active_Development/frontend/dist/') or (s.startswith('09_Validation_Results/hybrid/') and 'record' in r.parts)):
            excluded.append({'path':s,'bytes':p.stat().st_size,'sha256':sha(p),'restore':'Regenerate synthetic record with scripts.hybrid_run; otherwise restore exact original/full-package asset.'});continue
        items.append((p,s,sha(p)))
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
        for p,s,h in items:z.write(p,s)
        z.writestr('SHA256SUMS.txt',''.join(f'{h}  {s}\n' for p,s,h in items))
        z.writestr('PACKAGE_INFO.json',json.dumps({'edition':'source_only' if source_only else 'full_model_enabled','file_count_excluding_generated_manifests':len(items),'excluded_assets':excluded},indent=2))
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        for p,s,h in items:
            assert hashlib.sha256(z.read(s)).hexdigest()==h,s
        print(json.dumps({'archive':str(out),'files':len(z.namelist()),'bytes':out.stat().st_size,'sha256':sha(out),'verified':True},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--out',required=True);p.add_argument('--source-only',action='store_true');a=p.parse_args();package(a.root,a.out,a.source_only)
