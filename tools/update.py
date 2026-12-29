#!/usr/bin/env python3
"""Daily check: adds new videos from the channels in data/site.json (youtube_feeds) straight to the site's data.
It reads YouTube's public channel feeds, so it needs no key and no password. Shorts and old videos are not added.
  goes_to "kalam": a kalam the site already has gets one more version; anything else becomes a new kalam.
  goes_to "vlogs": the video joins the Vlogs page.
Nothing is guessed: poet, category and language are filled only when YouTube's own title or description says them.
What was added, and what is still blank, is listed in data/added-automatically.csv."""
import csv,json,re,sys,time,datetime,unicodedata,urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'data'
NS={'a':'http://www.w3.org/2005/Atom','yt':'http://www.youtube.com/xml/schemas/2015','m':'http://search.yahoo.com/mrss/'}
def read(n):
    with open(D/n,encoding='utf-8-sig',newline='') as f:r=csv.DictReader(f);L=list(r);return r.fieldnames,L
def write(n,F,L):
    with open(D/n,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,F);w.writeheader();w.writerows(L)
def word(w):
    # same spelling-proof key as the site's search: mein/main, hoon/hun, Tere/Tairay become one
    w=re.sub('[^a-z]','',re.sub('[\u0300-\u036f]','',unicodedata.normalize('NFD',w.lower())))
    for a,b in(('kh','x'),('gh','g'),('sh','S'),('ch','C'),('ph','f')):w=w.replace(a,b)
    w=re.sub('([bdtjpk])h',r'\1',w);w=re.sub('[qc]','k',w).replace('z','j');f='a' if re.match('[aeiou]',w) else ''
    w=f+re.sub(r'(.)\1+',r'\1',re.sub('[aeiouyvw]','',w[:1]+w[1:].replace('h','')));return re.sub('n$','',w) if len(w)>1 else w
def key(s):return ' '.join(x for x in(word(w) for w in re.split(r"[\s,.\-/()\[\]_]+",s)) if x)
NOISE=re.compile(r"\b(muhammad )?farhan(ali)? ?(ali )?qadri\b|\b(official|lyrical|full|hd|audio|video|videos|new|best|latest|super ?hit|superhit|beautiful+|heart touching|emotional|special|spaicial|spacial|coming soon|tital|title)\b|\b(\d+(st|nd|rd|th) august|mill?i naghma|kalaam|kalam|kalams|naat|naats|manqabat|manqabats|hamd|nasheed|noha)\b|\b(rabi ?-?(ul)?-?u?l? ?-?a+w+al|rabi ul awwal|rabiulaw+al|ram[zd]an|muhar+[aue]m|(12|13)( |-)?|rajab( |-)?ul( |-)?murajab|eid milad( |-)un( |-)nabi|rajab|shaban|eid)\b|\b(sindhi|punjabi|urdu|saraiki|balochi|bangali|bengali)\b|\b20\d\d(-\d\d)?\b|#\S+|\b(ki|ka|ke)\b(?=\s*$)",re.I)
GROUP=re.compile(r"\btop ?\d+|juke ?box|non ?stop|mash ?up|\bcollection\b|\b(kalams|naats|manqabats|videos)\b|full album",re.I)
EDGE=re.compile(r"^(?:(?:muhammad )?farhan ali qadri|official|lyrical|new|latest|super ?hit|best|by)\b[\s:.,-]*|[\s:.,-]*\b(?:(?:by )?(?:muhammad )?farhan ali qadri|official|lyrical|video|audio|new|super ?hit|20\d\d(?:-\d\d)?|coming soon)$",re.I)
letters=lambda s:len(re.findall('[A-Za-z\u0600-\u06ff]',s))
PERSON=re.compile(r'[\s&]*(\w+ ){1,3}(qadri|soomro|attari|chishti|naqshbandi)\s*',re.I)
def pieces(t):
    """the parts of a YouTube title that can be the name of a kalam"""
    t=re.sub(r"[^\w\s|:'’.,&/()\-\u0600-\u06ff]",' ',re.sub(r'#\S+',' ',t));out=[]
    for p in re.split(r'\s*\|+\s*|\s+I{1,2}\s+|\s+[-–—:]+\s*|\s*[-–—]+\s+',t):
        rest=letters(NOISE.sub(' ',p))
        if rest<4 or rest<.3*letters(p) or PERSON.fullmatch(p):continue   # a season, a label or another reciter
        while True:
            q=EDGE.sub('',p.strip(" -–|.,&'/")).strip(" -–|.,&'/")
            if q==p:break
            p=q
        if letters(p)>=4 and not PERSON.fullmatch(p):out.append(re.sub(r'\s+',' ',p))
    return out
def keys(s):
    q=key(s);w=word(re.sub(r'\W','',s));return [x for x in(q,'='+w if len(w)>=4 else '') if x]
def aliases(K,V):
    A={};T={}   # T: a kalam's own title wins when two kalams share a name
    for k in K:
        for q in keys(k['title_roman']):T.setdefault(q,set()).add(k['id'])
        for s in [k['title_roman']]+k['also_spelled'].split(' / '):
            for q in keys(s):A.setdefault(q,set()).add(k['id'])
    for v in V:
        P=pieces(v['title_on_youtube']) if v['kalam'] else []
        if len(P)==1:
            for q in keys(P[0]):A.setdefault(q,set()).add(v['kalam'])
    A.update({q:h for q,h in T.items() if len(h)==1});return A
def find(p,A):
    for q in keys(p):
        h=A.get(q)
        if h:return next(iter(h)) if len(h)==1 else None
    q=key(p);n=len(q.split())
    if n>=2 and len(q.replace(' ',''))>=6:
        c={i for a,s in A.items() if a[0]!='=' and (a.startswith(q+' ') or n>=3 and len(a.split())>=3 and q.startswith(a+' ')) for i in s}
        if len(c)==1:return next(iter(c))
def sort(title,A):
    """-> (kalam id or None, name for a new kalam, is it a collection)"""
    P=pieces(title);F=[find(p,A) for p in P];H=set(filter(None,F))
    if GROUP.search(title) or len(H)>1:return None,'',True
    if P and F[0]:return F[0],'',False
    return None,(P[0] if P else re.sub(r'\s+',' ',title).strip()),False
def said(title,desc):
    c='Manqabat' if re.search(r'\bmanqabat',title,re.I) else 'Hamd' if re.search(r'\bhamd\b',title,re.I) else 'Naat' if re.search(r'\bnaat\b',title,re.I) else ''
    l=next((b for a,b in(('sindhi','Sindhi'),('punjabi','Punjabi'),('saraiki|siraiki','Saraiki'),('balochi','Balochi'),('ba?e?ngali','Bengali'),('urdu','Urdu')) if re.search(r'\b('+a+r')\b',title,re.I)),'')
    m=re.search(r'(?im)^[^\w\n]*(?:lyrics?|lyricist|poet|poetry|shayar|kalam by|written by)(?: by)?\s*[:\-–]\s*([^\n]{3,60})$',desc or '')
    p=re.sub(r'[^\w\s.\'-]','',m[1]).strip() if m else ''
    return c,l,'' if re.search(r'\d{4,}|http|unknown|farhan',p,re.I) else p,'With Duff' if re.search(r'\bd[ah]?[ua]ff?\b|دف',title,re.I) else ''
def feed(url):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r:return r.read()
        except Exception as x:
            err=x;time.sleep(4*(n+1))
    raise err
def entries(xml):
    for x in ET.fromstring(xml).findall('a:entry',NS):
        s=x.find('.//m:statistics',NS)
        yield dict(id=x.findtext('yt:videoId','',NS),title=x.findtext('a:title','',NS).strip(),date=x.findtext('a:published','',NS)[:10],desc=x.findtext('.//m:description','',NS) or '',views=s.get('views','') if s is not None else '')
def main(get=feed,today=None):
    today=today or datetime.date.today().isoformat();S=json.loads((D/'site.json').read_text('utf-8'))
    KF,K=read('kalam.csv');VF,V=read('videos.csv');PF,P=read('programmes.csv');AF=['added','youtube','title_on_youtube','channel','goes_to','kalam','still_blank']
    try:L=read('added-automatically.csv')[1]
    except FileNotFoundError:L=[]
    have={v['youtube']:v for v in V+P};A=aliases(K,V);ids={k['id'] for k in K};new=0;bad=[]
    for c in S.get('youtube_feeds',[]):
        try:E=list(entries(get('https://www.youtube.com/feeds/videos.xml?playlist_id=UULF'+c['id'][2:])))
        except Exception as x:bad.append(c['channel']);print('could not read',c['channel'],x);continue
        for e in E[::-1]:
            if e['id'] in have:
                if e['views']:have[e['id']]['views']=e['views']
                continue
            if e['date']<S['new_videos_from'] or not e['id']:continue
            if re.search(r'\b(son of|s ?/ ?o)\b',e['title'],re.I) and c['goes_to']=='kalam':print('left out, another reciter:',e['title']);continue
            blank=[];to=''
            if c['goes_to']=='vlogs':
                d=datetime.date.fromisoformat(e['date']);t=re.sub(r'\s*\|\|\s*vlog \d+.*$','',e['title'],flags=re.I);t=re.sub('[\U0001F000-\U0001FAFF\u2600-\u27bf\ufe0f\u200d]','',t).strip(' |') or e['title']
                r=dict({f:'' for f in PF},youtube=e['id'],type='Vlog',title=t,date=f'{d.day} {d:%B %Y}',channel=c['channel'],views=e['views'],about_days_old='0',title_on_youtube=e['title']);r['uploaded']=e['date']
                P.insert(next((i for i,p in enumerate(P) if p['type']=='Vlog'),len(P)),r);blank=['questions']
            else:
                to,name,group=sort(e['title'],A);to=to or ''
                if name:
                    to=b=re.sub('[^a-z0-9]+','-',name.lower()).strip('-')[:70] or e['id'].lower();n=2
                    while to in ids:to=f'{b}-{n}';n+=1
                    cat,lang,poet,zikr=said(e['title'],e['desc']);ids.add(to)
                    k=dict({f:'' for f in KF},id=to,title_roman=name,category=cat,language=lang,poet=poet,zikr=zikr);K.append(k);[A.setdefault(q,set()).add(to) for q in keys(name)]
                    blank=[f for f in('title_urdu','category','language','poet') if not k[f]]
                r=dict({f:'' for f in VF},youtube=e['id'],kalam=to,channel=c['channel'],recording='Studio',views=e['views'],uploaded=e['date'],title_on_youtube=e['title'],status='ok');V.append(r)
            have[e['id']]=r;new+=1;L.append(dict(added=today,youtube=e['id'],title_on_youtube=e['title'],channel=c['channel'],goes_to='Vlogs' if c['goes_to']=='vlogs' else 'New kalam' if to and blank else 'One more version' if to else 'Collections',kalam=to,still_blank=' '.join(blank)));print('added',e['id'],e['title'],'->',L[-1]['goes_to'],to)
    if 'uploaded' not in PF:PF=PF+['uploaded']
    for p in P:p.setdefault('uploaded','')
    write('kalam.csv',KF,K);write('videos.csv',VF,V);write('programmes.csv',PF,P)
    if L:write('added-automatically.csv',AF,L)
    (D/'last-check.txt').write_text(f'{today}: {new} new'+(', could not read: '+', '.join(bad) if bad else '')+'\n','utf-8');print(new,'new');return new
if __name__=='__main__':main()
