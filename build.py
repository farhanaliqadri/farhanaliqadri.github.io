#!/usr/bin/env python3
"""Builds the website from the data folder.   python3 build.py   ->  site/
Everything about the artist is in data/. The theme folder is the same for every artist."""
import hashlib,csv,json,html,shutil,sys,re,datetime,collections
from pathlib import Path
H=Path(__file__).parent;D=H/'data';e=lambda s:html.escape(str(s),True)
S=json.loads((D/'site.json').read_text('utf-8'));PRE=False
def table(n):
    p=D/n
    if not p.exists():return []
    with open(p,encoding='utf-8-sig',newline='') as f:return [{k:(v or '').strip() for k,v in r.items()} for r in csv.DictReader(f)]
KAL=table('kalam.csv');VID=[v for v in table('videos.csv') if v['status']!='dead'];ALB=table('albums.csv');PRG=[p for p in table('programmes.csv') if p.get('status')!='dead'];GAL=table('gallery.csv');SCH=table('schedule.csv')
RANK={c:i for i,c in enumerate(S['channel_order'])}
TODAY=datetime.date.today()
SINCE=max(0,(TODAY-datetime.date.fromisoformat(S.get('ages_as_of',TODAY.isoformat()))).days)   # days since the ages in the tables were read
for v in VID+PRG:
    v['v']=int(v['views'] or 0);s=int(v['seconds'] or 0);v['len']='' if not s else f'{s//3600}:{s%3600//60:02}:{s%60:02}' if s>=3600 else f'{s//60}:{s%60:02}'
    v['age']=(TODAY-datetime.date.fromisoformat(v['uploaded'])).days if v.get('uploaded') else int(v['about_days_old'] or 9999)+SINCE
by=collections.defaultdict(list)
for v in VID:by[v['kalam']].append(v)
LS=['urdu','sindhi','punjabi','saraiki','persian','arabic','bengali','balochi','original','roman','hindi','english']
lf=collections.defaultdict(dict)
for p in sorted((D/'lyrics').glob('*.txt')):
    i,l,_=p.name.rsplit('.',2);lf[i][l]=p.read_text('utf-8').strip()
for k in KAL:
    # his own channel first so the views go to him, then the official channels and labels, then other uploads; studio before live
    k['vs']=sorted(by.get(k['id'],[]),key=lambda v:(v['recording']=='Live',RANK.get(v['channel'],99),-v['v']))
    k['lyrics']={l:lf[k['id']][l] for l in LS if l in lf.get(k['id'],{})};k['v']=max([v['v'] for v in k['vs']] or [0])
    k['new']=min([v['age'] for v in k['vs']] or [9999])
MAIN=[k for k in KAL if k['vs']]
COL=sorted(by.get('',[]),key=lambda v:v['age'])
big=lambda n:(f'{n/1e6:.1f}' if n<1e7 else f'{n/1e6:.0f}').replace('.0','')+' million' if n>=1e6 else f'{n:,}'
day=lambda d:(lambda x:f'{x.day} {x:%B %Y}')(datetime.date.fromisoformat(d))
def ago(v):
    if v['uploaded']:return day(v['uploaded'])
    a=v['age'];return '' if a>9000 else 'This week' if a<8 else f'{round(a/7)} weeks ago' if a<30 else 'Last month' if a<60 else f'{a//30} months ago' if a<360 else '1 year ago' if a<730 else f'{a//365} years ago'
I={'share':'<path d="M17.500 15.300c-.9 0-1.700.4-2.300 1l-6-3.500a3.300 3.300 0 0 0 0-1.600l6-3.500a3.200 3.200 0 1 0-.8-1.500L8.300 9.700a3.200 3.200 0 1 0 0 4.600l6.100 3.500a3.200 3.200 0 1 0 3.100-2.500z"/>','search':'<path d="M10.5 3a7.5 7.5 0 0 1 5.9 12.1l4.9 4.9-1.4 1.400-4.900-4.900A7.500 7.500 0 1 1 10.500 3zm0 2a5.500 5.500 0 1 0 0 11 5.500 5.500 0 0 0 0-11z"/>','play':'<path d="M7 4v16l13-8z"/>','heart':'<path d="M12 20.500 4.600 13A5 5 0 0 1 11.700 6l.3.3.3-.3a5 5 0 0 1 7.100 7z"/>','home':'<path d="M12 3 3 10.500V21h6.500v-6h5v6H21V10.500z"/>','prev':'<path d="m15.500 4.500-7.500 7.500 7.500 7.500 1.800-1.800L11.600 12l5.700-5.700z"/>','next':'<path d="m8.500 4.500 7.500 7.500-7.500 7.500-1.800-1.800L12.400 12 6.700 6.300z"/>','close':'<path d="m5.400 4 6.600 6.600L18.600 4 20 5.400 13.400 12l6.600 6.600-1.400 1.400-6.600-6.600L5.400 20 4 18.600 10.600 12 4 5.400z"/>','wa':'<path d="M12 3a9 9 0 0 0-7.700 13.600L3 21l4.500-1.200A9 9 0 1 0 12 3zm0 1.800a7.200 7.200 0 1 1-3.900 13.200l-.3-.2-2.200.6.6-2.100-.2-.4A7.200 7.200 0 0 1 12 4.800zM9.200 7.900c-.6 0-1.400.7-1.400 1.900 0 1.900 2.700 5.300 6 5.300 1.300 0 2.200-.9 2.200-1.700 0-.4-1.700-1.200-2-1.200-.4 0-.7 1-1.100 1-.5 0-2.700-1.600-2.700-2.600 0-.3.6-.7.6-1.100 0-.3-.6-1.600-1.100-1.600z"/>','mode':'<path d="M12 3a9 9 0 1 0 9 9c0-.5 0-.9-.1-1.300A6 6 0 0 1 12.800 3.100 9 9 0 0 0 12 3z"/>','more':'<path d="M4 6h16v2H4zm0 5h16v2H4zm0 5h16v2H4z"/>'}
svg=lambda n:f'<svg viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'
# old videos have no large picture on YouTube (it answers with a grey box), so they use the normal one
SMALL=set((D/'small-picture.txt').read_text('utf-8').split()) if (D/'small-picture.txt').exists() else set()
def pic(i,yt,q='hqdefault'):
    if yt in SMALL:q='hqdefault'
    if not PRE:return f'https://i.ytimg.com/vi/{yt}/{q}.jpg'
    return f'preview-img/{i}.jpg' if i and (H/'preview-img'/f'{i}.jpg').exists() else ''
# a kalam can be in more than one language: 'Arabic, Urdu' (the first one is the language of its title)
tongues=lambda k:[x.strip() for x in k['language'].split(',') if x.strip()]
LC={'Punjabi':'pa','Sindhi':'sd','Saraiki':'skr','Persian':'fa','Arabic':'ar','Balochi':'bal'}
def ur(k,tag='p'):
    if not k['title_urdu']:return ''
    t1=(tongues(k)+[''])[0];c='naskh' if t1 in('Sindhi','Arabic','Balochi') else 'ur'
    return f'<{tag} class="{c}" lang="{LC.get(t1,"ur")}" dir="rtl">{e(k["title_urdu"])}</{tag}>'
# the red New sign: only for videos whose upload date is known, for two weeks
fresh=lambda v:bool(v.get('uploaded')) and 0<=(TODAY-datetime.date.fromisoformat(v['uploaded'])).days<=14
def tile(i,yt,name,ln,new=False):
    p=pic(i,yt);im=f'<img src="{p}" alt="" loading="lazy" width="480" height="270">' if p else f'<span class="noimg">{e(name)}</span>'
    return f'<div class="thumb">{im}{'<span class="new">New</span>' if new else ''}{f"<span class=len>{ln}</span>" if ln else ""}</div>'
def card(k,R,sub='',v=None):
    v=v or k['vs'][0];n=e(k['title_roman']);t=f'{ur(k)}<p class="rom">{n}</p>' if k['title_urdu'] else f'<p class="rom first">{n}</p>'
    return f'<li class="card"><a href="{R}kalam/{k["id"]}/index.html">{tile(k["id"],v["youtube"],k["title_roman"],v["len"],fresh(v))}{t}<p class="sub">{e(sub or ", ".join(x for x in(k["category"],k["language"]) if x))}</p></a><button class="save" data-save="{k["id"]}" aria-label="Save {n}">{svg("heart")}</button></li>'
def row(t,items,all='',id='',cls='',hidden=False):
    if not items and not hidden:return ''
    more=f"<button class=\"all\" data-open=\"all\" data-set='{e(json.dumps(all))}'>See all</button>" if all!='' else ''
    return f'<section class="row {cls}"{f" id={id}" if id else ""}{" hidden" if hidden else ""}><header class="wrap"><h2>{t}</h2>{more}<div class="arrows"><button class="icon" data-go="-1" aria-label="Back">{svg("prev")}</button><button class="icon" data-go="1" aria-label="Forward">{svg("next")}</button></div></header><ul class="strip{" albums" if cls=="alb" else ""}">{"".join(items)}</ul></section>'
pick=lambda f,n=18,key=lambda k:-k['v']:sorted([k for k in MAIN if f(k)],key=key)[:n]
def colcard(v):
    t=re.sub(r'\s*(\|+|\bI\b|-)\s*',' | ',re.sub(r'(muhammad )?farhan ali qadri','',v['title_on_youtube'],flags=re.I)).strip(' |');t=re.sub(r'(\s*\|\s*)+',' | ',t)
    return f'<li class="card"><a href="https://www.youtube.com/watch?v={v["youtube"]}" target="_blank" rel="noopener">{tile("",v["youtube"],t.split(" | ")[0],v["len"])}<p class="rom first">{e(t)}</p><p class="sub">{e(v["channel"])}</p></a></li>'
acover=lambda a:f'<img src="img/albums/{a["cover"]}" alt="" loading="lazy" width="300" height="300">' if a['cover'] else f'<span class="nocover">{e(a["title"])}</span>'
PW=S.get('programme_words',{})
def psub(p):return ', '.join(x for x in(p['date'],big(p['v'])+' views' if p['v'] else '') if x)
def pcard(p,R):
    return f'<li class="card"><a href="{R}{PW[p["type"]][0]}/index.html#{p["youtube"]}">{tile("",p["youtube"],p["title"],p["len"],fresh(p))}<p class="rom first">{e(p["title"])}</p><p class="sub">{e(psub(p))}</p></a></li>'
# share buttons: `to` is a page of this site, seen from its root
shr=lambda R,to,title,cls='btn line',word='Share':f'<button class="{cls}" data-share="{to}" data-title="{e(title)}"{"" if word else " aria-label=Share"}>{svg("share")}{word}</button>'
BY=lambda t:f'{t}, {S["name"]}'
def pages_nav(R,on):
    L=[(PW[t][0],PW[t][1]) for t in PW if any(p['type']==t for p in PRG)]+([('schedule','Schedule')] if SCH else [])
    return '<nav class="pills" aria-label="More videos">'+''.join(f'<a href="{R}{a}/index.html"{" aria-current=page" if a==on else ""}>{t}</a>' for a,t in L)+'</nav>'
ASK=collections.defaultdict(list)
for q in table('questions.csv'):ASK[q['youtube']].append(q)   # what each episode answers, and the minute where it starts
secs=lambda t:sum(int(x)*60**n for n,x in enumerate(t.split(':')[::-1])) if t else 0
def asks(p):
    return ''.join(f'<ul class="asks {c}" lang="{c}" dir="{d}">'+''.join(f'<li><button data-ask="{p["youtube"]}" data-at="{secs(q["starts_at"])}"><span>{e(q[l])}</span>{f"<time>{q['starts_at']}</time>" if q["starts_at"] else ""}</button></li>' for q in ASK[p['youtube']])+'</ul>' for l,c,d in(('urdu','ur','rtl'),('english','en','ltr'))) if ASK.get(p['youtube']) else ''
def prog(ty):
    def f(R):
        L=[p for p in PRG if p['type']==ty];q=L[0];sl,t,d,*ch=PW[ty]
        btn=lambda p:f'<button data-yt="{p["youtube"]}" data-ch="{e(p["channel"])}" aria-current="{"true" if p is q else "false"}">{tile("",p["youtube"],p["title"],p["len"])}<span><b>{e(p["title"])}</b><small>{e(psub(p))}</small></span></button>'
        p=pic('',q['youtube']);im=f'<img src="{p}" alt="" width="480" height="360">' if p else tile('','',q['title'],'')
        head=f'<div class="wrap head"><h1>{e(t)}</h1>{f"<p>{e(d)}</p>" if d else ""}{f'<p><a class="btn line" href="{e(ch[0])}" target="_blank" rel="noopener">Subscribe on YouTube</a></p>' if ch else ""}{pages_nav(R,sl)}</div>'
        play=f'<div class="player" data-id="" data-yt="{q["youtube"]}"><button aria-label="Play {e(q["title"])}">{im}<span class="go">{svg("play")}</span></button></div>'
        under=f'<p class="under">Video from <a href="https://www.youtube.com/watch?v={q["youtube"]}" target="_blank" rel="noopener">{e(q["channel"])} on YouTube</a></p>'
        if not any(p['youtube'] in ASK for p in L):
            return f'{head}<div class="wrap stagebox">{play}<h2 class="now">{e(q["title"])}</h2>{under}<p class="acts">{shr(R,"share/"+q["youtube"]+"/index.html",BY(q["title"]))}</p></div><div class="wrap"><ul class="grid clips">{"".join(f"<li class=card>{btn(p)}</li>" for p in L)}</ul></div>'
        li=yr='';years=len(L)>20
        for p in L:
            y=p['date'][-4:]
            if years and y!=yr:yr=y;li+=f'<li class="yr"><h3>{y}</h3></li>'
            li+=f'<li class="episode">{btn(p)}{asks(p)}</li>'
        lang='<div class="tabs" role="group" aria-label="Language of the questions"><button data-tongue="ur" aria-pressed="true" class="ur" lang="ur">اردو</button><button data-tongue="en" aria-pressed="false">English</button></div>'
        return f'''{head}<div class="eps" data-show="ur"><div class="wrap watch"><div>{play}{under}</div><div class="ep"><h2 class="now">{e(q["title"])}</h2><p class="when">{e(psub(q))}</p><p class="asks ur lbl" lang="ur" dir="rtl">اس ویڈیو میں</p><p class="asks en lbl">In this video</p><div class="nowasks">{asks(q)}</div><div class="acts"><a class="btn line" data-wa="{e(q["title"])}, {e(S["name"])}" href="https://wa.me/" target="_blank" rel="noopener">{svg("wa")}WhatsApp</a>{shr(R,"share/"+q["youtube"]+"/index.html",BY(q["title"]))}</div></div></div>
<div class="wrap"><div class="tools"><h2>{len(L)} {"episodes" if ty=="Vlog" else "videos"}</h2><input type="search" class="epfind" placeholder="Search the questions" aria-label="Search the questions" autocomplete="off">{lang}</div><p class="empty epnone" hidden>Nothing matches this. Try fewer words.</p><ul class="episodes">{li}</ul></div></div>'''
    return f
def gallery(R):
    o='';secs=list(dict.fromkeys(g['section'] for g in GAL))
    for s in secs:
        o+=f'<section class="wrap shots"><h2>{e(s)}</h2><ul>'+''.join(f'<li><button data-photo="{R}img/gallery/{g["file"]}" data-cap="{e(g["caption"])}" data-name="{g["file"][:-4]}"><img src="{R}img/gallery/{g["file"].replace(".jpg","-s.jpg")}" alt="{e(g["caption"])}" loading="lazy" width="{g["width"]}" height="{g["height"]}"><span>{e(g["caption"])}</span></button></li>' for g in GAL if g['section']==s)+'</ul></section>'
    return f'<div class="wrap head"><h1>Gallery</h1></div>{o}'
def schedule(R):
    C=S['contact'];c=''.join(f'<li data-date="{x["date"]}"><time datetime="{x["date"]}">{day(x["date"])}</time><div><b>{e(x["city"])}</b><span>{e(", ".join(y for y in(x["venue"],x["time"]) if y))}</span></div></li>' for x in sorted(SCH,key=lambda x:x['date'],reverse=True))
    return f'''<div class="wrap head"><h1>Mehfil schedule</h1>{pages_nav(R,'schedule')}</div><div class="wrap dates"><h2>Coming up</h2><ul id="coming"></ul><p class="none">No date has been announced yet. New dates will be listed here.</p><p><a class="btn solid" href="{R}contact/index.html">Book a mehfil</a></p><h2>Past mehfils</h2><ul id="past">{c}</ul></div>'''
def home():
    R='';feat=sorted([k for k in MAIN if k['featured']],key=lambda k:(PRE and not pic(k['id'],''),int(k['featured'])));sl=''
    for n,k in enumerate(feat):
        v=k['vs'][0];p=pic(k['id'],v['youtube'],'maxresdefault');h='h1' if n==0 else 'h2'
        w='Poet: '+k['poet'] if k['poet'] else f"{big(k['v'])} views on YouTube" if k['v']>=1e6 else f"New on {v['channel']}’s channel, {ago(v)}"
        im=f'<img src="{p}" alt="" width="1280" height="720"{" fetchpriority=high" if n==0 else " loading=lazy"}>' if p else tile('','',k['title_roman'],'')
        sl+=f'<article class="slide">{f"<div class=glow style=background-image:url({p})></div>" if p else ""}<div class="pic">{im}</div><div class="txt">{ur(k)}<{h} class="rom{"" if k["title_urdu"] else " big"}">{e(k["title_roman"])}</{h}><p class="by">{e(w)}</p><div class="acts"><a class="btn solid" href="kalam/{k["id"]}/index.html">{svg("play")}Play</a>'+(f'<a class="btn line" href="kalam/{k["id"]}/index.html#lyrics">Read lyrics</a>' if k['lyrics'] else '')+'</div></div></article>'
    K={k['id']:k for k in MAIN};own=sorted([v for v in VID if v['channel']==S['own_channel'] and v['kalam'] in K],key=lambda v:v['age'])
    seen=set();oc=[]
    for v in own:
        if v['kalam'] not in seen:seen.add(v['kalam']);oc.append(card(K[v['kalam']],R,ago(v),v))
    new=sorted([v for v in VID if v['kalam'] in K and v['recording']!='Live'],key=lambda v:v['age']);nc=[];seen=set()
    for v in new:
        if v['kalam'] not in seen:seen.add(v['kalam']);nc.append(card(K[v['kalam']],R,ago(v),v))
    cnt=collections.Counter(k['album'] for k in MAIN)
    al=[f"<li><button data-open=\"all\" data-set='{e(json.dumps({'album':a['title']}))}'>{acover(a)}<b>{e(a['title'])}</b><small>{cnt[a['title']]} kalam</small></button></li>" for a in ALB if cnt[a['title']]]
    prow=lambda t:row(PW[t][1],[pcard(p,R) for p in PRG if p['type']==t][:14]).replace('<div class="arrows">',f'<a class="all" href="{PW[t][0]}/index.html">See all</a><div class="arrows">',1) if t in PW else ''
    L=lambda f,all,**q:([card(k,R) for k in pick(f,**q)],all)
    return f'''<section class="hero" aria-label="Featured kalam"><div class="slides">{sl}</div><div class="steps"><button class="icon" data-slide="-1" aria-label="Previous featured kalam">{svg("prev")}</button><button class="icon" data-slide="1" aria-label="Next featured kalam">{svg("next")}</button></div></section>
{row('Recently watched',[],id='recent',hidden=True)}{row(f"From {e(S['name'])}’s own channel",oc[:18])}{row('Your saved kalam',[],id='saved',hidden=True)}{row('New arrivals',nc[:18])}{row('Most watched',[card(k,R,big(k['v'])+' views') for k in pick(lambda k:1)],{})}
{row('Albums',al,cls='alb')}{row('Naat',*L(lambda k:k['category']=='Naat',{'category':'Naat'}))}{row('Hamd',*L(lambda k:k['category']=='Hamd',{'category':'Hamd'}))}{row('Manqabat',*L(lambda k:k['category']=='Manqabat',{'category':'Manqabat'}))}{row('Sindhi kalam',*L(lambda k:'Sindhi' in tongues(k),{'language':'Sindhi'}))}{row('Punjabi and Saraiki kalam',*L(lambda k:{'Punjabi','Saraiki'}&set(tongues(k)),''))}{row('Live from mehfils',[card(k,R,big(next(v['v'] for v in k['vs'] if v['recording']=='Live'))+' views',next(v for v in k['vs'] if v['recording']=='Live')) for k in pick(lambda k:any(v['recording']=='Live' for v in k['vs']))],'')}{prow('Mehfil')}{prow('Vlog')}{prow('Interview')}{prow('Live')}{row('Collections and full albums',[colcard(v) for v in COL[:20]],'')}'''
TAB={'urdu':('اردو','ur','ur','rtl'),'sindhi':('سنڌي','naskh','sd','rtl'),'punjabi':('پنجابی','ur','pa','rtl'),'saraiki':('سرائیکی','ur','skr','rtl'),'persian':('فارسی','ur','fa','rtl'),'arabic':('العربية','naskh','ar','rtl'),'bengali':('Bengali','ro','bn','ltr'),'balochi':('بلوچی','naskh','bal','rtl'),'original':('Original','ur','ur','rtl'),'roman':('Roman','ro','ur-Latn','ltr'),'hindi':('हिन्दी','hi','hi','ltr'),'english':('English','en','en','ltr')}
def page(k,R):
    vs=k['vs'];lead=vs[0];n=e(k['title_roman']);note=S.get('lyric_notes',{}).get(k['id'],'')
    f=[('Poet',e(k['poet'])),('Album',f"<button data-open=\"all\" data-set='{e(json.dumps({'album':k['album']}))}'>{e(k['album'])}</button>" if k['album'] else ''),('Year',k['year']),('Category',k['category']),('Language',k['language']),('Zikr or duff',k['zikr']),('On YouTube',e(ago(lead))),('Views',big(lead['v']) if lead['v'] else '')]
    facts=''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in f if b)
    p=pic(k['id'],lead['youtube'],'maxresdefault');im=f'<img src="{p}" alt="" width="1280" height="720">' if p else tile('','',k['title_roman'],'')
    wa0=' '.join(x for x in(k['title_urdu'],k['title_roman'],'-',S['name']) if x)
    ly=k['lyrics'];sheet='';org=[l for l in ly if l not in('urdu','roman','hindi','english')]
    if org and 'urdu' in ly:ly={**{l:ly[l] for l in org},**{l:x for l,x in ly.items() if l not in org}}
    tab=lambda l:'اردو ترجمہ' if l=='urdu' and org else TAB[l][0]
    if ly:
        rt=lambda l:TAB[l][3]=='rtl'
        t=''.join(f'<button role="tab" id="t-{l}" aria-controls="p-{l}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}" class="{TAB[l][1] if rt(l) else ""}">{tab(l)}</button>' for i,l in enumerate(ly))
        b=''.join(f'<div role="tabpanel" id="p-{l}" aria-labelledby="t-{l}" class="lyric {TAB[l][1]}" lang="{TAB[l][2]}" dir="{TAB[l][3]}"{"" if i==0 else " hidden"}>'+''.join('<p>'+'<br>'.join(e(q) for q in s.split('\n'))+'</p>' for s in re.split(r'\n\s*\n',x) if s.strip())+'</div>' for i,(l,x) in enumerate(ly.items()))
        cr=(f'Poet: <b>{e(k["poet"])}</b>' if k['poet'] else 'Do you know the poet of this kalam? Tell us from the Contact page.')+(f'<br>English translation: <b>{e(k["translator"])}</b>' if k['translator'] else '')
        sheet=f'<section class="sheet" id="lyrics"><div class="wrap"><div class="tools"><h2>Lyrics</h2><div class="tabs" role="tablist" aria-label="Lyrics script">{t}</div><div class="size"><button data-size="-0.1" aria-label="Smaller text">A−</button><button data-size="0.1" aria-label="Larger text">A+</button>{shr(R,"kalam/"+k["id"]+"/index.html#lyrics","Lyrics: "+wa0,"icon","")}</div></div>{b}{f"<p class=credit>{e(note)}</p>" if note else ""}<p class="credit">{cr}</p></div></section>'
    ver=''
    if len(vs)>1:
        def lab(v):
            t=re.sub(r'(muhammad )?farhan ali qadri|with subtitles','',v['title_on_youtube'],flags=re.I)
            return ('Live, ' if v['recording']=='Live' else '')+(big(v['v'])+' views' if v['v'] else '')
        c=''.join(f'<li><button data-yt="{v["youtube"]}" data-ch="{e(v["channel"])}" aria-current="{"true" if v is lead else "false"}">{tile(k["id"],v["youtube"],"",v["len"])}<div><b>{e(v["channel"])}</b><small>{e(lab(v))}<br>{e(ago(v))}</small></div></button></li>' for v in vs)
        ver=f'<section class="row"><header class="wrap"><h2>{len(vs)} versions of this kalam</h2></header><div class="wrap"><ul class="versions">{c}</ul></div></section>'
    same=[x for x in MAIN if x is not k and k['album'] and x['album']==k['album']];rest=[x for x in pick(lambda x:x['category']==k['category'],30) if x is not k and x not in same]
    more=row('More from this album',[card(x,R) for x in same])+row(f'More {k["category"].lower() or "kalam"}',[card(x,R) for x in rest[:14]],{'category':k['category']} if k['category'] else {})
    if PRE:more=''
    wa=' '.join(x for x in(k['title_urdu'],k['title_roman'],'-',S['name']) if x)
    return f'''<div class="wrap watch"><div><div class="player" data-id="{k["id"]}" data-yt="{lead["youtube"]}"><button aria-label="Play {n}">{im}<span class="go">{svg("play")}</span></button></div><p class="under">Video from <a href="https://www.youtube.com/watch?v={lead["youtube"]}" target="_blank" rel="noopener">{e(lead["channel"])} on YouTube</a></p></div>
<div class="about">{ur(k)}<h1>{n}</h1><div class="acts"><button class="btn line keep" data-save="{k["id"]}">{svg("heart")}<span>Save</span></button><a class="btn line" data-wa="{e(wa)}" href="https://wa.me/?text={e(wa)}" target="_blank" rel="noopener">{svg("wa")}WhatsApp</a>{shr(R,"kalam/"+k["id"]+"/index.html",wa)}</div><dl class="facts">{facts}</dl></div></div>{sheet}{ver}{more}'''
def about(R):
    A=S['about'];ch=''.join(f'<li><a class="btn line" href="{b}" target="_blank" rel="noopener">{e(a)}</a></li>' for a,b in S['channels'])
    return f'''<div class="wrap prose"><span class="mark" aria-hidden="true"></span><div><h1>{e(S["name"])}</h1>{''.join(f'<p>{e(p)}</p>' for p in A['text'])}<dl class="facts">{''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a,b in A['facts'])}</dl></div></div>{f'<div class="wrap block"><h2>{e(S["story"]["title"])}</h2><p class="lead">{e(S["story"]["line"])}</p><p><a class="btn solid" href="{R}story/index.html">Read his story</a></p></div>' if STORY else ''}<div class="wrap block"><h2>On YouTube</h2><ul class="links">{ch}</ul></div>'''+row('Most watched',[card(k,R,big(k['v'])+' views') for k in pick(lambda k:1)],{})
STORY={l:(D/f'story-{l}.txt').read_text('utf-8') for l in('urdu','english') if S.get('show_story',True) and (D/f'story-{l}.txt').exists()}
def tale(R):
    # data/story-urdu.txt: a line with # starts a chapter, a line with @ lists the vlogs it comes from
    W=S['story'];Q={p['youtube']:p for p in PRG};tabs=pan=''
    for i,(l,x) in enumerate(STORY.items()):
        rt=l=='urdu';toc=ch=''
        for n,c in enumerate(re.split(r'(?m)^# ',x)[1:]):
            h,_,b=c.partition('\n');ids=re.search(r'(?m)^@ (.+)$',b);b=re.sub(r'(?m)^@ .+$','',b)
            toc+=f'<li><a href="#{l}-{n+1}">{e(h)}</a></li>'
            src=''.join(f'<li><a href="https://www.youtube.com/watch?v={y}" target="_blank" rel="noopener">{svg("play")}<span lang="en" dir="ltr">{e(Q[y]["title"])}</span><small lang="en" dir="ltr">{e(Q[y]["date"])}</small></a></li>' for y in(ids[1].split() if ids else []))
            ch+=f'<section id="{l}-{n+1}"><h2>{e(h)}</h2>'+''.join(f'<p>{e(q.strip())}</p>' for q in re.split(r'\n\s*\n',b) if q.strip())+(f'<div class="src"><h3>{e(W[l]["sources"])}</h3><ul>{src}</ul></div>' if src else '')+'</section>'
        c='ur' if rt else 'en'
        tabs+=f'<button role="tab" id="t-{l}" aria-controls="p-{l}" aria-selected="{"false" if i else "true"}" tabindex="{-1 if i else 0}" class="{c if rt else ""}">{"اردو" if rt else "English"}</button>'
        pan+=f'<div role="tabpanel" id="p-{l}" aria-labelledby="t-{l}" class="tale {c}" lang="{c}" dir="{"rtl" if rt else "ltr"}"{" hidden" if i else ""}><p class="origin">{e(W[l]["note"])} <a href="{e(W["channel"])}" target="_blank" rel="noopener">{e(W[l]["channel"])}</a></p><nav class="toc" aria-label="{e(W[l]["chapters"])}"><ul>{toc}</ul></nav>{ch}</div>'
    return f'<div class="wrap head"><h1>{e(W["title"])}</h1><p>{e(W["line"])}</p></div><div class="wrap"><div class="tools"><div class="tabs" role="tablist" aria-label="Language">{tabs}</div><div class="size"><button data-size="-0.1" aria-label="Smaller text">A−</button><button data-size="0.1" aria-label="Larger text">A+</button>{shr(R,"story/index.html",BY(W["title"]),"icon","")}</div></div>{pan}</div>'
SOC=[x for x in S['social'] if x['url'] and x.get('show')!='no']
def contact(R):
    C=S['contact'];s=SOC
    ln=''.join(f'<li><a class="btn line" href="{x["url"]}" target="_blank" rel="noopener">{e(x["name"])}</a></li>' for x in s)
    wa=f'<p>To book {e(S["name"])} for a mehfil, send the city, date and venue on WhatsApp.</p><a class="btn solid" href="https://wa.me/{C["whatsapp"]}" target="_blank" rel="noopener">{svg("wa")}Book on WhatsApp</a>' if C['whatsapp'] else f'<p>{e(C["note"])}</p>'
    return f'<div class="wrap prose one"><div><h1>Contact</h1>{wa}</div></div><div class="wrap block"><h2>Follow</h2><ul class="links">{ln}</ul></div>'
def social(R):
    o=''
    for x in SOC:
        if not x.get('embed'):continue
        fr=f'<div class="feed" style="--h:{x.get("height","640px")}"><div data-src="{e(x["embed"])}" data-title="{e(x["name"])} posts"><p>{e(x["name"])} posts load here.</p></div></div>'
        o+=f'<section><h2>{e(x["name"])}</h2>{fr}<p class="under"><a href="{x["url"]}" target="_blank" rel="noopener">Open {e(x["name"])}</a></p></section>'
    return f'<div class="wrap prose one"><div><h1>Social Media</h1><p>{"New posts appear here by themselves, straight from his own pages." if o else "Facebook, Instagram and TikTok posts will show here once the page links are added."}</p></div></div><div class="wrap feeds">{o}</div>'
HAS=lambda t:t in PW and any(p['type']==t for p in PRG)
NAV=[(a,t) for a,t,ok in(('mehfils','Mehfils',PRG),('vlogs','Vlogs',HAS('Vlog')),('interviews','Interviews',HAS('Interview')),('gallery','Gallery',GAL),('posts','Social Media',any(x.get('embed') for x in SOC)),('about','About',1),('contact','Contact',1)) if ok]
EXTRA=[(PW[t][0],PW[t][1]) for t in PW if HAS(t) and PW[t][0] not in dict(NAV)]+([('story',S['story']['title'])] if STORY else [])+([('schedule','Schedule')] if SCH else [])
NEW='<i class="new">New</i>';DOT='<i class="dot" data-dot hidden></i>'
NEWCAT={k['category'] for k in MAIN if any(fresh(v) for v in k['vs'])};NEWPAGE={PW[p['type']][0] for p in PRG if fresh(p) and p['type'] in PW}
def shell(body,R,title,desc,img='',extra=''):
    img=img or (S['site_url'].rstrip('/')+'/img/share.jpg' if S['site_url'] else '')
    opt=lambda n,label,vals:f'<select name="{n}" aria-label="{label}"><option value="">{label}</option>'+''.join(f'<option>{e(v)}</option>' for v in vals)+'</select>'
    u=lambda c:sorted({k[c] for k in MAIN if k[c]})
    fl=opt('category','Category',[c for c in('Hamd','Naat','Manqabat','Sufi Kalam','Mili Naghma','Others') if c in u('category')])+opt('language','Language',sorted({t for k in MAIN for t in tongues(k)}))+opt('zikr','Zikr or duff',[z for z in('With Zikr','With Duff','Without Zikr') if z in u('zikr')])+opt('live','Studio or live',['Studio','Live'])+opt('album','Album',u('album'))+opt('year','Year',u('year')[::-1])+opt('lyrics','Lyrics',['Yes'])
    nav=''.join(f"<button data-open=\"all\" data-set='{json.dumps(s)}'>{t}{NEW if NEWCAT&set(s.values()) else ''}</button>" for t,s in(('Hamd',{'category':'Hamd'}),('Naat',{'category':'Naat'}),('Manqabat',{'category':'Manqabat'}),('Lyrics',{'lyrics':'Yes'})))+''.join(f'<a href="{R}{p}/index.html">{t}{DOT if p=="posts" else NEW if p in NEWPAGE else ""}</a>' for p,t in NAV)
    ch=', '.join(f'<a href="{b}" target="_blank" rel="noopener">{e(a)}</a>' for a,b in S['channels'])
    note=f'<p>{e(S["sample_note"])}</p>' if S.get('sample_note') else ''
    og=f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">'+(f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">' if img else '')+('<meta name="robots" content="noindex,nofollow">' if S.get('hidden_until_launch') and not PRE else '')
    va=lambda m:';'.join(f'--{a}:{b}' for a,b in S['colours'][m].items())
    ms='<meta name="claude:search" content="Preview of a streaming-style website for a naat khwan with about 320 kalam: a featured banner, rows of hamd, naat and manqabat that scroll sideways, album covers, spelling-proof search with filters, kalam pages with lyrics in several scripts, and pages for complete mehfils, interviews, vlogs, a photo gallery, the mehfil schedule, posts, about and contact. Dark by default with a light mode.">' if PRE else ''
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{e(title)}</title>{ms}<meta name="description" content="{e(desc)}"><meta name="theme-color" content="{S['colours']['dark']['ground']}">{og}
<link rel="icon" href="{R}img/mark-icon.svg" type="image/svg+xml">{'' if PRE else f'<link rel="apple-touch-icon" href="{R}img/icon-180.png"><link rel="manifest" href="{R}site.webmanifest">'}<link rel="preload" href="{R}fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin><style>:root{{{va("dark")}}}:root[data-look=light]{{{va("light")}}}</style><link rel="stylesheet" href="{R}style.css{VER("style.css")}"><script>try{{if(localStorage.getItem('look')==='light')document.documentElement.dataset.look='light'}}catch(e){{}}</script></head><body>
<div class="bar"><div class="wrap"><a class="brand" href="{R}index.html"><span class="mark" aria-hidden="true"></span>{e(S['name'])}</a><nav class="nav" aria-label="Main menu">{nav}</nav><button class="find" data-open="all" aria-label="Search">{svg('search')}<span>Search</span></button><button class="icon" id="look" aria-label="Light or dark look">{svg('mode')}</button></div></div>
<main>{body}</main>
<footer class="foot"><div class="ajrak"></div><div class="wrap"><span class="mark" aria-hidden="true"></span><div><p>Videos play from YouTube: his own channels ({ch}), the labels that released them, and other uploads where no official one exists.</p><p class="flinks">{"".join(f'<a href="{R}{p}/index.html">{t}</a>' for p,t in NAV[:3]+EXTRA+NAV[3:])}</p>{shr(R,"index.html",S["name"]+" website","btn line","Share this website")}{note}</div></div></footer>
<nav class="dock" aria-label="Main"><a href="{R}index.html">{svg('home')}Home</a><button data-open="all">{svg('search')}Search</button><button data-open="saved">{svg('heart')}Saved</button><button data-menu>{svg('more')}More{DOT}</button></nav>
<div class="menu" id="menu" hidden>{nav}{"".join(f'<a href="{R}{p}/index.html">{t}</a>' for p,t in EXTRA)}</div>
<div class="panel" id="panel" role="dialog" aria-modal="true" aria-labelledby="ptitle" hidden><div class="top"><div class="wrap"><h2 class="sr" id="ptitle">Search</h2><div class="field"><input id="q" type="search" placeholder="Search in Urdu or Roman" autocomplete="off" aria-label="Search in Urdu or Roman"><button class="icon" id="close" aria-label="Close search">{svg('close')}</button></div><div class="filters">{fl}<button id="clear" hidden>Clear</button></div></div></div><div class="wrap"><p class="count" id="count" role="status"></p><p class="empty" id="none" hidden></p><ul class="grid" id="results"></ul></div></div>
{extra}<script>window.ROOT={json.dumps(R)};window.PREVIEW={json.dumps(PRE)};window.SITE={json.dumps(S['site_url'])}</script><script src="{R}data.js{VER("data.js")}"></script><script src="{R}app.js{VER("app.js")}"></script></body></html>'''
# a changed file gets a new address, so visitors never see an old copy with a new page
VERS={}
VER=lambda f:'' if PRE else '?'+VERS[f]
def main(out,pre):
    global PRE;PRE=pre
    shutil.rmtree(out,ignore_errors=True);shutil.copytree(H/'theme',out)
    AU={a['title']:a['title_urdu'] for a in ALB}
    idx=[dict(id=k['id'],yt=k['vs'][0]['youtube'],urdu=k['title_urdu'],roman=k['title_roman'],also=k['also_spelled'],hindi=k['title_hindi'],cat=k['category'],lang=tongues(k),zikr=k['zikr'],live=[x for x,t in(('Studio',any(v['recording']!='Live' for v in k['vs'])),('Live',any(v['recording']=='Live' for v in k['vs']))) if t],album=k['album'],albumUrdu=AU.get(k['album'],''),year=k['year'],poet=k['poet'],len=k['vs'][0]['len'],views=k['v'],lyr='Yes' if k['lyrics'] else '',**({'local':pic(k['id'],'')} if pre else {})) for k in MAIN]
    (out/'data.js').write_text('window.KALAM='+json.dumps(idx,ensure_ascii=False,separators=(',',':'))+';','utf-8')
    for f in('style.css','app.js','data.js'):VERS[f]=hashlib.md5((out/f).read_bytes()).hexdigest()[:8]
    if pre:shutil.copytree(H/'preview-img',out/'preview-img')
    # lets a phone keep the site as an icon that opens like an app
    G=S['colours']['dark']['ground'];(out/'site.webmanifest').write_text(json.dumps(dict(name=S['name'],short_name=S.get('short_name',S['name']),start_url='./index.html',scope='./',display='standalone',background_color=G,theme_color=G,icons=[dict(src=f'img/icon-{n}.png',sizes=f'{n}x{n}',type='image/png',purpose=u) for n in(192,512) for u in('any','maskable')]),ensure_ascii=False,indent=1),'utf-8')
    pages={'posts':(social,'Social Media','Latest posts from Facebook, Instagram and TikTok.'),'about':(about,'About '+S['name'],S['description']),'contact':(contact,'Contact','Contact '+S['name'])}
    for t in PW:
        if any(p['type']==t for p in PRG):pages[PW[t][0]]=(prog(t),PW[t][1],PW[t][1]+': '+S['name'])
    if GAL:pages['gallery']=(gallery,'Gallery','Photos, awards and newspaper cuttings of '+S['name'])
    if SCH:pages['schedule']=(schedule,'Mehfil schedule','Mehfil dates of '+S['name'])
    if STORY:pages['story']=(tale,S['story']['title'],S['story']['line'])
    if GAL:shutil.copytree(D/'gallery',out/'img'/'gallery')
    ext=''.join(f'<template id="page-{k["id"]}">{page(k,"")}</template>' for k in MAIN if not pre or k['id'] in KEEP)+''.join(f'<template id="page-{i}">{f("")}</template>' for i,(f,_,_) in pages.items()) if pre else ''
    (out/'index.html').write_text(shell(home(),'',S['name']+' official website'+(' (sample)' if pre else ''),S['description'],extra=ext),'utf-8')
    if not pre:
        for k in MAIN:
            p=out/'kalam'/k['id'];p.mkdir(parents=True)
            (p/'index.html').write_text(shell(page(k,'../../'),'../../',f"{k['title_roman']} by {S['name']}",', '.join(x for x in(k['title_urdu'],k['title_roman'],k['category'],('Poet: '+k['poet']) if k['poet'] else '') if x),pic(k['id'],k['vs'][0]['youtube'],'maxresdefault')),'utf-8')
        def card_page(i,t,d,img,to):
            q=out/'share'/i;q.mkdir(parents=True);b=S['site_url'].rstrip('/');u=f'{b}/share/{i}/index.html' if b else '';img=img if img.startswith('http') else (b+'/'+img if b else '')
            (q/'index.html').write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(t)}</title><meta name="robots" content="noindex"><meta name="description" content="{e(d)}"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:type" content="website">'+(f'<meta property="og:url" content="{u}">' if u else '')+(f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">' if img else '')+f'<script>location.replace("../../{to}")</script></head><body><a href="../../{to}">{e(t)}</a></body></html>','utf-8')
        for p in PRG:
            if p['type'] in PW:card_page(p['youtube'],BY(p['title']),PW[p['type']][1]+(', '+p['date'] if p['date'] else ''),pic('',p['youtube'],'maxresdefault'),f"{PW[p['type']][0]}/index.html#{p['youtube']}")
        for g in GAL:card_page('photo-'+g['file'][:-4],BY(g['caption']),g['section'],'img/gallery/'+g['file'],'gallery/index.html#'+g['file'][:-4])
        for i,(f,t,d) in pages.items():
            (out/i).mkdir();(out/i/'index.html').write_text(shell(f('../'),'../',t+(' | '+S['name'] if i!='about' else ''),d),'utf-8')
    print(out.name,len(MAIN),'kalam,',len(VID),'videos,',sum(bool(k['lyrics']) for k in MAIN),'with lyrics,',round(sum(f.stat().st_size for f in out.rglob('*') if f.is_file())/1e6,1),'MB, home',round((out/'index.html').stat().st_size/1e3),'KB')
KEEP={k['id'] for k in MAIN}
if __name__=='__main__':
    main(H/'site',False)
    if '--preview' in sys.argv:main(H/'preview',True)
