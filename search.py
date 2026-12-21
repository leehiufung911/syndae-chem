# Copyright (c) 2026 Kevin Lee
# SPDX-License-Identifier: MIT

"""Find candidate papers in the reaction index. Prints JSON. RDKit is optional."""
import argparse, json, sqlite3, sys
from pathlib import Path
from urllib.parse import quote
from functools import lru_cache

ROOT=Path(__file__).resolve().parent
def link(d):
    if d=='10.21767/2470-9905.100018':return 'https://hal.science/hal-01432803'
    return 'https://doi.org/'+quote(d,safe='/')

def provenance(db,d):
    row=db.execute("select * from pv.paper where doi=?",(d,)).fetchone()
    if not row:return dict(doi=d,files=[],source=link(d))
    record=dict(row)
    record.pop('incoming',None)
    record.pop('outgoing',None)
    record['source']=link(d)
    if row['pmcid']:record['archive']='https://pmc.ncbi.nlm.nih.gov/articles/'+row['pmcid']+'/'
    record['files']=[dict(r,reference=link(r['reference_doi'])) for r in db.execute(
       """select f.ord,f.role,f.format,f.provider,f.access_evidence,f.terms,f.terms_uri,
          f.reference_doi,f.match_basis,s.sha256 from pv.file f join main.source s using(doi,ord)
          where f.doi=? order by f.ord""",(d,))]
    record['text_sources']=[dict(r) for r in db.execute("select method,provider,segments from pv.text_source where doi=?",(d,))]
    return record

def doi(text):
    text=text.lower().strip()
    for prefix in ('https://doi.org/','http://doi.org/','doi:'):
        if text.startswith(prefix):return text[len(prefix):].strip()
    return text

def read_copy(a,parser):
    """Get excerpts only from a file the reader provides. Do not retain it."""
    f=Path(a.read)
    if not f.is_file():parser.error('Specify an available local PDF or UTF-8 text file.')
    db=sqlite3.connect(':memory:')
    db.execute("create virtual table local using fts5(body)")
    try:
        if f.suffix.lower()=='.pdf':
            try:from pypdf import PdfReader
            except ImportError:parser.error('Reading a local PDF requires pypdf. Plain text needs only Python.')
            chunks=(p.extract_text() or '' for p in PdfReader(f).pages)
        else:
            chunks=f.read_text('utf-8-sig').split(chr(12))
        db.executemany("insert into local(body) values(?)",((v,) for v in chunks))
        matches=[dict(page=i,snippet=t) for i,t in db.execute(
            "select rowid,snippet(local,0,'[',']',' ... ',38) from local where local match ? order by rowid limit ? offset ?",
            (a.text,a.limit+1,a.offset))]
    except (UnicodeError,sqlite3.OperationalError) as exc:parser.error(str(exc))
    finally:db.close()
    print(json.dumps(dict(scope="provided file only",rows=matches[:a.limit],next_offset=a.offset+a.limit if len(matches)>a.limit else None),indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--doi',type=doi)
    p.add_argument('--links',choices=['references','cited-by'],help='numbered references only, consult an external citation source for broader links')
    p.add_argument('--title',help='fragment of the paper title')
    p.add_argument('--catalog',help='search the broader DOI title catalog, including papers without extractions')
    p.add_argument('--text',help='match within one indexed section or page, e.g. NEAR(nitrile hydrolysis, 5)')
    p.add_argument('--anywhere',help='whole-paper keywords, e.g. benzyl AND ester, including across files')
    p.add_argument('--pages',action='store_true',help='return every matching text segment with its locator')
    p.add_argument('--sources',action='store_true',help='use with --doi for source files, references and access evidence')
    p.add_argument('--read',help='use --text on your own local PDF (pypdf) or UTF-8 text copy for snippets')
    p.add_argument('--name',help='substring in the original substance field, where available')
    p.add_argument('--raw',action='store_true',help='all submitted labels, reaction rows and drawing keys for one DOI')
    for key in ['molecule','start','product']:
        p.add_argument('--'+key,help='stored SMILES, query SMILES with --canonical/--connectivity or pattern with --smarts')
    mode=p.add_mutually_exclusive_group()
    for key in ['smarts','canonical','connectivity']:mode.add_argument('--'+key,action='store_true')
    p.add_argument('--limit',default=10,type=int)
    p.add_argument('--offset',default=0,type=int)
    a=p.parse_args()
    chem=bool(a.molecule or a.start or a.product)
    if not (1<=a.limit<=100 and a.offset>=0):p.error('Use --limit 1 to 100 and nonnegative --offset.')
    if a.read:
        if not a.text or any((a.name,chem,a.anywhere,a.title,a.doi,a.catalog,a.raw,a.sources,a.links,a.pages,a.canonical,a.connectivity,a.smarts)):
            p.error('Use --read FILE with --text QUERY and optionally --limit and --offset.')
        return read_copy(a,p)
    if not (chem or a.name or a.doi or a.title or a.text or a.anywhere or a.catalog):p.error('Specify a structure, name, DOI, keyword or title.')
    if a.catalog and any([chem,a.name,a.doi,a.title,a.text,a.raw,a.links,a.sources,a.anywhere]):p.error('Use --catalog alone.')
    if a.text and a.anywhere:p.error('Choose --text (one segment) or --anywhere (one paper).')
    if a.pages and (not a.text or chem or a.name):p.error('Use --pages with --text and optionally --doi or --title.')
    if (a.name or a.molecule) and (a.start or a.product):p.error('Query a substance or a reaction separately.')
    if (a.links or a.raw or a.sources) and (not a.doi or chem or a.title or a.text or a.anywhere or a.name or sum(map(bool,[a.links,a.raw,a.sources]))>1):p.error('Use this option with --doi alone.')
    if (a.smarts or a.canonical or a.connectivity) and not chem:p.error('Supply a structure.')
    if a.canonical or a.smarts or a.connectivity:
        try:from rdkit import Chem
        except ImportError:p.error('Install RDKit for this option.')
    uri=lambda f:(ROOT/f).as_uri()+'?mode=ro&immutable=1'
    db=sqlite3.connect(uri('chemistry.sqlite'),uri=True)
    db.row_factory=sqlite3.Row
    db.execute("pragma cache_size=-120000")
    if a.sources:
        db.execute("attach database ? as pv",(uri('provenance.sqlite'),))
        print(json.dumps(provenance(db,a.doi),indent=2))
        db.close()
        return
    if a.raw:
        row=db.execute('select answer from extraction where doi=?',(a.doi,)).fetchone()
        data=dict(zip(('substances','reactions','drawings'),json.loads(row[0]))) if row else {}
        print(json.dumps(dict(doi=a.doi,**data)))
        return
    where=[];values=[]
    def condition(test,value):
        where.append(test);values.append(value)
    def pattern(col,s):
        query=Chem.MolFromSmarts(s)
        if query is None:p.error('Invalid SMARTS')
        @lru_cache(maxsize=32000)
        def test(smiles):
            if not smiles:return 0
            molecule=Chem.MolFromSmiles(smiles)
            return int(molecule is not None and molecule.HasSubstructMatch(query,useChirality=True))
        db.create_function('test_'+col,1,test,deterministic=True)
        where.append('test_'+col+'('+col+'.smiles)')
    def structure(col,s):
        if not s:return
        if a.smarts:
            pattern(col,s)
            return
        if a.canonical or a.connectivity:
            mol=Chem.MolFromSmiles(s)
            if not mol:p.error('Invalid SMILES')
            for atom in mol.GetAtoms():atom.SetAtomMapNum(0)
            s=Chem.MolToSmiles(mol)
            Chem.RemoveStereochemistry(mol)
            key=Chem.MolToSmiles(mol)
        else:key=s if not any(x in s for x in '@/\\') else None
        if key is not None:condition(col+'.connectivity=?',key)
        if not a.connectivity:condition(col+'.smiles=?',s)
    locators={}
    if a.text:
        if not (ROOT/'positions.sqlite').exists():
            p.error('Segment search needs positions.sqlite. Extract the positions ZIP next to search.py.')
        db.execute('attach database ? as tx',(uri('positions.sqlite'),))
        db.execute('pragma tx.cache_size=-70000')
        db.execute('create temp table matches(doi text primary key,first_hit integer,hits integer) without rowid')
        extra=' and d.doi=?' if a.doi else ''
        args=[a.text]+([a.doi] if a.doi else [])
        try:
            if not a.pages:
                db.execute('''insert into matches select d.doi,min(s.id),count(*) from tx.pos
                    cross join tx.segment s on s.id=pos.rowid cross join tx.doc d on d.id=s.doc
                    where pos match ? '''+extra+' group by d.doi',args)
        except sqlite3.OperationalError as exc:p.error(str(exc)+'. Use SQLite FTS5 syntax, e.g. NEAR(nitrile hydrolysis, 5).')
    if a.links or a.catalog:
        db.execute('attach database ? as meta',(uri('catalog.sqlite'),))
    if a.catalog:
        sql="""select t.doi,t.title,p.doi is not null as has_extraction from meta.title t
            left join paper p on p.doi=t.doi where instr(lower(t.title),lower(?))>0 order by t.doi"""
        values=[a.catalog]
    elif a.links:
        key,other=('citing','cited') if a.links=='references' else ('cited','citing')
        sql=f"""select f.{other} as doi,coalesce(p.title,t.title) as title,f.number as ref_number,
               coalesce(json_extract(p.stats,'$.baseline_links'),0)
               +coalesce(json_extract(p.stats,'$.added_links'),0)>0 as has_records
               from meta.ref f left join paper p on p.doi=f.{other}
               left join meta.title t on t.doi=f.{other}
               where f.{key}=? order by cast(f.number as integer),f.{other}"""
        values=[a.doi]
    else:
        if a.anywhere:
            db.execute('attach database ? as kw',(uri('keywords.sqlite'),))
            condition('p.doi in (select doc.doi from kw.words join kw.doc on words.rowid=doc.id where words match ?)',a.anywhere)
        if a.text and not a.pages:where.append('p.doi in (select doi from matches)')
        if a.pages:condition('pos match ?',a.text)
        if a.doi:condition('p.doi=?',a.doi)
        if a.title:condition('instr(lower(p.title),lower(?))>0',a.title)
        if a.pages:
            sql="""select d.doi,p.title,s.id as segment_id,m.name as section,s.page
              from tx.pos cross join tx.segment s on s.id=pos.rowid cross join tx.doc d on d.id=s.doc
              cross join tx.method m on m.id=s.method cross join paper p on p.doi=d.doi"""
            order='pos.rowid'
        elif a.name or a.molecule:
            sql='select p.title,m.* from molecule m join paper p on m.doi=p.doi'
            if a.name:condition('instr(lower(m.original),lower(?))>0',a.name)
            structure('m',a.molecule)
            order='m.doi,m.label'
        elif (a.title or a.text or a.anywhere) and not chem:
            sql='select doi,title,pmcid,article_license from paper p'
            order='p.doi'
        else:
            # Keep unbounded substructure searches in reaction order so LIMIT stops the scan early.
            join='cross join' if a.smarts and not a.title else 'join'
            sql=f"""select p.title,r.*,s.smiles as start_smiles,t.smiles as product_smiles,
              s.connectivity as start_key,t.connectivity as product_key
              from reaction r {join} molecule s on s.doi=r.doi and s.label=r.substrate
              {join} molecule t on t.doi=r.doi and t.label=r.product
              {join} paper p on r.doi=p.doi"""
            structure('s',a.start);structure('t',a.product)
            order='r.doi,r.idx'
        sql+=' where '+' and '.join(where)+' order by '+order
    db.execute('pragma query_only=on')
    try:rows=[dict(r) for r in db.execute(sql+' limit ? offset ?',values+[a.limit+1,a.offset])]
    except sqlite3.OperationalError as exc:p.error(str(exc)+'. Use --text for a phrase or NEAR(x y, 5), --anywhere for paper-wide keywords.')
    more=len(rows)>a.limit
    rows=rows[:a.limit]
    for r in rows:
        r['source']=link(r['doi'])
        if a.text and not a.pages:
            if r['doi'] not in locators:
                locators[r['doi']]=dict(db.execute("""select h.hits as matching_segments,s.id as segment_id,m.name as section,s.page
                   from matches h join tx.segment s on s.id=h.first_hit join tx.method m on s.method=m.id where h.doi=?""",(r['doi'],)).fetchone())
            r['first_match']=locators[r['doi']]
        for flag in ('has_records','has_extraction'):
            if flag in r:r[flag]=bool(r[flag])
    result={'rows':rows,'next_offset':a.offset+a.limit if more else None}
    if a.links:result['scope']='Numbered references only. Consult the original bibliography and an external citation service such as OpenAlex.'
    if a.text or a.anywhere:result['scope']='one indexed segment' if a.text else 'whole paper bundle'
    print(json.dumps(result,indent=2))
    db.close()

if __name__=='__main__':main()

