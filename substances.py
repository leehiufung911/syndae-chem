# Copyright (c) 2026 Kevin Lee
# SPDX-License-Identifier: MIT

"""Find structures extracted from tables, names or drawings. Python 3.10+, no network."""
import argparse
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parent

def link(ref):
    if ref == '10.21767/2470-9905.100018':
        return 'https://hal.science/hal-01432803'
    if ref.startswith('10.'):
        return 'https://doi.org/' + quote(ref, safe='/')
    if re.fullmatch(r'PMC[0-9]+', ref):
        return 'https://pmc.ncbi.nlm.nih.gov/articles/' + ref + '/'
    if re.fullmatch(r'caltech_thesis_[0-9]+', ref):
        return 'https://thesis.library.caltech.edu/' + ref.split('_')[-1] + '/'
    return None

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smiles', help='Exact stored SMILES. Use --canonical to normalize a query with RDKit.')
    parser.add_argument('--canonical', action='store_true')
    parser.add_argument('--paper','--doi',help='DOI, supplement DOI or source identifier')
    parser.add_argument('--method', choices=['string','name','drawing'])
    parser.add_argument('--limit',type=int,default=10)
    parser.add_argument('--offset',type=int,default=0)
    a = parser.parse_args()
    if not a.smiles and not a.paper:parser.error('Specify --paper or --smiles or both.')
    if not 1 <= a.limit <= 100 or a.offset < 0:parser.error('Use --limit 1 to 100 and nonnegative --offset.')
    if a.canonical:
        if not a.smiles:parser.error('--canonical requires --smiles.')
        try:from rdkit import Chem
        except ImportError:parser.error('Install RDKit for --canonical, or use the stored SMILES.')
        mol=Chem.MolFromSmiles(a.smiles)
        if mol is None:parser.error('Invalid SMILES.')
        a.smiles=Chem.MolToSmiles(mol)
    path=ROOT/'substances.sqlite'
    if not path.exists():parser.error('Extract the substances ZIP into the same folder as this script.')
    db=sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('pragma query_only=1')
    args=[]
    if a.smiles:
        join='structure g cross join observation o on o.structure=g.id cross join source s on s.id=o.source'
        conditions=['g.smiles=?']
        args.append(a.smiles)
    else:
        join='source s cross join observation o on o.source=s.id'
        conditions=[]
    if a.paper:
        ref=re.sub(r'^https?://(?:dx\.)?doi\.org/|^doi:\s*','',unquote(a.paper.strip()),flags=re.I)
        if ref.lower().startswith('10.'):ref=ref.lower()
        conditions.append('(s.ref=? or s.supplement_doi=? or s.ref in (select ref from file_reference where reported_doi=?))')
        args.extend([ref,ref,ref])
    if a.method:
        cats={'string':('SI SMILES','SI InChI','SMILES'),'name':('OPSIN',),'drawing':('OCSR',)}[a.method]
        conditions.append('o.method in (select id from method where category in ('+','.join('?' for x in cats)+'))')
        args.extend(cats)
    sql='select s.ref,o.structure from '+join+' where '+' and '.join(conditions)
    sql+=' group by s.ref,o.structure order by s.ref,o.structure limit ? offset ?'
    rows=db.execute(sql,[*args,a.limit+1,a.offset]).fetchall()
    results=[]
    for ref,gid in rows[:a.limit]:
        smiles=db.execute('select smiles from structure where id=?',(gid,)).fetchone()[0]
        # Limit examples per compound, including all of the extraction channels present.
        details=db.execute("""select m.category,m.extractor,s.supplement_doi,s.figshare_file,
          s.sheet,s.location_type,o.page,o.label,o.row_or_element,o.column_number,o.box,
          count(*) over (partition by o.method) as observations,
          row_number() over (partition by o.method order by o.id) as example
          from observation o join source s on s.id=o.source join method m on m.id=o.method
          where o.structure=? and s.ref=? order by o.method,o.id""",(gid,ref))
        evidence=[]
        for row in details:
            if row['example']>3:continue
            item={k:v for k,v in dict(row).items() if v is not None}
            if 'box' in item:item['box']=json.loads(item['box'])
            if 'supplement_doi' in item:item['supplement']=link(item['supplement_doi'])
            evidence.append(item)
        row=dict(reference=ref,url=link(ref),smiles=smiles,evidence=evidence)
        if ref.startswith('local:'):
            alias=db.execute('select reported_doi,archive,title from file_reference where ref=?',(ref,)).fetchone()
            if alias:
                row.update({k:v for k,v in dict(alias).items() if v})
                row['url']=alias['archive'] or (link(alias['reported_doi']) if alias['reported_doi'] else None)
        results.append(row)
    print(json.dumps(dict(scope='Extracted structure and source pairs. Search reaction labels with search.py --molecule.',
        rows=results,next_offset=a.offset+a.limit if len(rows)>a.limit else None),indent=2))
    db.close()
if __name__=='__main__':main()
