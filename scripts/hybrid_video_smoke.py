"""Real supplied video samples: neural-only smoke, no metric GT, no SLAM on duplicated views."""
import argparse,json,time
from pathlib import Path
import numpy as np,cv2
from scripts.hybrid_run import ROOT,factory
from aether_adas.research.modules.m09_detection.core import Detector,Config,FrameRef
from aether_adas.research.modules.hybrid.pipeline import conservative_mask
from aether_adas.research.modules.m05_simulation.recording import write_json

def main():
    p=argparse.ArgumentParser();p.add_argument('--videos',required=True);p.add_argument('--out',required=True);p.add_argument('--approve-local-models',action='store_true');a=p.parse_args();cfg=json.loads((ROOT/'configs/research/hybrid_profile.json').read_text());f=factory(cfg,approved=a.approve_local_models);det=Detector(f['detector_backend'],Config(mode='full',full_size=640,confidence=.25));dep=f['relative_depth_backend'];out=Path(a.out);out.mkdir(parents=True,exist_ok=False);rows=[]
    for i,v in enumerate(sorted(Path(a.videos).glob('*.mp4'))):
        c=cv2.VideoCapture(str(v));ok,im=c.read();c.release()
        if not ok:rows.append({'video':v.name,'status':'decode_failed'});continue
        t=time.perf_counter();r=det.detect(im,FrameRef('single','0',0));t1=time.perf_counter();depth=dep.infer(im);t2=time.perf_counter();m=conservative_mask(r.detections,im.shape[:2]);draw=im.copy()
        for d in r.detections:
            x,y,X,Y=map(int,d.box);cv2.rectangle(draw,(x,y),(X,Y),(0,210,255),2);cv2.putText(draw,f'{d.label} {d.score:.2f}',(x,max(y-3,15)),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,210,255),2)
        mask=draw.copy();mask[m.reject_mask]=(0,0,180);mask=cv2.addWeighted(draw,.6,mask,.4,0);d=cv2.applyColorMap(np.uint8(np.clip(depth/max(float(np.percentile(depth,95)),1e-6),0,1)*255),cv2.COLORMAP_TURBO)
        for key,image in [('rgb',im),('detection',draw),('mask',mask),('relative',d)]:cv2.imwrite(str(out/f'{i}_{key}.jpg'),cv2.resize(image,(640,360)))
        rows.append({'video':v.name,'status':'inference_completed','frame':0,'image_shape':list(im.shape),'detection_count':len(r.detections),'detections':[{'label':d.label,'score':d.score,'box':list(d.box)} for d in r.detections],'mask_fraction':float(m.reject_mask.mean()),'relative_depth_min':float(depth.min()),'relative_depth_max':float(depth.max()),'detector_ms':(t1-t)*1000,'depth_ms':(t2-t1)*1000,'file_prefix':str(i),'metric_validity':'RELATIVE_SCALE','accuracy_evaluated':False})
    write_json(out/'results.json',{'source':'owner_supplied_original_video_first_frames','evidence':'model smoke only; no labels or stereo calibration','rows':rows,'model_hashes':{'yolo':cfg['detector']['sha256'],'depth':cfg['depth']['sha256']}})
    print([(r['video'],r.get('detection_count')) for r in rows])
if __name__=='__main__':main()
