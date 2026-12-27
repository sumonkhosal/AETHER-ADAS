"""Explicit, local OSM -> OpenDRIVE preparation. No implicit downloads or simulator launch."""
from pathlib import Path
import hashlib, json, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from .recording import write_json

LIMIT=64*1024*1024
WAY_TYPES=('motorway','motorway_link','trunk','trunk_link','primary','primary_link')

def check_osm(path):
    p=Path(path)
    if p.stat().st_size>LIMIT: raise ValueError('OSM extract exceeds 64 MiB limit; crop before import')
    data=p.read_bytes()
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper(): raise ValueError('DTD/entities rejected')
    root=ET.fromstring(data)
    if root.tag!='osm': raise ValueError('expected OSM XML')
    nodes={n.attrib['id'] for n in root.findall('node')}; ways=root.findall('way'); roads=[w for w in ways if any(t.get('k')=='highway' and t.get('v') in WAY_TYPES for t in w.findall('tag'))]
    if not nodes or not roads: raise ValueError('no eligible road geometry')
    missing={n.attrib['ref'] for w in roads for n in w.findall('nd')} - nodes
    if missing: raise ValueError(f'OSM incomplete: {len(missing)} referenced nodes missing')
    return {'sha256':hashlib.sha256(data).hexdigest(),'nodes':len(nodes),'eligible_ways':len(roads),'bytes':len(data),'attribution':'© OpenStreetMap contributors, ODbL https://www.openstreetmap.org/copyright'}

def fetch_corridor(path):
    """One explicit, bounded public OSM query. Respect server usage policies; cache output."""
    path=Path(path)
    if path.exists(): return check_osm(path)
    query='[out:xml][timeout:60];way["highway"~"^('+'|'.join(WAY_TYPES)+')$"](52.20,9.62,52.48,10.67);(._;>;);out body;'
    url='https://overpass-api.de/api/interpreter?'+urllib.parse.urlencode({'data':query})
    req=urllib.request.Request(url,headers={'User-Agent':'AETHER-ADAS-student-research/0.1 (manual corridor export)'})
    path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_suffix('.partial')
    try:
        with urllib.request.urlopen(req,timeout=90) as r:
            data=r.read(LIMIT+1)
        if len(data)>LIMIT: raise ValueError('download exceeds 64 MiB cap')
        tmp.write_bytes(data); info=check_osm(tmp); tmp.replace(path)
    finally:
        if tmp.exists(): tmp.unlink()
    info['source_url']=url; write_json(path.with_suffix('.provenance.json'),info); return info

def require_carla():
    try: import carla
    except ImportError as e: raise RuntimeError('CARLA 0.9.16 client missing; use a compatible separate Python environment') from e
    return carla

def convert_osm(osm_path,xodr_path):
    info=check_osm(osm_path); carla=require_carla(); settings=carla.Osm2OdrSettings(); settings.center_map=False; settings.use_offsets=False
    settings.proj_string='+proj=tmerc +lat_0=52.35 +lon_0=10.10 +k=1 +x_0=0 +y_0=0 +datum=WGS84 +units=m +no_defs'
    settings.set_osm_way_types(list(WAY_TYPES)); settings.generate_traffic_lights=True
    xodr=carla.Osm2Odr.convert(Path(osm_path).read_text(encoding='utf-8'),settings)
    root=ET.fromstring(xodr)
    if root.tag!='OpenDRIVE' or not root.findall('road') or root.find('header/geoReference') is None: raise ValueError('invalid/missing georeferenced OpenDRIVE')
    p=Path(xodr_path); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as fp: fp.write(xodr)
    info.update(xodr_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),roads=len(root.findall('road')),status='converted_not_loaded_or_validated')
    write_json(p.with_suffix('.provenance.json'),info); return info
