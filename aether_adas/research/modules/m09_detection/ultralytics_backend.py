from .core import Raw

class UltralyticsBackend:
    def __init__(self, model, device='cpu', half=False, local_iou=.7, max_det=300):
        self.model=model; self.device=device; self.half=half; self.local_iou=local_iou; self.max_det=max_det
    def predict(self, images, size, confidence):
        results=self.model.predict(source=list(images),imgsz=size,conf=confidence,iou=self.local_iou,device=self.device,half=self.half,max_det=self.max_det,verbose=False,rect=False)
        if len(results)!=len(images): raise RuntimeError('unexpected YOLO output count')
        output=[]
        for image,r in zip(images,results):
            if tuple(r.orig_shape)!=image.shape[:2]: raise RuntimeError('unexpected original image shape')
            if r.boxes is None: output.append([]); continue
            boxes=r.boxes.xyxy.detach().cpu().numpy(); classes=r.boxes.cls.detach().cpu().numpy(); scores=r.boxes.conf.detach().cpu().numpy()
            output.append([Raw(tuple(map(float,b)),str(r.names[int(c)]),float(s)) for b,c,s in zip(boxes,classes,scores)])
        return output
