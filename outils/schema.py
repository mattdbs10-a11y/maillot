#!/usr/bin/env python3
"""Schéma de terrain : JSON (coordonnées 0 à 100) vers SVG modifiable."""
import argparse,json,math,sys,re
from pathlib import Path
from html import escape
COLORS={'white':'#fff','black':'#141914','yellow':'#e9ce36','red':'#b52924','blue':'#3679c5'}
KINDS={'player','joker','cone','ball','goal'}
ARROWS={'pass','run','dribble'}
def require(cond,msg):
    if not cond:raise ValueError(msg)
def num(v):
    require(type(v) in (float,int) and math.isfinite(v),'Nombre fini requis')
    return float(v)
def pos(p):
    require(isinstance(p,list) and len(p)==2,'Coordonnée [x,y] requise')
    x,y=map(num,p);require(0<=x<=100 and 0<=y<=100,'Coordonnées hors terrain 0..100');return x,y
def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def validate(d):
    require(isinstance(d,dict) and d.get('schema_version')==1,'schema_version=1 requis')
    require(isinstance(d.get('title'),str) and d['title'].strip(),'titre requis')
    require(d.get('view') in ('perspective','top'),'vue invalide')
    require(isinstance(d.get('objects'),list),'objects liste')
    ids=set()
    for o in d['objects']:
        require(isinstance(o,dict),'objet requis')
        require(isinstance(o.get('id'),str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}',o['id']) and o['id'] not in ids,'ID absent/invalide/doublon')
        ids.add(o['id'])
        require(o.get('kind') in KINDS,'type de symbole inconnu')
        pos(o.get('at'))
        if o['kind'] in ('player','joker'):require(o.get('color') in COLORS,'couleur inconnue')
        require(isinstance(o.get('label',''),str),'label texte requis')
        if o['kind']=='goal':
            require(o.get('faces') in ('up','down','left','right'),'orientation but invalide')
            require(0<num(o.get('width',8))<=30,'largeur but invalide')
    require(isinstance(d.get('arrows',[]),list),'arrows liste')
    for a in d.get('arrows',[]):
        require(a.get('kind') in ARROWS,'type de flèche inconnu')
        require(isinstance(a.get('points'),list) and len(a['points'])>=2,'flèche : au moins 2 points')
        for p in a['points']:pos(p)
        require(any(a['points'][0]!=p for p in a['points'][1:]),'flèche sans déplacement')
        require(a.get('color','white') in COLORS,'couleur flèche inconnue')
        require(isinstance(a.get('label',''),str),'label texte requis')
    for z in d.get('zones',[]):
        require(isinstance(z.get('points'),list) and len(z['points'])>=3,'zone: 3 points minimum')
        for p in z['points']:pos(p)
        require(z.get('color','yellow') in COLORS,'couleur zone inconnue')
    return {'objects':len(d['objects']),'arrows':len(d.get('arrows',[])),'zones':len(d.get('zones',[]))}
def render(d):
    validate(d)
    top=d['view']=='top'
    def project(p):
        x,y=pos(p);spread=350 if top else 292+0.58*y
        return (500+(x/100-.5)*spread*2,112+5.25*y)
    def xy(p):return '%.2f,%.2f'%project(p)
    def poly(points,attrs):return f'<polygon points="{" ".join(map(xy,points))}" {attrs}/>'
    def label(x,y,t,color='#fff',size=14):
        return f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-family="Arial,sans-serif" font-size="{size}" font-weight="bold" text-anchor="middle" dominant-baseline="middle">{escape(t)}</text>'
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 742" role="img">',f'<title>{escape(d["title"])}</title>',
    '<defs>','<linearGradient id="turf" x2="0" y2="1"><stop stop-color="#567e3b"/><stop offset="1" stop-color="#638e41"/></linearGradient>']
    for name,color in COLORS.items():
        out.append(f'<marker id="arrow-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M1 1L9 5L1 9" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>')
    out+=['</defs>','<rect width="1000" height="742" fill="#eef1e8"/>','<rect x="36" y="77" width="928" height="592" rx="18" fill="url(#turf)"/>']
    out.append(label(500,40,d['title'],'#273c26',21))
    # Alternate pitch strips, original perspective, neutral non-branded graphic.
    for i in range(10):
        out.append(poly([[i*10,0],[(i+1)*10,0],[(i+1)*10,100],[i*10,100]],f'fill="{ "#739b4c" if i%2==0 else "#83a855"}"'))
    out.append(poly([[0,0],[100,0],[100,100],[0,100]],'fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"'))
    for z in d.get('zones',[]):
        color=COLORS[z.get('color','yellow')]
        out.append(poly(z['points'],f'fill="{color}" fill-opacity=".16" stroke="{color}" stroke-width="2" stroke-dasharray="6 5"'))
    # goals before players
    for o in d['objects']:
        if o['kind']!='goal':continue
        x,y=project(o['at']);w=num(o.get('width',8))*6;angle={'up':0,'down':180,'left':-90,'right':90}[o['faces']]
        out.append(f'<g transform="translate({x:.2f} {y:.2f}) rotate({angle})"><rect x="{-w/2}" y="-14" width="{w}" height="15" rx="2" fill="#fff" fill-opacity=".34" stroke="#fff" stroke-width="2"/>')
        for i in range(1,5):out.append(f'<path d="M{-w/2+w*i/5:.2f} -14V1" stroke="#fff" stroke-opacity=".7"/>')
        out.append(f'<path d="M{-w/2} -9H{w/2}M{-w/2} -4H{w/2}" stroke="#fff" stroke-opacity=".7"/></g>')
    # arrow trails rendered before tokens; endpoint positions explicit.
    for a in d.get('arrows',[]):
        colorname=a.get('color','white');color=COLORS[colorname];pp=[project(p) for p in a['points']]
        if a['kind']=='dribble':
            pts=[pp[0]]
            for (x1,y1),(x2,y2) in zip(pp,pp[1:]):
                dx,dy=x2-x1,y2-y1;length=math.hypot(dx,dy)
                if length==0:continue
                n=max(3,int(length/9))
                for i in range(1,n+1):
                    t=i/n;off=3*math.sin(t*math.pi*max(2,n//2)*2)
                    pts.append((x1+dx*t-dy/length*off,y1+dy*t+dx/length*off))
            pp=pts
        dash=' stroke-dasharray="12 8"' if a['kind']=='run' else ''
        out.append(f'<polyline points="{" ".join("%.2f,%.2f"%p for p in pp)}" fill="none" stroke="{color}" stroke-width="4.3" stroke-linecap="round" stroke-linejoin="round"{dash} marker-end="url(#arrow-{colorname})"/>')
        if a.get('label'):
            x1,y1=pp[(len(pp)-1)//2];x2,y2=pp[len(pp)//2];out.append(label((x1+x2)/2+12,(y1+y2)/2-12,a['label'],color,14))
    for o in sorted(d['objects'],key=lambda x:x['at'][1]):
        k=o['kind'];x,y=project(o['at']);r=12.8 if top else 10.8+.045*o['at'][1]
        if k in ('player','joker'):
            color=COLORS[o['color']]
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}" stroke="#263b24" stroke-opacity=".25" stroke-width="1.4"/>')
            if o.get('label'):out.append(label(x,y,o['label'],'#121a13' if o['color'] in ('white','yellow') else '#fff',12))
        elif k=='cone':
            out.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="7" ry="3.5" fill="#b52924"/><path d="M{x-3:.2f} {y:.2f}L{x:.2f} {y-10:.2f}L{x+3:.2f} {y:.2f}Z" fill="#c73a2b"/>')
        elif k=='ball':
            out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="#fff" stroke="#1b231a"/><circle cx="{x:.2f}" cy="{y:.2f}" r="2.5" fill="#1b231a"/>')
    legende='<g font-family="Arial,sans-serif" font-size="15" fill="#30442c"><circle cx="92" cy="708" r="8" fill="#fff" stroke="#53634d"/><text x="108" y="713">Équipe A</text><circle cx="232" cy="708" r="8" fill="#141914"/><text x="248" y="713">Équipe B</text><circle cx="372" cy="708" r="8" fill="#e9ce36"/><text x="388" y="713">Joker</text><path d="M492 708H533" stroke="#577346" stroke-width="3"/><text x="542" y="713">Passe</text><path d="M632 708H673" stroke="#577346" stroke-width="3" stroke-dasharray="7 5"/><text x="682" y="713">Course</text><path d="M780 708q5 -7 10 0t10 0t10 0t10 0" fill="none" stroke="#577346" stroke-width="3"/><text x="829" y="713">Dribble</text></g>'
    joker='<circle cx="372" cy="708" r="8" fill="#e9ce36"/><text x="388" y="713">Joker</text>'
    if any(o['kind']=='joker' for o in d['objects']):remplace=joker
    elif any(o.get('color')=='blue' for o in d['objects']):remplace='<circle cx="372" cy="708" r="8" fill="#3679c5"/><text x="388" y="713">Gardien</text>'
    else:remplace=''
    legende=legende.replace(joker,remplace)
    if d.get('equipes'):
        # equipes : {couleur: nom}, deux au plus, à la place de « Équipe A / Équipe B »
        noms=list(d['equipes'].items())
        require(0<len(noms)<=2 and all(c in COLORS and isinstance(n,str) for c,n in noms),'equipes : 1 ou 2 couleurs connues avec un nom')
        debut,fin=legende.index('<circle'),legende.index(remplace) if remplace else legende.index('<path')
        legende=legende[:debut]+''.join(f'<circle cx="{92+140*i}" cy="708" r="8" fill="{COLORS[c]}" stroke="#53634d"/><text x="{108+140*i}" y="713">{escape(n[:14])}</text>' for i,(c,n) in enumerate(noms))+legende[fin:]
    out.append(legende)
    out.append('</svg>')
    return '\n'.join(out)
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    v=s.add_parser('validate');v.add_argument('json')
    r=s.add_parser('render');r.add_argument('json');r.add_argument('svg')
    a=p.parse_args()
    try:
        d=read(a.json);info=validate(d)
        if a.cmd=='render':
            dest=Path(a.svg);require(dest.suffix.lower()=='.svg' and not dest.exists(),'Nouveau fichier SVG requis (ne pas écraser)')
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(render(d),encoding='utf-8')
            info['svg']=str(dest)
        print(json.dumps(info,ensure_ascii=False))
    except (ValueError,TypeError,AttributeError,KeyError,OSError) as e:
        print('Erreur : '+str(e),file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
