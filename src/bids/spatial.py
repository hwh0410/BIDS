"""P1.1: strict county-capacity ETL, QA and capacity weighting; stdlib only."""
import csv, hashlib, html, io, json
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from pathlib import Path

COUNTIES={'臺北市':'63000','新北市':'65000','桃園市':'68000','臺中市':'66000','臺南市':'67000','高雄市':'64000','基隆市':'10017','新竹市':'10018','嘉義市':'10020','新竹縣':'10004','苗栗縣':'10005','彰化縣':'10007','南投縣':'10008','雲林縣':'10009','嘉義縣':'10010','屏東縣':'10013','宜蘭縣':'10002','花蓮縣':'10015','臺東縣':'10014','澎湖縣':'10016','金門縣':'09020','連江縣':'09007'}
ALIASES={'台北市':'臺北市','台中市':'臺中市','台南市':'臺南市','台東縣':'臺東縣'}
SOURCES={'tp_fit_county':{'year':'年度','county':'縣市','capacity':'太陽光電躉購容量(KW)','scope':'tp_fit_purchased_pv'}}
class DataError(ValueError): pass

def normalize(raw, *, source_id, retrieved_at, filename, encoding='utf-8-sig'):
    if source_id not in SOURCES: raise DataError('Unknown or unverified schema')
    try:
        t=datetime.fromisoformat(retrieved_at.replace('Z','+00:00'))
        if t.tzinfo is None: raise ValueError()
    except (ValueError,TypeError): raise DataError('Timestamp must be timezone-aware') from None
    if not filename:raise DataError('Original filename required')
    try: reader=csv.DictReader(io.StringIO(raw.decode(encoding)))
    except UnicodeDecodeError:raise DataError('Decode failure') from None
    src=SOURCES[source_id]
    if not reader.fieldnames or any(src[k] not in reader.fieldnames for k in ('year','county','capacity')):
        raise DataError('Unknown CSV header: verify actual official download')
    rows=[]; errors=[]; seen=set()
    for n,row in enumerate(reader,2):
        try:
            if None in row:raise DataError('Extra CSV columns')
            yy=int((row[src['year']] or '').strip())
            year=yy+1911 if yy<1911 else yy
            if not 2000<=year<=2100:raise DataError('Invalid year')
            name=(row[src['county']] or '').strip(); name=ALIASES.get(name,name)
            if name not in COUNTIES:raise DataError('Unknown county or aggregate total')
            val=(row[src['capacity']] or '').replace(',','').strip()
            if not val or val in ('-','—','NA','N/A'):raise DataError('Missing capacity')
            cap=Decimal(val)
            if not cap.is_finite() or cap<0:raise DataError('Invalid capacity')
            key=(year,COUNTIES[name])
            if key in seen:raise DataError('Duplicate year/county')
            seen.add(key)
            rows.append({'year':year,'county':name,'county_code':COUNTIES[name],
                         'capacity_mw':str(cap/Decimal(1000)),'scope':src['scope'],
                         'source_id':source_id,'raw_row':n})
        except (ValueError,TypeError,InvalidOperation) as exc:
            errors.append({'row':n,'reason':str(exc)})
    rows.sort(key=lambda r:(r['year'],r['county_code']))
    return {'metadata':{'schema_version':'p11.v1','data_kind':'unverified_source_csv',
            'source_id':source_id,'source_scope':src['scope'],'source_filename':filename,
            'retrieved_at':t.isoformat(),'raw_sha256':hashlib.sha256(raw).hexdigest(),
            'unit':'MW','year_semantics':'report_year_not_commissioning_date',
            'n_records':len(rows),'n_errors':len(errors)},'records':rows,'errors':errors}

def aggregate(document,year):
    records=[r for r in document['records'] if r['year']==year]
    total=sum((Decimal(r['capacity_mw']) for r in records),Decimal(0))
    weights=[dict(r,weight=str(Decimal(r['capacity_mw'])/total) if total else None) for r in records]
    return {'year':year,'scope':document['metadata']['source_scope'],'source_id':document['metadata']['source_id'],
            'total_mw':str(total),'n_counties':len(records),'weight_quality':'within_source_scope_only' if total else 'unavailable','weights':weights}

def crosscheck(regional,national_mw,*,national_scope='all_installed_pv',tolerance_pct='5'):
    try: n=Decimal(national_mw); tol=Decimal(tolerance_pct)
    except InvalidOperation:raise DataError('Invalid number') from None
    if not n.is_finite() or n<=0 or not tol.is_finite() or tol<0:raise DataError('Invalid total/tolerance')
    v=Decimal(regional['total_mw']);pct=v/n*100; match=regional['scope']==national_scope
    return {'year':regional['year'],'regional_scope':regional['scope'],'national_scope':national_scope,
            'regional_total_mw':str(v),'national_total_mw':str(n),'coverage_percent':str(pct),
            'same_scope':match,'status':('PASS' if abs(pct-100)<=tol else 'FAIL') if match else 'NOT_COMPARABLE',
            'reason':None if match else 'Different populations; diagnostic coverage, not equality QA'}

def grid_weights(points,*,step_deg='0.25'):
    step=Decimal(step_deg)
    if not step.is_finite() or step<=0 or step>10:raise DataError('Invalid grid interval')
    seen=set();cells={};total=Decimal(0)
    for p in points:
        if p.get('location_quality')!='verified_facility_point':raise DataError('A proxy coordinate is not a facility point')
        ident=p.get('facility_id')
        if not ident or ident in seen:raise DataError('Missing/duplicate facility ID')
        seen.add(ident)
        try: lat=Decimal(str(p['latitude']));lon=Decimal(str(p['longitude']));v=Decimal(str(p['capacity_mw']))
        except (KeyError,InvalidOperation):raise DataError('Bad coordinate/capacity') from None
        if not(Decimal(20)<=lat<=Decimal(27) and Decimal(116)<=lon<=Decimal(124)) or not v.is_finite() or v<0:
            raise DataError('Out-of-range coordinate/capacity')
        y=int((lat/step).to_integral_value(rounding=ROUND_FLOOR))
        x=int((lon/step).to_integral_value(rounding=ROUND_FLOOR))
        cells[(y,x)]=cells.get((y,x),Decimal(0))+v;total+=v
    out=[{'cell_id':f'lat{y}_lon{x}','lat_min':str(y*step),'lon_min':str(x*step),
          'capacity_mw':str(v),'weight':str(v/total) if total else None}
          for (y,x),v in sorted(cells.items())]
    return {'crs':'EPSG:4326','step_deg':str(step),'location_quality':'verified_facility_point',
            'total_mw':str(total),'cells':out}

def svg_bars(regional,*,label='SIMULATED / UNVERIFIED'):
    rows=sorted(regional['weights'],key=lambda r:Decimal(r['capacity_mw']),reverse=True)
    ymax=120+27*len(rows)
    ss=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {ymax}" role="img">',
        '<rect width="100%" height="100%" fill="#fff"/>',
        f'<text x="24" y="30" font-size="18">PV county capacity: {regional["year"]} ({html.escape(regional["scope"])})</text>',
        f'<text x="24" y="53" font-size="13" fill="#b23a37">{html.escape(label)}</text>',
        f'<text x="24" y="78" font-size="13">Dataset sum: {html.escape(regional["total_mw"])} MW (NOT all Taiwan)</text>']
    highest=max([Decimal(r['capacity_mw']) for r in rows],default=Decimal(0))
    for i,r in enumerate(rows):
        pos=94+i*27;v=Decimal(r['capacity_mw']);w=440*float(v/highest) if highest else 0
        ss.extend([f'<text x="24" y="{pos+14}" font-size="12">{html.escape(r["county"])}</text>',
                   f'<rect x="130" y="{pos}" height="18" width="{w:.2f}" fill="#397e9d"/>',
                   f'<text x="{w+146:.2f}" y="{pos+14}" font-size="12">{html.escape(str(v))} MW</text>'])
    return '\n'.join(ss+['</svg>'])

def write_json(path,document):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(document,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
