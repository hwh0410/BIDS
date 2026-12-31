"""Audit nine official snapshots. Raw and detailed outputs remain gitignored.
Requires Python 3.10+ and Poppler pdftotext for the approval PDF archive.
"""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from bids.spatial import COUNTIES, ALIASES

# Prefix, government dataset ID, provider. Exactly one match per source.
SOURCES = {
    'national_month': ('再生能源裝(設)置容量月資料', '160061', '經濟部能源署'),
    'national_year': ('再生能源裝(設)置容量年資料', '163718', '經濟部能源署'),
    'sites': ('台灣電力公司再生能源各場址資料', '17141', '台灣電力股份有限公司'),
    'fit': ('台灣電力公司各縣市再生能源別購入情形', '29936', '台灣電力股份有限公司'),
    'chiayi': ('嘉義市公有廳舍太陽能光電屋頂建置地點及發電量', '52424', '嘉義市政府'),
    'station_month': ('台灣電力公司太陽光電發電量及平均單位裝置容量每日發電量統計表', '29938', '台灣電力股份有限公司'),
    'wind_approval': ('經濟部能源署_各年度各縣市風力發電設備設置容量統計表', '85762', '經濟部能源署'),
    'generation': ('發電量月資料', '112650', '經濟部能源署'),
    'pv_approval': ('經濟部能源署_各年度各縣市太陽光電發電設備同意備案核准情形', '16423', '經濟部能源署'),
}
TECH = ('pv', 'onshore_wind', 'offshore_wind')
def check(condition, message):
    if not condition:
        raise ValueError(message)

def num(s, *, dash=False):
    if dash and s.strip() == '-':
        return None
    v = D(s.replace(',', '').strip())
    check(v.is_finite() and v >= 0, 'negative/nonfinite value')
    return v

def county(s):
    s = re.sub(r'\s*\(馬祖\)$', '', s.strip()); s = ALIASES.get(s, s)
    check(s in COUNTIES, 'unknown county: '+s)
    return s

def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        r = csv.DictReader(f)
        check(r.fieldnames and len(set(r.fieldnames)) == len(r.fieldnames), 'invalid header')
        rows = list(r)
        check(all(None not in x and None not in x.values() for x in rows), 'ragged CSV')
        return rows

def record(year, region, tech, cap, scope, source, row):
    return dict(year=year, county=region, county_code=COUNTIES[region],
                technology=tech, capacity_mw=cap, scope=scope, source_id=source, raw_row=row)

def fit_records(rows):
    out, seen = [], set()
    for i,r in enumerate(rows,2):
        if not r['年度'] and r['縣市']=='各年度資料皆統計至12月底':
            continue
        y=int(r['年度'])+1911
        c='臺中市' if y==2014 and r['縣市']=='台中縣' else county(r['縣市'])
        check((y,c) not in seen,'duplicate FIT county/year')
        seen.add((y,c))
        for tech,zh in [('pv','太陽光電'),('wind_unsplit','風力')]:
            a=record(y,c,tech,num(r[zh+'躉購容量(KW)'])/1000,'tp_fit_purchased', 'fit',i)
            a['region_quality']='legacy_label_assumed_current_county' if r['縣市']=='台中縣' else 'official_county_label'
            a['purchased_energy_mwh']=num(r[zh+'本年累計購電度數(度)'])/1000
            out.append(a)
    for y in {x[0] for x in seen}:
        check({c for yy,c in seen if yy==y}==set(COUNTIES),'missing FIT county')
    return out

def weights(records):
    groups=defaultdict(list)
    for r in records:
        groups[(r['year'],r['technology'],r['scope'])].append(r)
    out=[]
    for key,rs in sorted(groups.items()):
        total=sum(r['capacity_mw'] for r in rs if r['capacity_mw'] is not None)
        for r in sorted(rs,key=lambda x:x['county_code']):
            out.append(dict(r,weight=(r['capacity_mw']/total if total and r['capacity_mw'] is not None else None),
                            denominator_mw=total,weight_quality='within_source_scope_only'))
    return out

def national(rows, annual):
    result={}; key='西元年' if annual else '日期(年/月)'
    prefix='再生能源發電裝置容量_' if annual else '再生能源發電裝置_'
    suffix='(統計數值)' if annual else '(數值)'
    for i,r in enumerate(rows,2):
        check(r['單位']=='千瓩','national unit')
        period=r[key]
        check(period not in result,'duplicate national period')
        if annual: check(re.fullmatch(r'\d{4}',period),'year format')
        else: datetime.strptime(period,'%Y%m')
        vals={t:num(r[prefix+zh+suffix]) for t,zh in zip(TECH,['太陽光電','風力_陸域','風力_離岸'])}
        vals['wind_unsplit']=num(r[prefix+'風力_小計'+suffix])
        check(abs(vals['wind_unsplit']-vals['onshore_wind']-vals['offshore_wind'])<=D('0.001'),'wind subtotal mismatch')
        result[period]=vals
    return result

def wind_approvals(rows):
    out=[]; totals={}; seen=set()
    for i,r in enumerate(rows,2):
        if not r['民國年'].isdigit():
            check('備註' in r['民國年'] or not r['民國年'],'unexpected approval footer')
            continue
        y=int(r['民國年'])+1911
        for t,zh in [('onshore_wind','陸域風力'),('offshore_wind','離岸風力')]:
            cap=num(r[zh+'_裝置容量(kW)'],dash=True)
            cap=cap/1000 if cap is not None else None
            if r['縣市']=='總計': totals[y,t]=cap;continue
            c=county(r['縣市'])
            check(r['縣市代碼'].zfill(5)==COUNTIES[c],'county code mismatch')
            check((y,c,t) not in seen,'duplicate approval')
            seen.add((y,c,t))
            out.append(record(y,c,t,cap,'approval_flow_not_installed','wind_approval',i))
    check(any('實際完工併網' in r['縣市'] for r in rows),'missing scope note')
    for key,v in totals.items():
        subset=[r for r in out if (r['year'],r['technology'])==key]
        check(len(subset)==22,'wind county coverage')
        check(abs(sum(r['capacity_mw'] or 0 for r in subset)-(v or 0))<=D('0.001'),'approval subtotal')
    return out

def pdf_approvals(path):
    out=[]; checks=[]; months=[]
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as tmp:
        for member in sorted(z.namelist()):
            match=re.fullmatch(r'(\d{3})年度各縣市太陽光電發電設備同意備案核准情形\.pdf',member)
            check(match is not None,'unexpected archive member')
            y=int(match[1])+1911
            check(z.getinfo(member).file_size<10_000_000,'oversize PDF')
            p=Path(tmp)/'source.pdf'; p.write_bytes(z.read(member))
            text=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True)
            check('實際完工併網' in text,'missing PV approval scope note')
            found={}; totals=[]; seen_months=set()
            for line in text.splitlines():
                parts=line.split()
                if not parts: continue
                c=parts[0]
                if c not in COUNTIES and c!='總計': continue
                # Second half includes 6 monthly pairs and annual total pair.
                if len(parts) not in (13,15): continue
                if c!='總計':
                    start=1 if len(parts)==13 else 7
                    for offset in range(6):
                        m=start+offset; key=(c,m)
                        check(key not in seen_months,'duplicate PDF month')
                        seen_months.add(key)
                        count=num(parts[1+2*offset],dash=True); kw=num(parts[2+2*offset],dash=True)
                        months.append(dict(period=f'{y}{m:02d}',county=c,county_code=COUNTIES[c],
                                           approved_cases=count,approved_capacity_mw=kw/1000 if kw is not None else None,
                                           scope='approval_flow_not_installed',source_id='pv_approval',raw_member=member))
                if len(parts)!=15: continue
                val=num(parts[-1],dash=True)
                if c=='總計': totals.append(val);continue
                check(c not in found,'duplicate annual PDF county')
                found[c]=val
                out.append(record(y,c,'pv',val/1000 if val is not None else None,
                                  'approval_flow_not_installed','pv_approval',member))
            check(set(found)==set(COUNTIES) and len(totals)==1 and len(seen_months)==264,'PDF annual table incomplete '+member)
            delta=sum(v or 0 for v in found.values())-(totals[0] or 0)
            check(abs(delta)<=D('0.2'),'PDF total mismatch '+member)
            checks.append(dict(year=y,member=member,reported_kw=totals[0],difference_kw=delta))
    return out,checks,months

def site_audit(rows):
    totals=defaultdict(D); reported={}; grouped=defaultdict(D); seen=set(); detail=[]
    lookup={'太陽能/Solar':'pv','陸域風力/Onshore Wind':'onshore_wind','離岸風力/Offshore Wind':'offshore_wind','地熱/Geothermal':'geothermal'}
    sub={'太陽光電小計':'pv','陸域風力小計':'onshore_wind','離岸風力小計':'offshore_wind','地熱小計':'geothermal'}
    for i,r in enumerate(rows,2):
        cap=num(r['裝置容量(瓩)/Installed Capacity(kW)'])/1000
        t=r['能源別/Type of Energy']; sid=r['發電站編號/Number of The Power Station']
        if not t: reported[sub[sid]]=cap;continue
        t=lookup[t]; site=r['場址編號/Number of the Site']; key=(t,site)
        check(key not in seen,'duplicate technology/site');seen.add(key)
        status=r['申設狀態/Application Status'];addr=r['地址/Address'].replace('台','臺')
        matches=[c for c in COUNTIES if addr.startswith(c)]
        region=matches[0] if len(matches)==1 else None
        totals[t]+=cap;grouped[t,status,region]+=cap
        detail.append(dict(source_id='sites',raw_row=i,technology=t,site_id=site,
                           county=region,capacity_mw=cap,status=status,location_quality='address_only_no_verified_coordinates',
                           commissioning_date=None))
    # Published subtotals may be rounded to whole kW, retain discrepancies.
    return detail,[dict(technology=t,listed_mw=v,reported_mw=reported[t],difference_mw=v-reported[t]) for t,v in totals.items()],[
        dict(technology=t,status=s,county=c,capacity_mw=v) for (t,s,c),v in grouped.items()]

def station_audit(rows):
    groups=defaultdict(list)
    for i,r in enumerate(rows,2):
        period=f"{int(r['年度/Year']):04d}{int(r['月份/Month']):02d}"
        datetime.strptime(period,'%Y%m')
        name=r['發電站名稱/Name of The Power Station']
        cap=num(r['裝置容量(瓩)/Installed Capacity(kW)'])
        energy=num(r['發電量(度)/Power Generation(kWh)'])
        daily=num(r['平均單位裝置容量每日發電量/Average of Each Unit Power Generatioon Per Day'])
        groups[period,name].append(dict(period=period,station=name,capacity_mw=cap/1000,
                                       generation_mwh=energy/1000,daily_kwh_per_kw=daily,raw_row=i))
    dup=[dict(period=k[0],raw_rows=[r['raw_row'] for r in v]) for k,v in groups.items() if len(v)>1]
    return [v[0] for v in groups.values() if len(v)==1],dup

def write_csv(path,rows):
    check(bool(rows),'empty output')
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def json_out(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')

def run(raw,output):
    output.mkdir(parents=True,exist_ok=True)
    manifest={}; files={}; data={}
    for k,(prefix,ds,provider) in SOURCES.items():
        paths=list(raw.glob(prefix+'*'+('.zip' if k=='pv_approval' else '.csv')))
        check(len(paths)==1,'expected one source: '+k)
        p=paths[0];files[k]=p
        manifest[k]=dict(filename=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size,
                         source_url='https://data.gov.tw/dataset/'+ds,provider=provider,
                         data_kind='official_user_supplied_snapshot',retrieved_at=None)
        if k!='pv_approval':
            data[k]=csv_rows(p);manifest[k]['raw_data_rows']=len(data[k])
        manifest[k]['license_url']='https://data.gov.tw/license'
    fit=fit_records(data['fit']); weighted=weights(fit)
    annual=national(data['national_year'],True);monthly=national(data['national_month'],False)
    comparisons=[]
    for y,t in sorted({(r['year'],r['technology']) for r in fit}):
        a=annual[str(y)][t]; rs=[r for r in fit if (r['year'],r['technology'])==(y,t)]
        v=sum(r['capacity_mw'] for r in rs)
        comparisons.append(dict(year=y,technology=t,fit_mw=v,national_mw=a,coverage_pct=v/a*100,
                                residual_mw=a-v,status='NOT_COMPARABLE_DIFFERENT_SCOPE'))
    revisions=[]
    for y in sorted(annual):
        if y+'12' in monthly:
            for t in TECH+('wind_unsplit',):
                a,m=annual[y][t],monthly[y+'12'][t]
                revisions.append(dict(year=y,technology=t,annual_mw=a,december_mw=m,difference_mw=a-m,
                                      status='PASS' if abs(a-m)<=D('0.001') else 'REVIEW_REVISION'))
    wind=wind_approvals(data['wind_approval']);pv,pdfchecks,pvmonths=pdf_approvals(files['pv_approval'])
    sites,sitechecks,sitegroup=site_audit(data['sites'])
    # Separate licensed/registered site subset; not a national estimate.
    valid=[r for r in sitegroup if r['status'] in ('取得電業執照','取得設備登記') and r['county'] and r['technology'] in TECH]
    agg=defaultdict(D)
    for r in valid: agg[r['technology'],r['county']]+=r['capacity_mw']
    siteweights=[dict(technology=t,county=c,capacity_mw=v,weight=v/sum(w for (tt,cc),w in agg.items() if tt==t),scope='tp_listed_licensed_registered_snapshot_only') for (t,c),v in sorted(agg.items())]
    chi=[]
    for i,r in enumerate(data['chiayi'],2):
        check(r['kW']=='kW' and r['度']=='度','Chiayi units')
        dt=datetime.strptime(r['台電併聯日期'],'%Y/%m/%d').date()
        chi.append(dict(raw_row=i,site_id=r['序號'],county='嘉義市',capacity_mw=num(r['總裝置容量'])/1000,
                        commissioning_date=str(dt),cumulative_generation_mwh=num(r['各案場累計發電量'])/1000))
    check(len({r['site_id'] for r in chi})==len(chi),'duplicate Chiayi ID')
    station,duplicates=station_audit(data['station_month'])
    generation={}
    for r in data['generation']:
        check(r['單位']=='百萬度','generation unit');p=r['日期(年/月)']
        check(p not in generation,'duplicate generation period')
        generation[p]={t:num(r[f'全國發電量_再生能源_{zh}(數值)'])*1000 for t,zh in [('pv','太陽光電'),('wind_unsplit','風力')]}
    check(set(generation)==set(monthly),'national month alignment')
    month_indices=sorted(int(p[:4])*12+int(p[4:]) for p in monthly)
    check(month_indices==list(range(month_indices[0],month_indices[-1]+1)),'national month gaps')
    natrows=[dict(period=p,technology=t,capacity_mw=v,generation_mwh=generation[p].get(t)) for p,vals in sorted(monthly.items()) for t,v in vals.items()]
    for name,rows in [('county_fit_weights',weighted),('national_comparison',comparisons),('annual_monthly_check',revisions),
                      ('wind_approval',wind),('pv_approval',pv),('pv_approval_month',pvmonths),('national_month',natrows),('site_detail',sites),
                      ('chiayi_detail',chi),('station_month',station),('site_county_status',sitegroup),('site_subset_weights',siteweights)]:
        write_csv(output/(name+'.csv'),rows)
    manifest['pv_approval']['pdf_count']=len(pdfchecks)
    json_out(output/'manifest.json',manifest)
    summary=dict(fit_years=sorted({r['year'] for r in fit}),fit_records=len(fit),
                 national_month_range=[min(monthly),max(monthly)],national_year_range=[min(annual),max(annual)],
                 national_latest={t:monthly[max(monthly)][t] for t in TECH+('wind_unsplit',)},
                 annual_monthly_review=sum(r['status']!='PASS' for r in revisions),annual_monthly_count=len(revisions),
                 wind_approval_years=sorted({r['year'] for r in wind}),wind_approval_rows=len(wind),
                 pdf_checks=pdfchecks,pv_approval_month_rows=len(pvmonths),site_count=len(sites),site_checks=sitechecks,
                 chiayi_count=len(chi),chiayi_capacity_mw=sum(r['capacity_mw'] for r in chi),
                 chiayi_date_range=[min(r['commissioning_date'] for r in chi),max(r['commissioning_date'] for r in chi)],
                 station_month_range=[min(r['period'] for r in station),max(r['period'] for r in station)],
                 station_month_accepted=len(station),station_duplicate_groups=duplicates)
    json_out(output/'audit.json',summary)
    y=max(r['year'] for r in weighted)
    for t in ('pv','wind_unsplit'):
        rs=[r for r in weighted if r['year']==y and r['technology']==t]
        # Scope-specific figure; no fabricated geographic coordinates.
        from xml.sax.saxutils import escape
        rows=sorted(rs,key=lambda r:r['capacity_mw'],reverse=True)
        height=125+28*len(rows);maxcap=max(r['capacity_mw'] for r in rows)
        lines=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height}" role="img">',
               '<rect width="100%" height="100%" fill="white"/>',
               f'<g font-family="Noto Sans CJK TC, sans-serif" fill="#172b3a"><text x="20" y="32" font-size="22">{y} 台電縣市躉購容量 — {"太陽光電" if t=="pv" else "風力（未區分陸離岸）"}</text>',
               f'<text x="20" y="58" font-size="13">官方原始資料 29936｜合計 {sum(r["capacity_mw"] for r in rows):,.2f} MW｜非全國裝置量</text>',
               '<text x="20" y="82" font-size="12">來源：台灣電力股份有限公司；政府資料開放授權條款第1版；BIDS 彙整</text>']
        color='#d99a24' if t=='pv' else '#3285a0'
        for i,r in enumerate(rows):
            pos=98+i*28;w=float(530*r['capacity_mw']/maxcap)
            lines += [f'<text x="20" y="{pos+15}" font-size="14">{escape(r["county"])}</text>',
                      f'<rect x="114" y="{pos}" width="{w:.2f}" height="19" rx="3" fill="{color}"/>',
                      f'<text x="{124+w:.2f}" y="{pos+15}" font-size="13">{r["capacity_mw"]:,.2f} MW ({r["weight"]:.1%})</text>']
        (output/(t+'_county.svg')).write_text('\n'.join(lines+['</g></svg>']),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args();run(args.raw,args.out)
