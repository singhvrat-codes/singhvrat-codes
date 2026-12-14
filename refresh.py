"""Run from the repository root. Without GH_TOKEN, render the offline starter."""
import io, json, os, random, re, urllib.request
from pathlib import Path
from html import escape
from PIL import Image, ImageOps

user = 'singhvrat-codes'
token = os.getenv('GH_TOKEN')
data = None
if token:
    query = """{user(login:"singhvrat-codes"){
      followers{totalCount}
      repositories(privacy:PUBLIC,ownerAffiliations:[OWNER],first:40,orderBy:{field:PUSHED_AT,direction:DESC}){
        totalCount nodes{name url isFork isArchived stargazerCount primaryLanguage{name}}}
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount}}}}
    }}"""
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps(dict(query=query)).encode(),
        {'Authorization':'Bearer '+token,'Content-Type':'application/json'})
    data = json.load(urllib.request.urlopen(req,timeout=25))['data']['user']
    if not data:
        raise RuntimeError('No GitHub data')

mint, purple, white, gray = '#63f6d0','#bd9aff','#f4f5ff','#aab3d0'
def label(x,y,s,size=18,c=white,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" {extra}>{escape(str(s))}</text>'
def box(x,y,w,h,c,r=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
def panel(name,h,body):
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" font-family="Consolas,monospace">
    <defs><linearGradient id="a"><stop stop-color="{mint}"/><stop offset=".52" stop-color="#89caff"/><stop offset="1" stop-color="{purple}"/></linearGradient>
    <radialGradient id="b" cx=".83" cy=".32" r=".8"><stop stop-color="#292455"/><stop offset="1" stop-color="#090e20"/></radialGradient></defs>
    <style>@media(prefers-reduced-motion:no-preference){{.pulse{{animation:glow 3s ease-in-out infinite alternate}}@keyframes glow{{from{{opacity:.4}}to{{opacity:1}}}}}}</style>
    {box(0,0,1000,h,'url(#b)',19)}{body}</svg>"""
    Path('assets/'+name+'.svg').write_text(svg,encoding='utf8')

rng=random.Random(23)
s=''.join(box(rng.randrange(20,980),rng.randrange(15,305),2,2,'#454675') for _ in range(125))
s+=label(44,55,'●   @singhvrat-codes',18,mint,'class="pulse"')
for i in range(9,-1,-1):
    s+=label(38+i,171+i,'SINGHVRAT',102,'url(#a)' if not i else '#413577' if i>5 else '#34548a',
             'font-family="Arial,sans-serif" font-weight="900" textLength="602" lengthAdjust="spacingAndGlyphs"')
s+=label(45,232,'COMPUTER SCIENCE   /   FULL-STACK DEVELOPMENT',19,white)
s+=box(45,266,590,2,'url(#a)')
s+=box(702,29,262,262,'#0b1025',30)
if data:
    raw=urllib.request.urlopen('https://github.com/'+user+'.png?size=200',timeout=20).read()
    im=ImageOps.autocontrast(Image.open(io.BytesIO(raw)).convert('L').resize((36,22)))
    rows=[''.join(' .:+*#%@'[im.getpixel((x,y))//32] for x in range(36)) for y in range(22)]
else:
    rows=[''.join(('@#%+'[(x+y)%4] if int('0111110 1100001 1100000 0111110 0000011 1000011 0111110'.split()[y//3][x//4]) else ' ') for x in range(28)) for y in range(21)]
for i,row in enumerate(rows):
    s+=label(833,53+i*10,row.replace(' ',chr(160)),11 if data else 14,[mint,'#94dbff',purple][i//8],'text-anchor="middle"')
s+=box(719,158,228,2,'url(#a)') .replace('/>',' class="pulse"/>')
panel('identity',320,s)

stack=[('Languages','Python   Java'),('Frontend','React   Next.js   HTML   CSS   Tailwind   Bootstrap'),('Backend','Node.js   Express'),('Data','MySQL   PostgreSQL   MongoDB   Redis   SQLite'),('Infrastructure','Docker   Kubernetes   AWS   Google Cloud   Azure   Jenkins'),('Tools','Git   VS Code')]
s=''
for i,(title,items) in enumerate(stack):
    y=41+48*i
    s+=box(29,y-15,5,18,[mint,purple][i%2])+label(51,y,title,18,gray)+label(235,y,items.replace(' ',chr(160)),19)
    if i<5:s+=box(29,y+16,936,1,'#303455')
panel('stack',304,s)
if data:
    repos=data['repositories']
    cal=data['contributionsCollection']['contributionCalendar']
    weeks=cal['weeks']
    active=sum(d['contributionCount']>0 for w in weeks for d in w['contributionDays'])
    metrics=[('PUBLIC REPOS',repos['totalCount']),('FOLLOWERS',data['followers']['totalCount']),('CONTRIBUTIONS',cal['totalContributions']),('ACTIVE DAYS',active)]
    s=''.join(label(35+i*245,42,k,16,gray)+label(35+i*245,90,f'{v:,}',38,mint if i%2==0 else purple) for i,(k,v) in enumerate(metrics))
    for i,w in enumerate(weeks):
        for d in w['contributionDays']:
            n=d['contributionCount']
            s+=box(35+17*i,124+17*d['weekday'],14,14,['#242c48','#414983','#7662cf','#9e94ff',mint][min(4,n.bit_length())],3)
    s+=label(35,276,'LAST 12 MONTHS',15,gray)
    projects=[p for p in repos['nodes'] if not p['isFork'] and not p['isArchived'] and p['name'].lower()!=user][:4]
    if projects:
        lines=['| Recently updated | Language | Stars |','|:---|:---|---:|']
        for p in projects:
            lang=(p['primaryLanguage'] or {}).get('name','—')
            lines.append(f"| [{p['name']}]({p['url']}) | {lang} | {p['stargazerCount']} |")
        path=Path('README.md')
        a,b=path.read_text(encoding='utf8').split('<!-- projects:start -->')
        path.write_text(a+'<!-- projects:start -->\n'+'\n'.join(lines)+'\n<!-- projects:end -->'+b.split('<!-- projects:end -->')[1],encoding='utf8')
    panel('activity',302,s)
else:
    panel('activity',100,label(35,58,'GitHub activity will appear after the first workflow run.',21,mint))
