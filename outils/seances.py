#!/usr/bin/env python3
"""Mémoire des séances : contrôle des durées et effectifs, historique versionné, local."""
import argparse, datetime as dt, json, sqlite3, sys, re, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DB=ROOT/'prive/seances/historique.sqlite3'
STATUSES=('draft','validated','completed')
FORMATS=('exercice','situation','jeu','recuperation')
def fail(message): raise ValueError(message)
def require(cond,message):
    if not cond: fail(message)
def whole(x,label,minimum=0):
    require(type(x) is int and x>=minimum,f'{label}: entier >= {minimum} requis')
    return x
def string(x,label):
    require(isinstance(x,str) and bool(x.strip()),f'{label}: texte requis')
    return x
def iso(x):
    require(isinstance(x,str),'date ISO requise')
    return dt.date.fromisoformat(x)
def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'),parse_constant=lambda x: fail('Non-finite: '+x))
def validate(s):
    require(isinstance(s,dict),'Objet JSON attendu')
    require(s.get('schema_version')==1,'schema_version=1 requis')
    require(isinstance(s.get('id'),str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',s['id']),'ID invalide')
    require(s.get('mode') in ('demo','real'),'mode demo/real requis')
    require(s.get('status') in STATUSES,'status invalide')
    iso(s.get('planned_date'))
    for k in ('category','theme','objective','match_day','pitch','equipment','alternance','systemic','format_rationale','transfer'):
        string(s.get(k),k)
    for k in ('assumptions','prior_sessions'):
        require(isinstance(s.get(k),list) and all(isinstance(v,str) for v in s[k]),f'{k}: liste de textes')
    field=whole(s.get('field_players'),'field_players');gk=whole(s.get('goalkeepers'),'goalkeepers')
    require(field+gk>0,'effectif vide')
    total=whole(s.get('planned_minutes'),'planned_minutes',1)
    blocks=s.get('blocks')
    require(isinstance(blocks,list) and len(blocks)>0,'blocks requis')
    sums={k:0 for k in FORMATS}; minutes=0; ids=set()
    for b in blocks:
        require(isinstance(b,dict),'bloc objet requis')
        for k in ('id','title','objective','space','dominant','rules','coaching','rotation','criterion','easier','harder','contingency','transfer'):
            string(b.get(k),k)
        require(b['id'] not in ids,'ID bloc doublon');ids.add(b['id'])
        require(b.get('format') in FORMATS,'format invalide')
        a=whole(b.get('active_minutes'),'active_minutes');r=whole(b.get('recovery_minutes'),'recovery_minutes');t=whole(b.get('transition_minutes'),'transition_minutes')
        require(a+r+t>0,'bloc durée vide')
        groups=b.get('groups');require(isinstance(groups,list) and groups,'groupes requis')
        f=0;g=0
        for group in groups:
            n=whole(group.get('copies'),'copies',1);fp=whole(group.get('field'),'field');gp=whole(group.get('gk'),'gk')
            require(fp+gp>0,'groupe vide')
            require(whole(group.get('jokers',0),'jokers')<=fp,'jokers inclus dans joueurs de champ')
            string(group.get('role'),'role')
            f+=n*fp;g+=n*gp
        require(f==field and g==gk,f"{b['id']}: répartition {f}+{g} != {field}+{gk}")
        sums[b['format']]+=a;minutes+=a+r+t
    require(minutes==total,f'Temps des blocs {minutes} != total {total}')
    if s['status'] in ('validated','completed'):
        string(s.get('approval'),'approval explicite de Pep')
    if s['status']=='completed':
        actual=s.get('actual');require(isinstance(actual,dict),'retour terrain requis')
        iso(actual.get('date'));whole(actual.get('field_players'),'effectif réel');whole(actual.get('goalkeepers'),'gardiens réels');whole(actual.get('minutes'),'durée réelle',1)
        for k in ('observations','adaptations','next_priority'):
            string(actual.get(k),k)
        require(isinstance(actual.get('blocks_done'),list) and all(isinstance(v,str) for v in actual['blocks_done']),'blocs réalisés liste de textes')
        require(len(actual['blocks_done'])>0,'renseigner au moins un bloc réalisé ou expliquer son remplacement')
    else:
        require(s.get('actual') is None,'retour réel interdit avant completed')
    warnings=[]
    if sums['situation']+sums['jeu']<=sums['exercice']:
        warnings.append('Les situations et jeux ne prédominent pas dans le temps actif : faire justifier à Pep.')
    return {'id':s['id'],'status':s['status'],'planned_minutes':total,'active_by_format':sums,'warnings':warnings}
def connect(path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path);c.row_factory=sqlite3.Row
    c.executescript('''CREATE TABLE IF NOT EXISTS training_versions (
        session_id TEXT NOT NULL, version INTEGER NOT NULL,
        status TEXT NOT NULL, mode TEXT NOT NULL, planned_date TEXT NOT NULL,
        theme TEXT NOT NULL, saved_at TEXT NOT NULL, payload TEXT NOT NULL,
        PRIMARY KEY(session_id,version));
        CREATE INDEX IF NOT EXISTS training_theme ON training_versions(theme,planned_date);
        CREATE TABLE IF NOT EXISTS training_config(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        ''')
    return c
def save(c,s):
    info=validate(s)
    payload=json.dumps(s,ensure_ascii=False,sort_keys=True,allow_nan=False)
    with c:
        c.execute('BEGIN IMMEDIATE')
        mode=c.execute("SELECT value FROM training_config WHERE key='mode'").fetchone()
        if mode and mode[0]!=s['mode']: fail('Données demo et réelles ne doivent pas partager une base.')
        c.execute("INSERT OR IGNORE INTO training_config VALUES ('mode',?)",(s['mode'],))
        previous=c.execute('SELECT * FROM training_versions WHERE session_id=? ORDER BY version DESC LIMIT 1',(s['id'],)).fetchone()
        if previous:
            require(previous['payload']!=payload,'Version identique : rien à archiver.')
            require(STATUSES.index(s['status'])>=STATUSES.index(previous['status']),'Statut ne peut pas régresser; créer un nouvel ID pour une adaptation distincte.')
        n=1 if not previous else previous['version']+1
        c.execute('INSERT INTO training_versions VALUES (?,?,?,?,?,?,?,?)',(s['id'],n,s['status'],s['mode'],s['planned_date'],s['theme'],dt.datetime.now(dt.timezone.utc).isoformat(),payload))
    return dict(info,version=n)
def record(r):
    return {'version':r['version'],'saved_at':r['saved_at'],'session':json.loads(r['payload'])}
def history(c,query=None,status=None):
    raw=c.execute('SELECT t.* FROM training_versions t JOIN (SELECT session_id,MAX(version) v FROM training_versions GROUP BY session_id) n ON t.session_id=n.session_id AND t.version=n.v ORDER BY planned_date DESC,t.session_id')
    found=[]
    for r in raw:
        if status and status!=r['status']:continue
        if query and query.casefold() not in r['payload'].casefold():continue
        data=json.loads(r['payload'])
        found.append({'id':r['session_id'],'version':r['version'],'status':r['status'],'mode':r['mode'],'date':r['planned_date'],'theme':r['theme'],'planned_minutes':data['planned_minutes'],'dominants':[b['dominant'] for b in data['blocks']],'actual':data.get('actual') if r['status']=='completed' else None})
    return found
def show(c,id,version=None):
    r=c.execute('SELECT * FROM training_versions WHERE session_id=? ORDER BY version DESC LIMIT 1',(id,)).fetchone() if version is None else c.execute('SELECT * FROM training_versions WHERE session_id=? AND version=?',(id,version)).fetchone()
    require(r is not None,'Séance/version inconnue')
    return record(r)
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--db',type=Path,default=DB)
    sub=parser.add_subparsers(dest='cmd',required=True)
    for n in ('validate','save'):
        q=sub.add_parser(n);q.add_argument('file',type=Path)
    q=sub.add_parser('history');q.add_argument('--status',choices=STATUSES)
    q=sub.add_parser('search');q.add_argument('query');q.add_argument('--status',choices=STATUSES)
    q=sub.add_parser('show');q.add_argument('id');q.add_argument('--version',type=int)
    args=parser.parse_args()
    try:
        if args.cmd=='validate': result=validate(read_json(args.file))
        else:
            if args.cmd=='save':
                s=read_json(args.file);validate(s)
                if args.db.resolve()==DB.resolve() and s.get('mode')=='demo':fail('Utiliser --db prive/demo/historique.sqlite3 pour la démo.')
            elif not args.db.exists():fail(f'Historique absent ({args.db}) : le récupérer sur Drive, ou aucune séance enregistrée.')
            c=connect(args.db)
            try:
                if args.cmd=='save':result=save(c,s)
                elif args.cmd=='show':result=show(c,args.id,args.version)
                else:result=history(c,getattr(args,'query',None),args.status)
            finally:c.close()
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,AttributeError,OSError,sqlite3.Error) as e:
        print(f'Erreur: {e}',file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
