"""Builds the Kemsira wiki site from pages.json (page title -> wiki text). Run: python3 build.py <out folder>"""
import json,re,os,sys,html,subprocess
from html.parser import HTMLParser
here=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]
A=json.load(open(here+'/pages.json'))
INVITE="https://discord.gg/Hvkfv2ncAv"
GUILD="1582490673070997617"  # Discord server the "online now" box counts
HOME="Sands of Kemsira Wiki"
NAV=[("Start here",[HOME,"Getting Started","Character Creation","Server Rules","Frequently Asked Questions"]),
("The world",["The World of Kemsira","Geography","History and Lore","Ta-Sekhet","Ta-Se","The Long Storm","The Iteru","Laws and Customs","Life in Kemsira"]),
("The Nine",["The Nine","Atenhar","Djehenut","Basruun","Nephkaru","Sebakhet","Ashuret","Mehreset","Sekhaten","Apeshra"]),
("Factions",["Factions and Organizations","Sandwalkers","Keepers of the Flame","Iteru Trading Company","House of Djehenut","The Five Chairs","Medjay","Faction Reputation"]),
("Around town",["Locations","The Sleeping Cat","The Rooms Upstairs","The Bazaar","Temple Row","The Mercy of the Nine","The Hall of Scrolls","The Sandwalkers' Lodge","The Docks","The Rough Quarter","Council Chamber","Hiring Square","Artisans' Quarter","Sparring Yard","Residences","Player-Run Businesses"]),
("The wilds",["The Dig Sites","The Blacksoil","The Silent City","The Shifting Reach"]),
("People",["Notable NPCs","Ahmose Sandscar","Archivist Merytre","Chantress Henuttawy","Master Nebamun","Old Djed"]),
("Adventuring",["Exploration and Expeditions","Hunting","Delving","Gathering","Expeditions","Relics and Curses","Rewards"]),
("Downtime",["Downtime Activities","Jobs and Economy","Crafting","Training","Property and Businesses"]),
("Commands and XP",["Avrae Commands","Character Advancement"]),
("Community",["Discord","Community Events","Staff Team","Patreon"])]
LABEL={HOME:"Welcome to Kemsira","Geography":"The map","Locations":"All places","Notable NPCs":"Who's who","Factions and Organizations":"The four factions","Frequently Asked Questions":"FAQ","Exploration and Expeditions":"Ways to explore","Avrae Commands":"All commands"}
TOP=[("Start Here","Getting Started","Start here"),("The World","The World of Kemsira","The world"),("The Nine","The Nine","The Nine"),("Factions","Factions and Organizations","Factions"),("Places","Locations","Around town"),("Adventuring","Hunting","Adventuring"),("Commands","Avrae Commands","Commands and XP")]
# pages that only repeated the menu, or only made sense on Fandom -> where their links go now
GONE={"Main Page":HOME,"Join Kemsira":"Getting Started","Community":"Discord","Player Handbook":"Avrae Commands","Player Characters":"Character Creation"}
ORDER=[p for _,ps in NAV for p in ps]; SEC={p:s for s,ps in NAV for p in ps}
# pages built from pages.json whose menu line comes from NEW_PAGES in wiki.js, so adding one doesn't change every other page: page -> (section, page before, page after)
EXTRA={"Stamina":("Adventuring","Gathering","Expeditions"),"Merit the Healer":("People","Old Djed","Exploration and Expeditions")}
SEC.update({p:v[0] for p,v in EXTRA.items()})
assert set(A)-set(ORDER)-set(EXTRA)-set(GONE)=={"Template:Kemsira"},(set(A)-set(ORDER)-set(EXTRA)-set(GONE))
def slug(t): return re.sub(r'[^a-z0-9]+','-',t.lower().replace("'","")).strip('-')
def url(t): return "index.html" if t==HOME else slug(t)+".html"
def img(f,thumb=False): return "img/"+("t/" if thumb else "")+slug(f.rsplit('.',1)[0])+(".png" if f.startswith("Ta-Se-") else ".jpg")
E=html.escape
used=set()
def link(m):
    t=m[1]; 
    if t.startswith((':','File:','Category:','Template:')): return m[0]
    page,_,anchor=t.partition('#'); lab=m[2] or t
    if page in GONE:
        if lab==page: lab=GONE[page]
        page=GONE[page]
    assert page in SEC,(page,m[0])
    return f'<a href="{url(page)}{"#"+slug(anchor) if anchor else ""}">{lab}</a>'
def inline_links(s): return re.sub(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]',link,s)
def pandoc(w):
    r=subprocess.run(['pandoc','-f','mediawiki','-t','html','--wrap=none'],input=w,capture_output=True,text=True); assert r.returncode==0,r.stderr; return r.stdout
def convert(w):
    hold=[]
    def keep(h): hold.append(h); return f"QZ{len(hold)-1}ZQ"
    w=re.sub(r'<code><nowiki>(.*?)</nowiki></code>',lambda m:keep(f'<code>{E(html.unescape(m[1]),False)}</code>'),w)
    w=re.sub(r'<code>(.*?)</code>',lambda m:keep(f'<code>{E(html.unescape(m[1]),False)}</code>'),w)
    w=re.sub(r'\[\[File:(Ta-Se-[^|\]]+)\|64px\|alt=([^\]]+)\]\]',lambda m:keep(f'<img src="{img(m[1])}" alt="{m[2]}">'),w)
    w=re.sub(r'\[\[File:([^|\]]+)\|wide\|alt=([^\]]+)\]\]',lambda m:keep(f'<figure class="banner whole"><img src="{img(m[1])}" alt="{E(m[2])}"></figure>'),w)
    w=re.sub(r'\[\[Category:[^\]]+\]\]','',w)
    # links become placeholders so table and list parsing never sees them
    w=re.sub(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]',lambda m:(lambda a:keep(a[:a.index('>')+1])+a[a.index('>')+1:-4]+keep('</a>'))(link(m)),w)
    w=re.sub(r'\[(https?://\S+) ([^\]]+)\]',lambda m:keep(f'<a href="{m[1]}">')+m[2]+keep('</a>'),w)
    h=pandoc(w)
    for _ in range(3): h=re.sub(r'QZ(\d+)ZQ',lambda m:hold[int(m[1])],h)
    h=re.sub(r'<p>(<figure.*?</figure>)</p>',r'\1',h)
    h=re.sub(r'<h([23])[^>]*>(.*?)</h\1>',lambda m:f'<h{m[1]} id="{slug(html.unescape(re.sub("<[^>]+>","",m[2])))}">{m[2]}</h{m[1]}>',h)
    h=re.sub(r'<table[^>]*>',lambda m:'<div class="table-wrap"><table'+(' class="signs"' if 'center' in m[0] or 'signs' in m[0] else '')+'>',h).replace('</table>','</table></div>')
    h=re.sub(r'<colgroup>.*?</colgroup>','',h,flags=re.S)
    h=re.sub(r'<(td|th|tr)( [^>]*)>',r'<\1>',h)
    h=re.sub(r'<(td|th)>\s*<p>(.*?)</p>\s*</\1>',r'<\1>\2</\1>',h,flags=re.S)
    h=h.replace(' — ',': ').replace(' – ',': ')
    return h
def sub(t):
    m=re.match(r"\s*(.*?)\s*$",t,re.S); return m[1]
FACTS={"animal":"Sacred animal","domains":"Domains","patron":"Patron of","flame":"Flame","type":"What it is","region":"Where","level":"Level","faction":"Faction","npc":"Who you'll meet","commands":"Commands","channel":"Discord channel","species":"Species","age":"Age","role":"Role","location":"Find them at","teaches":"Teaches","focus":"Focus","home":"Home","trainer":"Trainer","wants":"They want","job":"Daily work"}
def card(t,text,image=None,cls=""):
    im=f'<img src="{img(image,True)}" alt="" loading="lazy">' if image else ''
    return f'<a class="card {cls}" href="{url(t)}">{im}<div><h3>{E(LABEL.get(t,t) if t in("Locations",) else t,False)}</h3><p>{text}</p></div></a>'
def image_of(t):
    m=re.search(r'\|image\s*= (\S.*)',A[t]) or re.search(r'\[\[File:([^|\]]+)',A[t]); return m[1].strip() if m else None
def grid(cards,n): return f'<div class="grid g{n}">'+"".join(cards)+'</div>'
def gods():
    o=[]
    for g in NAV[2][1][1:]:
        t=A[g]; f=re.search(r'\|flame\s*= (\w+)',t)[1]; a=re.search(r'\|animal\s*= (.+)',t)[1]; d=re.search(r'\|domains\s*= (.+)',t)[1]
        o.append(card(g,f'{a}. {d}.',g+".png","tall"+(" out" if f=="Cold" else "")))
    return o
def page(t):
    w=A[t].replace('{{Kemsira}}','').replace('__NOTOC__','')
    facts=fimg=lede=banner=cap=''; portrait=False
    m=re.match(r'\s*\{\{(Location|Deity|NPC|Faction)\n(.*?)\n\}\}',w,re.S)
    if m:
        kind=m[1]; w=w[m.end():]; kv={}
        for l in m[2].split('\n'):
            k,_,v=l.lstrip('|').partition('='); kv[k.strip()]=v.strip()
        im=kv.pop('image',''); cap=kv.pop('caption','')
        if im and kind in("Deity","NPC"): portrait=True; fimg=f'<img src="{img(im)}" alt="{E(cap or t)}">'+(f'<p class="cap">{E(cap,False)}</p>' if cap else '')
        elif im: banner=im
        for k,v in kv.items():
            if not v: continue
            assert k in FACTS,k
            if k=="flame": v=f'<span class="{"lit" if v=="Burning" else "cold"}">{v}</span>'
            elif k=="channel": v="#"+v
            facts+=f'<dt>{FACTS[k]}</dt><dd>{inline_links(v)}</dd>'
    m=re.search(r'\{\{Flavor\|(.*?)\}\}\n?',w,re.S)
    if m: lede=f'<p class="lede">{inline_links(m[1])}</p>'; w=w.replace(m[0],'')
    m=re.match(r'\s*\[\[File:([^|\]]+)\|thumb\|[^\]]*\]\]',w)
    if m: banner=m[1]; w=w[m.end():]
    if t=="Discord": w=re.sub(r'\[https://discord\.gg/\w+ [^\]]+\]',f'[{INVITE} Join the Kemsira server]',w); w=w.replace("* [[Community]]\n","")
    if t=="Locations":
        for head,sec in (("Around town","Around town"),("Beyond the walls","The wilds")):
            pass
        blurb=dict(re.findall(r'\* \[\[([^\]]+)\]\] — (.+)',w)); blurb={k:v[0].upper()+v[1:] for k,v in blurb.items()}
        blurb.update({"The Dig Sites":"Digging, just outside the walls.","The Blacksoil":"Farms and reed beds along the river. Any level.","The Silent City":"Tombs and temples to the west. Level 5+.","The Shifting Reach":"Open desert before the storm. Level 8+.","The Long Storm":"Where the map ends."})
        w=w[:w.index('== Around town ==')]
        extra='<h2 id="around-town">Around town</h2>'+grid([card(p,blurb[p],image_of(p)) for p in NAV[4][1][1:]],3)+'<h2 id="beyond-the-walls">Beyond the walls</h2>'+grid([card(p,blurb[p],image_of(p)) for p in NAV[5][1]+["The Long Storm"]],3)
    else: extra=''
    assert '{{' not in w,(t,w[w.index('{{'):][:80])
    b=convert(w)
    if t=="The Nine":
        c=gods(); parts=re.split(r'(<div class="table-wrap">.*?</div>)',b,flags=re.S); assert len(parts)==5,len(parts)
        parts[1]=grid(c[:6],3); parts[3]=grid(c[6:],3); b="".join(parts)
    if t=="Notable NPCs":
        L=[card(p,re.search(r'\|role\s*= (.+)',A[p])[1],image_of(p),"tall") for p in NAV[6][1][1:]]
        b=b.replace('<div class="table-wrap">',grid(L,3)+'<div class="table-wrap">',1)
        # people outside the trainers get their card above the second table
        L=[card(p,re.search(r'\|role\s*= (.+)',A[p])[1],image_of(p),"tall") for p,v in EXTRA.items() if v[0]=="People"]
        i=b.rindex('<div class="table-wrap">'); b=b[:i]+grid(L,3)+b[i:]
    if t=="Factions and Organizations":
        pass
    b+=extra
    f=f'<aside class="facts" aria-label="At a glance">{fimg}{"<dl>"+facts+"</dl>" if facts else ""}</aside>' if facts or fimg else ''
    ban=f'<figure class="banner{" whole" if banner=="Kemsira.png" else ""}"><img src="{img(banner)}" alt=""></figure>' if banner else ''
    if banner=="Kemsira.png": ban=ban.replace('alt=""','alt="Map of Kemsira: the town and the Blacksoil along the Iteru, with desert and storm to the west"')
    body=f'<div class="split"><div class="body">{b}</div>{f}</div>' if f else b
    h1=t if t not in("Geography",) else "Geography"
    return f'<div class="crumbs">{SEC[t]}</div><h1>{E(h1,False)}</h1>{lede}{ban}{body}'
def home():
    w=A[HOME]
    intro=w[w.index('For centuries'):w.index('<div class="kem-bar">')]
    o=f'''<div class="hero"><h1>Sands of Kemsira</h1><p>The Long Storm is breaking, and the old world is coming back up one tomb at a time.</p><div><a class="btn gold" href="{url("Getting Started")}">Getting started</a><a class="btn ghost" href="{url("Character Creation")}">Make a character</a><a class="btn ghost" href="{INVITE}">Join the Discord</a></div></div>'''
    o+=convert(intro)
    for bar,rest in re.findall(r'<div class="kem-bar">(.*?)</div>(.*?)(?=<div class="kem-bar">|$)',w,re.S):
        cs=re.findall(r'\[\[File:([^|\]]+)\|[^\]]*link=([^\]|]+)\]\]<div class="kem-card-name">\[\[([^\]|]+)(?:\|([^\]]+))?\]\]</div><div class="kem-card-text">(.*?)</div>',rest)
        if not cs: print("home section without cards:",bar,rest[:300]); o+=f'<h2>{bar}</h2>'+convert(re.sub(r'</?div[^>]*>','\n',rest)); continue
        o+=f'<h2>{bar}</h2>'+grid([f'<a class="card" href="{url(GONE.get(p,p))}"><img src="{img(i,True)}" alt="" loading="lazy"><div><h3>{E(l or p,False)}</h3><p>{x}</p></div></a>' for i,_,p,l,x in cs],4 if 'kem-four' in rest else 3)
    return o
class T(HTMLParser):
    def __init__(s): super().__init__(); s.o=[]
    def handle_data(s,d): s.o.append(d)
def text(h):
    p=T(); p.feed(re.sub(r'</(p|h\d|td|th|li|dt|dd|div)>',' ',h)); return re.sub(r'\s+',' ',''.join(p.o)).strip()
def shell(t,main):
    side="".join(f'<details{" open" if SEC[t]==s else ""}><summary>{s}</summary>'+"".join(f'<a href="{url(p)}"{" aria-current=\"page\"" if p==t else ""}>{E(LABEL.get(p,p),False)}</a>' for p in ps)+'</details>' for s,ps in NAV)
    top="".join(f'<a href="{url(p)}"{" class=\"on\"" if SEC[t]==s and t!=HOME else ""}>{l}</a>' for l,p,s in TOP)
    i=ORDER.index(t) if t in ORDER else None
    before,after=EXTRA[t][1:] if i is None else (ORDER[i-1] if i else None,ORDER[i+1] if i+1<len(ORDER) else None)
    pv=f'<a href="{url(before)}">← {E(LABEL.get(before,before),False)}</a>' if before else '<span></span>'
    nx=f'<a href="{url(after)}">{E(LABEL.get(after,after),False)} →</a>' if after else '<span></span>'
    title="Kemsira Wiki" if t==HOME else f"{t} | Kemsira Wiki"
    desc=E(text(re.sub(r'^.*?</h1>','',main,flags=re.S))[:155])
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title,False)}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="img/favicon.png">
<link rel="stylesheet" href="wiki.css"></head>
<body><a class="skip" href="#content">Skip to content</a>
<header class="site-head"><div class="head-inner">
<a class="brand" href="index.html"><img src="img/favicon.png" alt=""><span><span class="word">KEMSIRA</span><span class="sub">The player wiki</span></span></a>
<nav class="topnav" aria-label="Sections">{top}</nav>
<div class="search"><input id="q" type="search" placeholder="Search" aria-label="Search the wiki" autocomplete="off"><div id="results" class="results" hidden></div></div>
<button class="menu" aria-label="Menu" aria-expanded="false" aria-controls="side">☰</button>
</div></header>
<div class="wrap"><div class="layout">
<aside class="side" id="side"><nav aria-label="Wiki pages">{side}</nav><div class="join" data-guild="{GUILD}"><b>Join us on Discord</b><p class="online" hidden><span class="dot" aria-hidden="true"></span><span class="num"></span> online now</p><a href="{INVITE}">Join the server</a></div></aside>
<main id="content">
{main}
<nav class="pager" aria-label="Next and previous pages">{pv}{nx}</nav></main>
</div></div>
<footer class="foot"><div class="wrap"><span class="cinzel">Sands of Kemsira</span><span>Daily limits reset at midnight UTC</span></div></footer>
<script src="search-index.js"></script><script src="wiki.js"></script>
</body></html>
'''
os.makedirs(OUT,exist_ok=True); idx=[]
for t in ORDER+list(EXTRA):
    m=home() if t==HOME else page(t)
    open(f"{OUT}/{url(t)}","w").write(shell(t,m))
    idx.append({"u":url(t),"t":LABEL.get(t,t) if t==HOME else t,"s":SEC[t],"x":text(re.sub(r'^.*?</h1>','',m,flags=re.S))})
open(OUT+"/search-index.js","w").write("window.WIKI_INDEX="+json.dumps(idx,ensure_ascii=False)+";")
for f in("wiki.css","wiki.js"): open(f"{OUT}/{f}","w").write(open(f"{here}/{f}").read())
print(len(ORDER)+len(EXTRA),"pages")
