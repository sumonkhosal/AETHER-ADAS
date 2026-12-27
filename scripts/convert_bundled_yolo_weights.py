"""Offline conversion for ONLY the exact original bundled YOLOv8n checkpoint.
Not part of runtime. Explicit opt-in; weights_only unpickler + fixed structural
allowlist. No unrestricted pickle or third-party classes are imported/executed.
Run in a disposable, offline, resource-limited environment. weights_only is not a
complete sandbox; the known archive hash is required and not a trust certificate.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path
EXPECTED='f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36'

def convert(src,dst,*,authorized=False):
    if not authorized:raise PermissionError('explicit legacy conversion authorization required')
    src=Path(src);dst=Path(dst)
    if src.suffix!='.pt' or dst.suffix!='.safetensors' or dst.exists():raise ValueError('known PT input, new safetensors output required')
    if src.stat().st_size>10_000_000 or hashlib.sha256(src.read_bytes()).hexdigest()!=EXPECTED:raise ValueError('not the known original AETHER artifact')
    with zipfile.ZipFile(src) as z:
        if sum(i.file_size for i in z.infolist())>15_000_000 or z.testzip() is not None:raise ValueError('unexpected checkpoint ZIP structure')
    from aether_adas.research.core.model_registry import ModelRegistry,ModelRecord,ModelFormat,ModelValidationStatus
    r=ModelRegistry(allowed_root=src.resolve().parent);r.register(ModelRecord('bundled_yolov8n','known-checkpoint','offline-conversion','user-supplied original archive','owner must review AGPL/commercial terms',EXPECTED,ModelFormat.LEGACY_PT_UNSAFE_RESTRICTED,('conversion-only',),512,0,False,ModelValidationStatus.UNVALIDATED,True,src.name));r.require_verified_load('bundled_yolov8n',src,allow_restricted_legacy_format=True)
    import torch
    from safetensors.torch import save_file
    from aether_adas.research.modules.hybrid.yolov8_native import FixedYoloV8n
    from aether_adas.research.modules.hybrid.backends import COCO
    class StructuralModule(torch.nn.Module):pass
    names=('ultralytics.nn.modules.head.Detect','ultralytics.nn.tasks.DetectionModel','ultralytics.nn.modules.conv.Conv','ultralytics.nn.modules.block.SPPF','ultralytics.nn.modules.conv.Concat','ultralytics.nn.modules.block.Bottleneck','ultralytics.nn.modules.block.DFL','ultralytics.nn.modules.block.C2f')
    native=(torch.nn.MaxPool2d,torch.nn.Sequential,torch.nn.Conv2d,torch.nn.ModuleList,torch.nn.Upsample,torch.nn.SiLU,torch.nn.BatchNorm2d)
    with torch.serialization.safe_globals(list(native)+[(StructuralModule,n) for n in names]):
        ckpt=torch.load(src,map_location='cpu',weights_only=True)
    model=ckpt['model'];assert tuple(model.names[i] for i in range(80))==COCO
    # Do NOT execute the deserialized module. Extract tensors and validate shapes against our fixed graph.
    state={k:v.detach().contiguous().clone() for k,v in model.state_dict().items()}
    target=FixedYoloV8n();target.load_state_dict(state,strict=True)
    for k,t in state.items():
        if not torch.isfinite(t).all():raise ValueError('nonfinite weights: '+k)
    assert torch.allclose(state['model.22.dfl.conv.weight'].reshape(-1).float(),torch.arange(16).float())
    dst.parent.mkdir(parents=True,exist_ok=True);save_file(state,str(dst),metadata={'source_sha256':EXPECTED,'architecture':'fixed-yolov8n-coco-early','conversion':'weights_only_structural_allowlist','license':'original checkpoint terms apply'})
    return {'input_sha256':EXPECTED,'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'tensors':len(state),'strict_shape_check':True,'converted_path':str(dst),'bytes':dst.stat().st_size,'upstream_numerical_parity':'not tested'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);p.add_argument('--authorize-legacy-conversion',action='store_true');a=p.parse_args();print(json.dumps(convert(a.input,a.output,authorized=a.authorize_legacy_conversion),indent=2))
if __name__=='__main__':main()
