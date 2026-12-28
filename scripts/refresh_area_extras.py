#!/usr/bin/env python3
"""Build imd.json, flood.json, broadband.json for one force (see forces.py).
Downloads are large; cache under raw/. Safe to skip in weekly crime refresh if files exist
unless --force. Sources: MHCLG IoD2025, EA RoFRS postcodes, Ofcom Connected Nations.
"""
import csv, json, os, sys, urllib.request, zipfile, io
from collections import defaultdict
from datetime import date

ROOT=os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forces
RAW=forces.RAW_NAT; OUT=forces.OUT
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
UA={'User-Agent':'StreetLens-cambs/1.0 (+https://github.com/krixengg-rgb/streetlens-cambs)'}
DIST_CODES=set(forces.DIST)
DIST_NAMES={v[0] for v in forces.DIST.values()}

def get(url, dest):
    if os.path.exists(dest) and ('--force' not in sys.argv or os.path.getmtime(dest)>__import__('time').time()-12*3600) and os.path.getsize(dest)>1000:
        print('cache', dest); return dest
    print('download', url[:90])
    req=urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r, open(dest,'wb') as f: f.write(r.read())
    return dest

def main():
    force='--force' in sys.argv
    # Skip rebuild if outputs exist and < 40 days old (area datasets update rarely)
    outs=[os.path.join(OUT,n) for n in ('imd.json','flood.json','broadband.json')]
    if not force and all(os.path.exists(f) for f in outs):
        age=min(date.today().toordinal()-date.fromtimestamp(os.path.getmtime(f)).toordinal() for f in outs)
        if age < 40:
            print(f'SKIP_IF_FRESH: area extras are {age} days old; pass --force to rebuild')
            return
    if forces.CFG.get("country") == "Wales":
        # Welsh Index of Multiple Deprivation 2025 (Welsh Government, OGL): ranks and official deciles for the
        # 1,917 LSOAs in Wales. WIMD is ranked within Wales only, so it is not directly comparable with English IMD.
        import zipfile as _zf, re as _re, html as _html
        wp=get('https://www.gov.wales/sites/default/files/statistics-and-research/2025-11/wimd-2025-index-and-domain-ranks-by-small-area.ods', os.path.join(RAW,'wimd2025.ods'))
        x=_zf.ZipFile(wp).read('content.xml').decode()
        i=x.find('table:name="Deciles_quintiles_quartiles"'); j=x.find('</table:table>',i)
        def _cells(r):
            out=[]
            for m in _re.finditer(r'<table:table-cell([^>]*?)(?:/>|>(.*?)</table:table-cell>)',r,_re.S):
                rep=_re.search(r'table:number-columns-repeated="(\d+)"',m.group(1)); txt=_html.unescape(_re.sub('<[^>]+>','',m.group(2) or ''))
                out += [txt]*min(int(rep.group(1)) if rep else 1,20)
            return out
        imd={}
        for r in _re.findall(r'<table:table-row[^>]*>(.*?)</table:table-row>',x[i:j],_re.S):
            c=_cells(r)
            if len(c)>=5 and c[0].startswith('W01') and c[2] in DIST_NAMES:
                imd[c[0]]={'d':int(c[4]),'r':int(c[3])}
        json.dump({'meta':{'source':'Welsh Index of Multiple Deprivation (WIMD) 2025 (Welsh Government)','year':2025,'index':'WIMD','note':'Decile 1 = most deprived 10% of LSOAs in Wales. WIMD ranks areas within Wales only, so it is not directly comparable with the English IMD. LSOA 2021 codes.','generated':date.today().isoformat()},'lsoa':imd}, open(os.path.join(OUT,'imd.json'),'w'), separators=(',',':'))
        print('wimd', len(imd))
    else:
        # IMD 2025 File 1
        imd_path=get('https://assets.publishing.service.gov.uk/media/691dece32c6b98ecdbc500d5/File_1_IoD2025_Index_of_Multiple_Deprivation.xlsx', os.path.join(RAW,'imd2025.xlsx'))
        import openpyxl
        wb=openpyxl.load_workbook(imd_path, read_only=True, data_only=True)
        ws=wb['IMD25'] if 'IMD25' in wb.sheetnames else wb[wb.sheetnames[-1]]
        imd={}; rows=ws.iter_rows(values_only=True); next(rows)
        for r in rows:
            if not r or not r[0]: continue
            if r[2] in DIST_CODES or r[3] in DIST_NAMES:
                imd[r[0]]={'d':int(r[5]),'r':int(r[4])}
        json.dump({'meta':{'source':'English Indices of Deprivation 2025 (MHCLG)','year':2025,'note':'Decile 1 = most deprived 10% of LSOAs in England. LSOA 2021 codes.','generated':date.today().isoformat()},'lsoa':imd}, open(os.path.join(OUT,'imd.json'),'w'), separators=(',',':'))
        print('imd', len(imd))

    # Flood
    flood_zip=get('https://environment.data.gov.uk/api/file/download?fileDataSetId=97781741-2982-4802-af2e-313fe3fd8f7e&fileName=RoFRS_Postcodes_in_Areas_at_Risk.zip', os.path.join(RAW,'flood.zip'))
    with zipfile.ZipFile(flood_zip) as z:
        name=next(n for n in z.namelist() if n.endswith('RoFRS_PostcodesAtRisk.csv'))
        areas=tuple(forces.CFG['pc_areas'])
        with z.open(name) as fh:
            rows=[r for r in csv.DictReader(io.TextIOWrapper(fh, encoding='utf-8-sig')) if forces.in_pc_areas((r['PC'] or '').strip().upper())]
        keep=forces.postcode_filter({(r['PC'] or '').strip().upper().replace(' ','')[:-3] for r in rows})
        if True:
            flood={}
            for row in rows:
                pc=(row['PC'] or '').strip().upper().replace(' ','')
                if not keep(pc): continue
                def gi(k):
                    try: return int(float(row.get(k) or 0))
                    except: return 0
                h,m,l,v=gi('TOT_CNT_High'),gi('TOT_CNT_Medium'),gi('TOT_CNT_Low'),gi('TOT_CNT_VeryLow')
                band='H' if h else 'M' if m else 'L' if l else 'V' if v else None
                if band: flood[pc]={'b':band,'h':h,'m':m,'l':l,'v':v}
    _fmeta={'source':'Environment Agency Risk of Flooding from Rivers and Sea — Postcodes in Areas at Risk','note':'Rivers and sea only. Absent postcode ≈ no property in a mapped flood area.','attribution':'© Environment Agency copyright and/or database right 2026.','generated':date.today().isoformat()}
    if forces.CFG.get("country") == "Wales":
        # the Environment Agency dataset covers England only; Natural Resources Wales publishes flood risk as map
        # layers, not a postcode table, so the flood panel says it is not available for Wales
        flood={}
        _fmeta={'source':'Environment Agency Risk of Flooding from Rivers and Sea (England only)','unavailable':True,'note':'Flood risk by postcode is not shown for Wales: the Environment Agency postcode dataset covers England only, and Natural Resources Wales publishes Welsh flood risk as map layers rather than a postcode table.','generated':date.today().isoformat()}
    json.dump({'meta':_fmeta,'pc':flood}, open(os.path.join(OUT,'flood.json'),'w'), separators=(',',':'))
    print('flood', len(flood))

    # Ofcom Connected Nations, residential postcode coverage. Prefer the Spring 2026 update (January 2026 snapshot);
    # fall back to Spring 2025 if the newer file cannot be fetched.
    OFC_NEW='https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/infrastructure-research/connected-nations-spring-2026/202601_fixed_broadband_coverage_and_full_fibre_take-up-r1.zip?v=422620'
    OFC_OLD='https://www.ofcom.org.uk/siteassets/resources/documents/research-and-data/multi-sector/infrastructure-research/connect-nations-spring-2025/data-downloads/fixed-coverage-postcodes.zip?v=396499'
    orows=[]; label=None
    try:
        zp=get(OFC_NEW, os.path.join(RAW,'ofcom-2026.zip'))
        with zipfile.ZipFile(zp) as z:
            names={n.rsplit('/',1)[-1]:n for n in z.namelist() if '/postcode_res_files_' in n and n.endswith('.csv')}
            for area in forces.CFG['pc_areas']:
                fn=[k for k in names if k.endswith(f'_res_r1_{area}.csv')]
                if not fn: raise RuntimeError('missing '+area)
                with z.open(names[fn[0]]) as fh:
                    orows+=list(csv.DictReader(io.TextIOWrapper(fh, encoding='utf-8-sig')))
        label='Ofcom Connected Nations Spring 2026 fixed coverage (residential), January 2026 snapshot'
    except Exception as ex:
        print('Ofcom 2026 unavailable, falling back to 2025:', ex); orows=[]
        ofcom_zip=get(OFC_OLD, os.path.join(RAW,'ofcom-pc.zip'))
        with zipfile.ZipFile(ofcom_zip) as outer:
            with outer.open('postcode_res_files.zip') as inner_bytes:
                with zipfile.ZipFile(inner_bytes) as inner:
                    for area in forces.CFG['pc_areas']:
                        with inner.open(f'202501_fixed_pc_coverage_res_r01_{area}.csv') as fh:
                            orows+=list(csv.DictReader(io.TextIOWrapper(fh, encoding='utf-8')))
        label='Ofcom Connected Nations Spring 2025 fixed coverage (residential)'
    bb={}; sector=defaultdict(list)
    keep=forces.postcode_filter({r['postcode'].strip().upper().replace(' ','')[:-3] for r in orows})
    for row in orows:
        raw=row['postcode'].strip().upper().replace(' ','')
        if not keep(raw): continue
        try:
            g=float(row['Gigabit availability (% premises)'] or 0)
            s=float(row['SFBB availability (% premises)'] or 0)
        except: continue
        bb[raw]=[round(g),round(s)]
        if len(raw)>=5: sector[raw[:-2]].append((g,s))
    sec_agg={k:[round(sum(x[0] for x in v)/len(v)), round(sum(x[1] for x in v)/len(v))] for k,v in sector.items()}
    json.dump({'meta':{'source':label,'sectorNote':'Sector figures are the simple average of postcode percentages in the sector, not weighted by premises.','fields':['gigabit_pct','sfbb_pct'],'generated':date.today().isoformat()},'pc':bb,'sector':sec_agg}, open(os.path.join(OUT,'broadband.json'),'w'), separators=(',',':'))
    print('broadband', len(bb), 'sectors', len(sec_agg))
    print('OK')

if __name__=='__main__':
    main()
