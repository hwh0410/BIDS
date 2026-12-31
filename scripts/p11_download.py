"""Opt-in official public CSV fetch: raw data remains in gitignored data/raw/."""
import argparse,hashlib,json,sys
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,urlopen
SOURCES={'tp_fit_county':('29936','https://service.taipower.com.tw/data/opendata/apply/file/d007011/001.csv'),
         'tp_sites':('17141','https://service.taipower.com.tw/data/opendata/apply/file/d693002/001.csv')}
def fetch(source,*,opener=urlopen,max_bytes=16*1024*1024):
 if source not in SOURCES:raise ValueError('Non-whitelisted source')
 dataset,url=SOURCES[source]
 request=Request(url,headers={'User-Agent':'BIDS-public-research/0.1','Accept':'text/csv'})
 with opener(request,timeout=30) as response:
  status=getattr(response,'status',200)
  if status!=200:raise OSError(f'HTTP {status}')
  raw=response.read(max_bytes+1)
  if len(raw)>max_bytes:raise ValueError('Too large')
  if not raw or raw.lstrip().lower().startswith(b'<!doctype html'):raise ValueError('Not CSV')
 return raw,{'dataset_id':dataset,'source_id':source,'source_url':url,
             'downloaded_at_utc':datetime.now(timezone.utc).isoformat(),
             'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'http_status':status,
             'validation':'download_only_unverified_schema'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--source',choices=sorted(SOURCES),required=True)
 p.add_argument('--out',required=True);p.add_argument('--max-mib',type=int,default=16);a=p.parse_args()
 if not 1<=a.max_mib<=128:p.error('max-mib must be 1..128')
 if not a.out.replace('\\','/').startswith(('data/raw/','data/private/')):
  p.error('Use ignored data/raw/ or data/private/')
 try:
  raw,manifest=fetch(a.source,max_bytes=a.max_mib*1024*1024)
  path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
  path.with_suffix(path.suffix+'.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
  print(json.dumps(manifest,ensure_ascii=False));return 0
 except (OSError,ValueError) as e:
  print(f'DOWNLOAD UNVERIFIED: {e}',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
