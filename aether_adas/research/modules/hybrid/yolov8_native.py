"""Independent fixed-graph inference for the supplied YOLOv8n COCO checkpoint.
Weights are supplied by the user; no training or upstream implementation parity claim.
Only tensor-only safetensors are admitted to this runtime. Original checkpoint
conversion is a separate, checksum-locked offline tool. Third-party license terms apply.
"""
import torch
from torch import nn
from torch.nn import functional as F


class Conv(nn.Module):
    def __init__(self,ci,co,k=1,s=1):
        super().__init__();self.conv=nn.Conv2d(ci,co,k,s,k//2,bias=False);self.bn=nn.BatchNorm2d(co,eps=.001,momentum=.03);self.act=nn.SiLU()
    def forward(self,x):return self.act(self.bn(self.conv(x)))


class Residual(nn.Module):
    def __init__(self,c,shortcut):
        super().__init__();self.cv1=Conv(c,c,3);self.cv2=Conv(c,c,3);self.shortcut=shortcut
    def forward(self,x):
        y=self.cv2(self.cv1(x));return x+y if self.shortcut else y


class SplitMerge(nn.Module):
    def __init__(self,ci,co,n,shortcut=False):
        super().__init__();c=co//2;self.cv1=Conv(ci,2*c);self.m=nn.ModuleList(Residual(c,shortcut) for _ in range(n));self.cv2=Conv((2+n)*c,co)
    def forward(self,x):
        a,b=self.cv1(x).chunk(2,dim=1);parts=[a,b]
        for block in self.m:parts.append(block(parts[-1]))
        return self.cv2(torch.cat(parts,dim=1))


class PyramidPool(nn.Module):
    def __init__(self,ci,co):
        super().__init__();self.cv1=Conv(ci,ci//2);self.cv2=Conv(ci*2,co);self.m=nn.MaxPool2d(5,1,2)
    def forward(self,x):
        a=self.cv1(x);b=self.m(a);c=self.m(b);d=self.m(c);return self.cv2(torch.cat([a,b,c,d],1))


class Concat(nn.Module):
    def forward(self,x):return torch.cat(x,dim=1)


class DistributionExpectation(nn.Module):
    def __init__(self):
        super().__init__();self.conv=nn.Conv2d(16,1,1,bias=False)
    def forward(self,x):
        b,_,n=x.shape;prob=x.reshape(b,4,16,n).transpose(1,2).softmax(dim=1)
        return self.conv(prob).reshape(b,4,n)


class Detect(nn.Module):
    def __init__(self):
        super().__init__();self.cv2=nn.ModuleList(nn.Sequential(Conv(c,64,3),Conv(64,64,3),nn.Conv2d(64,64,1)) for c in (64,128,256));self.cv3=nn.ModuleList(nn.Sequential(Conv(c,80,3),Conv(80,80,3),nn.Conv2d(80,80,1)) for c in (64,128,256));self.dfl=DistributionExpectation()
    def forward(self,features):
        out=[]
        for i,(x,stride) in enumerate(zip(features,(8,16,32))):
            b,_,h,w=x.shape;dist=self.dfl(self.cv2[i](x).reshape(b,64,-1));probs=self.cv3[i](x).reshape(b,80,-1).sigmoid()
            yy,xx=torch.meshgrid(torch.arange(h,device=x.device,dtype=x.dtype)+.5,torch.arange(w,device=x.device,dtype=x.dtype)+.5,indexing='ij');a=torch.stack([xx.flatten(),yy.flatten()])[None]
            lo=a-dist[:,:2];hi=a+dist[:,2:];center=(hi+lo)*(.5*stride);extent=(hi-lo)*stride
            out.append(torch.cat([center,extent,probs],dim=1))
        return torch.cat(out,dim=2)


class FixedYoloV8n(nn.Module):
    """Fixed known 23-layer backbone/PAN/head for the supplied early YOLOv8n model.
    No YAML eval, dynamic imports, arbitrary checkpoint graphs or training hooks.
    """
    def __init__(self):
        super().__init__();self.model=nn.ModuleList([
            Conv(3,16,3,2),Conv(16,32,3,2),SplitMerge(32,32,1,True),Conv(32,64,3,2),SplitMerge(64,64,2,True),Conv(64,128,3,2),SplitMerge(128,128,2,True),Conv(128,256,3,2),SplitMerge(256,256,1,True),PyramidPool(256,256),
            nn.Upsample(scale_factor=2,mode='nearest'),Concat(),SplitMerge(384,128,1),nn.Upsample(scale_factor=2,mode='nearest'),Concat(),SplitMerge(192,64,1),Conv(64,64,3,2),Concat(),SplitMerge(192,128,1),Conv(128,128,3,2),Concat(),SplitMerge(384,256,1),Detect()])
    def forward(self,x):
        if x.ndim!=4 or x.shape[1]!=3 or x.shape[-1]%32 or x.shape[-2]%32:raise ValueError('NCHW RGB input; spatial dimensions divisible by 32')
        out=[];routes={11:6,14:4,17:12,20:9}
        for i,l in enumerate(self.model):
            if i in routes:x=l([x,out[routes[i]]])
            elif i==22:x=l([out[j] for j in (15,18,21)])
            else:x=l(x)
            out.append(x)
        return x
