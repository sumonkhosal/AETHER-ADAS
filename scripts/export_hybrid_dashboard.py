"""Create a portable, offline evidence browser. All values come from saved results."""
import argparse, base64, json
from pathlib import Path

def export(root, out):
    root=Path(root); cases=[]
    def image(p): return 'data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() if p.is_file() else None
    for name in ('nominal_hybrid','nominal_classical','stress_hybrid'):
        d=root/name/'results'; metrics=json.loads((d/'metrics.json').read_text()); rows=json.loads((d/'frames.json').read_text()); previews={}
        for p in sorted((d/'preview').glob('*.jpg')):
            seq, stream=p.stem.split('_',1)
            if stream in ('front_left_rgb','front_right_rgb','rear_left_rgb','rear_right_rgb','front_left_mask','front_left_stereo','front_left_relative','front_left_anchored','bev'):
                previews.setdefault(str(int(seq)),{})[stream]=image(p)
        frames=[{k:r.get(k) for k in ('seq','pose','truth','success','slam_state','position_error_m','rotation_error_deg','timing_ms','anchor_status','health','bev_unknown_fraction')} for r in rows]
        cases.append({'id':name,'metrics':metrics,'frames':frames,'previews':previews})
    d=root/'video_smoke'; smoke=json.loads((d/'results.json').read_text())['rows']
    for r in smoke:
        r['images']={k:image(d/f'{r["file_prefix"]}_{k}.jpg') for k in ('rgb','detection','mask','relative')}
    data=json.dumps({'cases':cases,'smoke':smoke},separators=(',',':'),allow_nan=False).replace('</','<\\/')
    html=Path(__file__).with_name('hybrid_dashboard_template.html').read_text(encoding='utf-8').replace('__AETHER_DATA__',data)
    Path(out).write_text(html,encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);p.add_argument('--out',required=True);a=p.parse_args();export(a.root,a.out)
