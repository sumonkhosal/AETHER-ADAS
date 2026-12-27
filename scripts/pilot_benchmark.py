"""Frozen synthetic acceptance matrix; writes all successes and failures."""
import argparse, json, hashlib, sys, traceback
from pathlib import Path
from aether_adas.research.modules.m05_simulation.synthetic import generate
from aether_adas.research.modules.m05_simulation.pipeline import run
from aether_adas.research.modules.m05_simulation.recording import write_json

def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,required=True); p.add_argument('--config',type=Path,default=Path('configs/research/pilot_acceptance.json')); a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False); raw=a.config.read_bytes(); cfg=json.loads(raw); (a.out/'acceptance_config.json').write_bytes(raw); th=cfg['nominal_thresholds']; results=[]
    for kind in ('nominal','fault'):
        for c in cfg[kind+'_cases']:
            name=f"{kind}_{c['seed']}_{c['condition']}"; base=a.out/name; base.mkdir();
            try:
                generate(base/'recording',frames=cfg['frames_per_run'],**c); m=run(base/'recording',base/'results'); tr=m['trajectory']
                if kind=='nominal':
                    checks={'all_frames':m['frames_processed']==m['frames_expected']==cfg['frames_per_run'],'coverage':m['depth_coverage']>=th['depth_coverage_min'],'absrel':m['depth_absrel']<=th['depth_absrel_max'],'pose_availability':tr['tracking_availability']>=th['pose_availability_min'],'pose_rmse':tr['unaligned_ate_trans_rmse_m'] is not None and tr['unaligned_ate_trans_rmse_m']<=th['pose_translation_rmse_max_m'],'bev_valid':m['bev_valid_frames']/m['frames_expected']>=th['bev_valid_fraction_min'],'unknown_invariant':m['bev_unknown_invariant_violations']<=th['unknown_cell_violations_max'],'latency':m['latency_p95_ms']['total']<=th['p95_compute_ms_max']}
                else:
                    frames=json.loads((base/'results'/'frames.json').read_text()); fault=frames[len(frames)//2:]; checks={'initially_valid':all(f['depth_status']=='VALID' and f['pose_envelope'] is not None for f in frames[:len(frames)//2]),'fail_closed':all(f['depth_status']=='INVALID' and f['pose_envelope'] is None and f['bev_envelope'] is None and f['vo']['state']=='LOST' for f in fault),'all_frames':len(frames)==cfg['frames_per_run']}
                results.append({'case':name,'kind':kind,'passed':all(checks.values()),'checks':checks,'metrics':m})
            except Exception as e:
                results.append({'case':name,'kind':kind,'passed':False,'error':str(e),'traceback':traceback.format_exc()})
            print(name,results[-1]['passed'],flush=True)
    nominal=[r for r in results if r['kind']=='nominal']; fault=[r for r in results if r['kind']=='fault']; rate=sum(r['passed'] for r in nominal)/len(nominal)
    summary={'config_sha256':hashlib.sha256(raw).hexdigest(),'scope':cfg['scope'],'nominal_passes':sum(r['passed'] for r in nominal),'nominal_runs':len(nominal),'nominal_rate':rate,'target_met':rate>=cfg['success_rate_target'],'fault_passes':sum(r['passed'] for r in fault),'fault_runs':len(fault),'results':results}; write_json(a.out/'summary.json',summary); print(json.dumps({k:v for k,v in summary.items() if k!='results'},indent=2)); return 0 if summary['target_met'] and all(r['passed'] for r in fault) else 1
if __name__=='__main__': sys.exit(main())
