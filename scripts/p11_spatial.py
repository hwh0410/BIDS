"""CLI for offline-capable, source-constrained P1.1 spatial ETL."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from bids.spatial import normalize,aggregate,crosscheck,grid_weights,svg_bars,write_json
def main():
 p=argparse.ArgumentParser()
 s=p.add_subparsers(dest='cmd',required=True)
 n=s.add_parser('normalize')
 n.add_argument('--input',required=True);n.add_argument('--source',choices=['tp_fit_county'],required=True)
 n.add_argument('--retrieved-at',required=True);n.add_argument('--out',required=True)
 n.add_argument('--encoding',default='utf-8-sig')
 a=s.add_parser('aggregate');a.add_argument('--input',required=True);a.add_argument('--year',type=int,required=True);a.add_argument('--out',required=True)
 a.add_argument('--svg');a.add_argument('--label',default='SIMULATED / UNVERIFIED')
 c=s.add_parser('crosscheck');c.add_argument('--input',required=True);c.add_argument('--national-mw',required=True)
 c.add_argument('--national-scope',default='all_installed_pv');c.add_argument('--out',required=True)
 g=s.add_parser('grid');g.add_argument('--input',required=True);g.add_argument('--step-deg',default='0.25');g.add_argument('--out',required=True)
 q=p.parse_args()
 try:
  if q.cmd=='normalize':
   result=normalize(Path(q.input).read_bytes(),source_id=q.source,retrieved_at=q.retrieved_at,filename=Path(q.input).name,encoding=q.encoding)
  elif q.cmd=='aggregate':
   result=aggregate(json.loads(Path(q.input).read_text(encoding='utf-8')),q.year)
   if q.svg:
    dest=Path(q.svg);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(svg_bars(result,label=q.label),encoding='utf-8')
  elif q.cmd=='crosscheck':
   result=crosscheck(json.loads(Path(q.input).read_text(encoding='utf-8')),q.national_mw,national_scope=q.national_scope)
  else:result=grid_weights(json.loads(Path(q.input).read_text(encoding='utf-8'))['points'],step_deg=q.step_deg)
  write_json(q.out,result)
  print(json.dumps({'cmd':q.cmd,'output':q.out,'errors':len(result.get('errors',[])),
                    'status':result.get('status','DONE')},ensure_ascii=False))
  return int(q.cmd=='normalize' and bool(result['errors']))
 except (OSError,ValueError,TypeError,KeyError) as e:
  print(f'QA ERROR: {e}',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
