"""Build profile graphics from public GitHub data; no third-party stats service."""
import json, re, os, math, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'; OUT.mkdir(exist_ok=True)
def get(url, api=True):
    headers={'User-Agent':'Zakidude-Profile'}
    if api and os.environ.get('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    with urlopen(Request(url,headers=headers),timeout=25) as r: result=r.read().decode()
    return json.loads(result) if api else result
profile=get('https://api.github.com/users/Zakidude')
repos=get('https://api.github.com/users/Zakidude/repos?per_page=100&sort=updated')
today=datetime.now(timezone.utc).date().isoformat(); year=int(today[:4])
html=get(f'https://github.com/users/Zakidude/contributions?from={year}-01-01&to={today}',False)
tips=dict(re.findall(r'<tool-tip\b[^>]*for="([^"]+)"[^>]*>([\s\S]*?)</tool-tip>',html))
days=[]
for cell in re.findall(r'<td\b[^>]*data-date="[^"]+"[^>]*>',html):
    attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',cell)); date=attrs['data-date']
    if date>today: continue
    count=re.search(r'([\d,]+) contributions?',tips.get(attrs.get('id'),' '))
    days.append(dict(date=date,count=int(count[1].replace(',','')) if count else 0,level=int(attrs.get('data-level',0))))
days.sort(key=lambda d:d['date'])
assert len(days)>100 and tips, 'Contribution markup changed; retaining previous assets.'
total=sum(d['count'] for d in days)
languages=sorted({r['language'] for r in repos if not r['fork'] and r['language']})
def base(w,h):return f'<rect width="{w}" height="{h}" rx="18" fill="#1c1c1c"/>'
def text(x,y,s,size=14,color='#aaa79e',extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'
def save(name,w,h,body):
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">{base(w,h)}{body}</svg>',encoding='utf-8')
projects=[('EcoSphere','EcoSphere','A living ecosystem in Java.','Java / libGDX'),('DhikrFlow','DhikrFlow','A modern Tasbeeh platform.','JavaScript'),('prayer-tracker-app','Prayer Tracker','An experiment in daily practice.','TypeScript'),('chatbot','Chatbot','Exploring conversation through code.','Python')]
arts=[
 '<circle cx="416" cy="90" r="52" fill="#282c27"/><path d="M416 135V65m0 35-27-23m27 36 29-28" stroke="#a9b09a" stroke-width="2" fill="none"/><circle cx="394" cy="70" r="16" fill="#58634d"/><circle cx="427" cy="59" r="20" fill="#77836b"/><circle cx="445" cy="83" r="14" fill="#4e5c43"/>',
 '<ellipse cx="420" cy="94" rx="44" ry="31" fill="none" stroke="#9d9f94" stroke-width="15" transform="rotate(-28 420 94)"/><ellipse cx="420" cy="94" rx="45" ry="32" fill="none" stroke="#44483e" stroke-width="5" stroke-dasharray="2 10" transform="rotate(-28 420 94)"/>',
 '<path d="M386 139V83a35 35 0 0 1 70 0v56Z" fill="#69675e"/><path d="M397 139V85a24 24 0 0 1 48 0v54" fill="none" stroke="#a4a094"/>',
 '<rect x="373" y="55" width="93" height="69" rx="29" fill="#777f85"/><path d="m379 106-5 28 28-13" fill="#777f85"/><g fill="#34383b"><circle cx="398" cy="90" r="4"/><circle cx="420" cy="90" r="4"/><circle cx="442" cy="90" r="4"/></g>']
for (name,title,desc,tag),art in zip(projects,arts):
    assert any(r['name']==name for r in repos)
    body=art+text(28,36,tag.upper(),11,'#95938d','letter-spacing="1.5"')+text(27,93,title,29,'#edebe5')+text(28,122,desc)+text(28,163,'Explore repository',12,'#d2cdbf')
    save(name+'.svg',500,190,body)
skills=text(28,35,'TOOLS IN PRACTICE',11,'#8e8b82','letter-spacing="2"')
for i,l in enumerate(languages):
    x=28+i*150;skills+=f'<rect x="{x}" y="49" width="133" height="29" rx="7" fill="#292927"/>'+text(x+14,69,l,14,'#d4d0c4')
save('toolkit.svg',1000,96,skills)
graph=text(28,37,'A LITTLE PROGRESS, EVERY DAY',11,'#929087','letter-spacing="2"')+text(28,77,f'{total} contributions in {year}',27,'#e4e1d9')+text(972,36,today,11,'#8d8a80','text-anchor="end"')
offset=(datetime(year,1,1).weekday()+1)%7; colors=['#292927','#4d5048','#79816c','#a7ae95','#ddd9c4']
for i,d in enumerate(days):
    n=i+offset; x=28+(n//7)*17.5;y=105+(n%7)*17
    graph+=f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{colors[d["level"]]}"><title>{d["count"]} contributions on {d["date"]}</title></rect>'
graph+='<path d="M28 243h944" stroke="#373630"/>'
for x,value,label in [(28,len(repos),'public repositories'),(330,len(languages),'repo languages'),(690,profile['created_at'][:4],'on GitHub since')]:
    graph+=text(x,275,value,22,'#e4e1d9')+text(x+(65 if x==690 else 40),274,label,12,'#939087')
save('progress.svg',1000,310,graph)
(OUT/'data.json').write_text(json.dumps(dict(updated=today,public_repos=len(repos),languages=languages,contributions=dict(year=year,total=total,days=days)),indent=2),encoding='utf-8')
print(f'Updated 4 project cards, {len(languages)} languages, {total} contributions.')
from render_tide import build
build(json.loads((OUT/'data.json').read_text()))
if '--banner' in sys.argv:
    from PIL import Image,ImageDraw,ImageFont
    source=Image.open(OUT/'hero-source.webp').convert('RGB')
    font=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n+'.ttf',s)
    title=font('segoeuil',55);label=font('segoeui',14);small=font('segoeui',18);frames=[]
    for i in range(64):
        phase=i/64*math.tau;shift=7*math.sin(phase)
        view=source.crop((0,220+shift,1536,880+shift)).resize((1000,430),Image.Resampling.LANCZOS)
        layer=Image.new('RGBA',(1000,430));draw=ImageDraw.Draw(layer)
        for x in range(650):draw.line((x,0,x,430),fill=(20,20,20,int(150*max(0,1-x/650))))
        draw.text((46,37),'ZAKI / CODE & CURIOSITY',font=label,fill='#aeada8')
        draw.text((43,106),'Thoughtful code.',font=title,fill='#f0efeb')
        draw.text((43,171),'Playful curiosity.',font=title,fill='#d1d0cb')
        draw.text((46,263),'Small ideas. Working projects. Always learning.',font=small,fill='#adaca6')
        draw.text((46,372),'A quiet space for things I build.',font=label,fill='#91908a')
        draw.line((46,351,360,351),fill='#51504b');x=46+314*(.5-.5*math.cos(phase));draw.ellipse((x-2,349,x+2,353),fill='#dedacd')
        frames.append(Image.alpha_composite(view.convert('RGBA'),layer).convert('RGB'))
    palette=frames[0].quantize(colors=112);frames=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    frames[0].save(OUT/'hello.gif',save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=False,disposal=1)
    print('Rendered 64-frame animated header:',(OUT/'hello.gif').stat().st_size,'bytes')
