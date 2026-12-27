"""Run the actual hybrid pipeline on synchronized four-camera recordings.
All truth is read only after the observation processing loop. No CARLA required for replay.
"""
from pathlib import Path
import argparse,csv,hashlib,json,platform,time,traceback
import cv2,numpy as np
from aether_adas.research.modules.hybrid import HybridPipeline
from aether_adas.research.modules.hybrid.backends import DepthAnythingSmall,YoloV8Native,YoloV8Onnx
from aether_adas.research.modules.m09_detection.core import Config
from aether_adas.research.modules.m01_multicam_slam.carla_runner import Recording,Writer,capture
from aether_adas.research.modules.m01_multicam_slam.synthetic import sequence,turning_sequence
from aether_adas.research.modules.m01_multicam_slam import Rig
from aether_adas.research.core import se3_inv,se3_log
from aether_adas.research.modules.m05_simulation.recording import write_json

ROOT=Path(__file__).resolve().parents[1]

def factory(cfg,*,approved=False,profile='hybrid'):
    from aether_adas.research.modules.m01_multicam_slam.robust import StereoConsistentSLAM, FrequentKeyframeSLAM, BackgroundPrioritySLAM
    options=dict(enable_situation=cfg.get('enable_situation',False),slam_backend={'baseline':None,'stereo_consistent':StereoConsistentSLAM,'frequent_keyframe':FrequentKeyframeSLAM,'background_priority':BackgroundPrioritySLAM}[cfg.get('slam_backend','baseline')])
    if profile=='classical':return options
    if not approved:raise PermissionError('review model provenance and licenses, then pass --approve-local-models')
    import torch
    torch.set_num_threads(cfg['cpu_threads']);cv2.setNumThreads(1)
    a=cfg['detector'];b=cfg['depth'];device=cfg['device']
    if a['backend']=='native_yolov8n_coco':y=YoloV8Native(ROOT/a['path'],a['sha256'],approved=True,input_size=a['input_size'],device=device)
    elif a['backend']=='yolov8_onnx':
        if device!='cpu':raise ValueError('OpenCV ONNX backend in this profile is CPU-only')
        y=YoloV8Onnx(ROOT/a['path'],a['sha256'],approved=True,input_size=a['input_size'])
    else:raise ValueError('unknown detector')
    d=DepthAnythingSmall(ROOT/b['path'],b['sha256'],vendor_dir=ROOT/b['vendor_dir'],approved=True,device=device,input_size=b['input_size'])
    return dict(**options,detector_backend=y,relative_depth_backend=d,detector_config=Config(mode=a['mode'],full_size=a['input_size'],tile_size=a['tile_size'],confidence=a['confidence'],tile=640,batch=1),strict_detector=cfg['strict_detector'],use_anchored_bev=cfg['use_anchored_bev'],neural_stereo_check=cfg['neural_stereo_check'],mask_padding=cfg['mask_padding'])

def save_preview(out,seq,images,art):
    for name,im in images.items():
        draw=im.copy()
        for d in art['detections'].get(name,[]):
            x,y,X,Y=map(int,d.box);cv2.rectangle(draw,(x,y),(X,Y),(0,210,255),1);cv2.putText(draw,f'{d.label} {d.score:.2f}',(x,max(10,y)),cv2.FONT_HERSHEY_SIMPLEX,.35,(0,210,255),1,cv2.LINE_AA)
        cv2.imwrite(str(out/f'{seq:08d}_{name}_rgb.jpg'),draw)
        if name in art['keep']:
            ma=draw.copy();ma[~art['keep'][name]]=(0,0,180);cv2.imwrite(str(out/f'{seq:08d}_{name}_mask.jpg'),cv2.addWeighted(draw,.55,ma,.45,0))
        for kind in ('stereo','relative','anchored'):
            d=art[kind].get(name)
            if d is None:continue
            v=d.values;ok=d.valid_mask;den=max(1e-6,float(np.percentile(v[ok],95))) if ok.any() else 1.
            if kind!='relative':den=25.
            color=cv2.applyColorMap(np.uint8(np.clip(v/den,0,1)*255),cv2.COLORMAP_TURBO);color[~ok]=0;cv2.imwrite(str(out/f'{seq:08d}_{name}_{kind}.jpg'),color)
    b=art['bev']
    if b is not None:
        colors=np.array([[36,42,51],[84,140,110],[48,110,240]],np.uint8);cv2.imwrite(str(out/f'{seq:08d}_bev.jpg'),cv2.resize(colors[b.cell_state],None,fx=5,fy=5,interpolation=cv2.INTER_NEAREST))

def metrics(rec,rows,gate,profile):
    truth=[rec.truth(r['seq']) for r in rows];origin=se3_inv(truth[0]) if truth else np.eye(4);good=0;ep=[];ea=[]
    for r,T in zip(rows,truth):
        T=origin@T;r['truth']=T.tolist();r['success']=False
        if r['pose'] is not None:
            E=np.asarray(r['pose']);p=float(np.linalg.norm(E[:3,3]-T[:3,3]));a=float(np.linalg.norm(se3_log(se3_inv(T)@E)[3:])*180/np.pi);r.update(position_error_m=p,rotation_error_deg=a);ep.append(p);ea.append(a);r['success']=p<=gate['maximum_frame_translation_error_m'] and a<=gate['maximum_frame_rotation_error_deg'];good+=r['success']
    n=len(rows);camera_results=[d for r in rows for d in r['detection_status'].values()];depth_results=[d for r in rows for d in r['anchor_status'].values()]
    return {'source':rec.meta['source'],'profile':profile,'evidence':'E1_synthetic_not_CARLA' if rec.meta['source']=='synthetic_analytic' else 'CARLA_recorded_experimental_not_independent_validation','frames_expected':n,'frames_localized':len(ep),'successful_frames':good,'success_fraction':good/max(n,1),'coverage':len(ep)/max(n,1),'dual_pair_frame_fraction':sum(r['slam_diagnostics'].get('views_used',0)>=2 for r in rows)/max(n,1),'pose_rmse_m':float(np.sqrt(np.mean(np.square(ep)))) if ep else None,'rotation_rmse_deg':float(np.sqrt(np.mean(np.square(ea)))) if ea else None,'travel_m':float(sum(np.linalg.norm(b[:3,3]-a[:3,3]) for a,b in zip(truth,truth[1:]))),'loops':max((r['slam_diagnostics']['loop_count'] for r in rows),default=0),'detector_camera_calls':sum(d['detector']=='OK' for d in camera_results),'detector_failed_calls':sum(d['detector']=='FAILED' for d in camera_results),'detections':sum(d.get('detections',0) for d in camera_results),'relative_depth_inferences':sum(len(r['relative_depth_envelopes']) for r in rows),'anchor_accepted':sum(d['state']=='ACCEPTED' for d in depth_results),'anchor_rejected':sum(d['state']=='REJECTED' for d in depth_results),'anchor_failed':sum(d['state']=='FAILED' for d in depth_results),'bev_valid_frames':sum(r['bev_envelope'] is not None and r['bev_envelope']['status']=='VALID' for r in rows),'bev_unknown_invariant_violations':sum(r['bev_invariant_violations'] for r in rows),'latency_p95_ms':{k:float(np.percentile([r['timing_ms'][k] for r in rows],95)) for k in ('detection','depth','slam','bev','total')},'pose_threshold_pass':bool(good/max(n,1)>=gate['minimum_frame_success'] and rec.meta['complete'] and n>=gate.get('frames',1) and max((r['slam_diagnostics']['loop_count'] for r in rows),default=0)>=gate.get('minimum_loops',0) and (not ep or float(np.sqrt(np.mean(np.square(ep))))<=gate.get('maximum_unaligned_translation_rmse_m',float('inf'))) and (not ea or float(np.sqrt(np.mean(np.square(ea))))<=gate.get('maximum_rotation_rmse_deg',float('inf')))),'gate':gate,'scientific_validation':False,'carla_acceptance_gate':False,'notes':'No detection labels or reference depth in this four-camera recording format; pose only ground truth. Camera-model smoke does not establish accuracy. CARLA acceptance is a separate 20-run gate.'}

def carla_gate(result,rec,cfg):
    """Apply the previously frozen four-camera CARLA localization gate unchanged."""
    mount=rec.meta['metadata'].get('mount_error_max')
    return bool(rec.meta['source']=='carla_recorded' and rec.meta['complete'] and result['frames_expected']>=cfg['minimum_frames'] and result['travel_m']>=cfg['minimum_travel_m'] and result['success_fraction']>=cfg['minimum_success_rate'] and result['coverage']>=cfg['minimum_success_rate'] and result['dual_pair_frame_fraction']>=cfg['minimum_dual_pair_frame_fraction'] and mount is not None and mount<=1e-3)


def run(record_path,out,cfg,gate,*,profile='hybrid',approved=False,preview_stride=1):
    out=Path(out);out.mkdir(parents=True,exist_ok=False);(out/'preview').mkdir();rec=Recording(record_path);cv2.setNumThreads(1);cv2.setRNGSeed(123)
    p=HybridPipeline(rec.rig,run_id=out.parent.name,source=rec.meta['source'],**factory(cfg,approved=approved,profile=profile));rows=[]
    for i,(seq,t,im) in enumerate(rec.observations()):
        r,art=p.step(seq,t,im);rows.append(r)
        if i%preview_stride==0 or i==len(rec.meta['frames'])-1:save_preview(out/'preview',seq,im,art)
        if i%10==0:print(f'{profile} {i+1}/{len(rec.meta["frames"])} {r["slam_state"]}',flush=True)
    # Estimation finished; now evaluate the independently recorded truth.
    result=metrics(rec,rows,gate,profile);p.slam.save_map(out/'map');write_json(out/'frames.json',rows);write_json(out/'metrics.json',result)
    flat=[{'seq':r['seq'],'stamp_ns':r['stamp_ns'],'state':r['slam_state'],'position_error_m':r.get('position_error_m'),'rotation_error_deg':r.get('rotation_error_deg'),'success':r['success'],**r['timing_ms']} for r in rows]
    with (out/'metrics_frames.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=flat[0]);w.writeheader();w.writerows(flat)
    env={'python':platform.python_version(),'opencv':cv2.__version__,'numpy':np.__version__,'platform':platform.platform(),'profile':profile,'config_sha256':hashlib.sha256(json.dumps(cfg,sort_keys=True).encode()).hexdigest()}
    if profile=='hybrid':
        import torch;env.update(torch=torch.__version__,cuda_available=torch.cuda.is_available(),torch_threads=torch.get_num_threads())
    write_json(out/'environment.json',env);return result

def make_synthetic(out,case):
    rig=Rig();w=Writer(out,rig,'synthetic_analytic',{'generator':'independent_analytic_scene','condition':case['condition'],'seed':case['seed']});gen=turning_sequence if case['condition'] in ('turning','turning_dropout','moving_object') else sequence
    for seq,t,im,T in gen(case['seed'],case['frames'],case['condition'],rig):w.add(seq,t,im,T)
    w.close()

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--record');g.add_argument('--synthetic',choices=['nominal','stress']);p.add_argument('--out',required=True);p.add_argument('--profile',choices=['classical','hybrid'],default='hybrid');p.add_argument('--config',default=str(ROOT/'configs/research/hybrid_profile.json'));p.add_argument('--approve-local-models',action='store_true');p.add_argument('--preview-stride',type=int,default=3);a=p.parse_args();cfg=json.loads(Path(a.config).read_text());gates=json.loads((ROOT/'configs/research/hybrid_pilot_gate.json').read_text());out=Path(a.out)
    if a.preview_stride<1:raise ValueError('preview stride')
    if a.synthetic:
        case=gates[a.synthetic];rec=out/'record';make_synthetic(rec,case)
    else:
        rec=Path(a.record);metadata=Recording(rec).meta['metadata'];case=gates['nominal'] if metadata.get('condition')=='clear' else gates['stress']
    print(json.dumps(run(rec,out/'results',cfg,case,profile=a.profile,approved=a.approve_local_models,preview_stride=a.preview_stride),indent=2))
if __name__=='__main__':main()
