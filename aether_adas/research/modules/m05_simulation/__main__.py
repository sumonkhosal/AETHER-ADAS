"""Local CLI for the AETHER portfolio research pilot."""
import argparse,json,sys
from pathlib import Path
from .synthetic import generate
from .pipeline import run
from .map_import import fetch_corridor,convert_osm,check_osm

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    q=sub.add_parser('synthetic'); q.add_argument('--out',required=True,type=Path); q.add_argument('--seed',type=int,default=42); q.add_argument('--frames',type=int,default=12); q.add_argument('--condition',choices=('clear','dim','blur','blackout'),default='clear')
    q=sub.add_parser('replay'); q.add_argument('--recording',required=True,type=Path); q.add_argument('--out',required=True,type=Path); q.add_argument('--depth-stride',type=int,default=4); q.add_argument('--num-disparities',type=int,default=48)
    q=sub.add_parser('fetch-map'); q.add_argument('--out',required=True,type=Path)
    q=sub.add_parser('check-map'); q.add_argument('--osm',required=True,type=Path)
    q=sub.add_parser('convert-map'); q.add_argument('--osm',required=True,type=Path); q.add_argument('--xodr',required=True,type=Path)
    q=sub.add_parser('capture'); q.add_argument('--out',required=True,type=Path); q.add_argument('--dedicated-server',action='store_true'); q.add_argument('--autopilot',action='store_true'); q.add_argument('--port',type=int,default=2000); q.add_argument('--town',default='Town03'); q.add_argument('--xodr',type=Path); q.add_argument('--start',type=float,nargs=2,metavar=('LAT','LON')); q.add_argument('--goal',type=float,nargs=2,metavar=('LAT','LON')); q.add_argument('--frames',type=int,default=100); q.add_argument('--seed',type=int,default=42); q.add_argument('--weather',choices=('clear','rain','fog','night'),default='clear')
    a=p.parse_args(); command=a.command
    try:
        if command=='synthetic': result={'recording':str(generate(a.out,a.seed,a.frames,a.condition))}
        elif command=='replay': result=run(a.recording,a.out,a.depth_stride,a.num_disparities)
        elif command=='fetch-map': result=fetch_corridor(a.out)
        elif command=='check-map': result=check_osm(a.osm)
        elif command=='convert-map': result=convert_osm(a.osm,a.xodr)
        elif command=='capture':
            from .carla_adapter import capture
            kw=vars(a).copy(); kw.pop('command'); result={'recording':str(capture(**kw))}
        print(json.dumps(result,indent=2,allow_nan=False)); return 0
    except (ValueError,RuntimeError,OSError) as exc:
        print(f'BLOCKED: {exc}',file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
