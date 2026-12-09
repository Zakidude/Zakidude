"""Code-native ASCII Tide artwork: linked SVG cards, real activity ribbon, GIF."""
import json, math, random, sys
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'
BG='#0d1117'
def txt(x,y,s,size=14,color='#a8b3c2',extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'
def mono(x,y,s,size=12,color='#b1c9db'):
    return f'<text x="{x}" y="{y}" xml:space="preserve" font-family="monospace" font-size="{size}" fill="{color}">{escape(s)}</text>'
def save(name,w,h,body):
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>',encoding='utf-8')
def build(data):
    projects=[
        ('EcoSphere','EcoSphere','Java ecosystem simulator','Java',['     .:;:.','   .:;*;*;:.','  .;*;*;*;*.','     |||',' ____|||____']),
        ('DhikrFlow','DhikrFlow','A modern Tasbeeh platform','JavaScript',['    o o o','  o       o',' o         o','  o       o','    o o o','      |']),
        ('prayer-tracker-app','Prayer Tracker','An experiment in daily practice','TypeScript',['      *','     /\\','    /  \\','   |    |','  _|____|_']),
        ('chatbot','Chatbot','Exploring conversation through code','Python',['   .------.','   | o  o |','   |  __  |','   \'------\'','      /_'])]
    for name,title,desc,lang,art in projects:
        body='<rect x="1" y="1" width="498" height="132" rx="12" fill="#10161e" stroke="#303b47"/>'
        for i,line in enumerate(art):body+=mono(20,31+i*15,line,13)
        body+='<path d="M145 22v90" stroke="#34414e"/>'
        body+=txt(166,43,title,22,'#e7edf3')+txt(166,70,desc,13)+txt(166,102,lang,12,'#8da8bd')
        save(name+'-tide.svg',500,134,body)
    body=txt(20,28,'TOOLS IN PRACTICE',11,'#8b9bad','letter-spacing="1.6"')
    x=20
    for lang in data['languages']:
        w=max(76,len(lang)*9+26)
        body+=f'<rect x="{x}" y="44" width="{w}" height="29" rx="14" fill="#151e28" stroke="#303d4a"/>'+txt(x+13,63,lang,13,'#c4d2df')
        x+=w+12
    save('toolkit-tide.svg',1000,90,body)
    days=data['contributions']['days'];year=data['contributions']['year']
    import datetime
    offset=(datetime.date(year,1,1).weekday()+1)%7
    colors=['#17232b','#294b51','#3c716e','#66a18a','#a4d3b0']
    body=txt(20,32,'THE TRACE SO FAR',12,'#d3dfe9','letter-spacing="1.8"')
    body+=txt(980,32,f"{data['contributions']['total']} contributions / {year}",14,'#9cabb9','text-anchor="end"')
    seen=set()
    for i,d in enumerate(days):
        n=i+offset;col=n//7;row=n%7
        x=20+col*18.2;baseline=112+17*math.sin(col*.19)+8*math.sin(col*.41)
        y=baseline+row*11
        if d['date'][5:7] not in seen:
            seen.add(d['date'][5:7]);month=datetime.date.fromisoformat(d['date']).strftime('%b')
            body+=txt(x,72,month,10,'#728595')
        body+=f'<rect x="{x:.1f}" y="{y:.1f}" width="13" height="8" rx="2" fill="{colors[d["level"]]}"><title>{d["date"]}: {d["count"]} contributions</title></rect>'
    body+=txt(20,225,f"{data['public_repos']} public repositories     /     {len(data['languages'])} repository languages     /     on GitHub since 2022",13,'#9baab9')
    body+=txt(20,253,'One tile per day. Columns follow calendar weeks; the tide is decorative.',11,'#728595')
    body+=txt(980,253,'Updated '+data['updated'],11,'#728595','text-anchor="end"')
    save('progress-tide.svg',1000,275,body)

def banner():
    from PIL import Image,ImageDraw,ImageFont
    def font(name,size):return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',size)
    title=font('segoeuib',38);body=font('segoeui',18);tiny=font('consola',9);catfont=font('consola',13)
    rng=random.Random(17);stars=[(rng.randrange(330,980),rng.randrange(20,147),rng.choice(['.','·','+'])) for _ in range(36)]
    frames=[]
    for frame in range(192):
        phase=frame/192*math.tau
        im=Image.new('RGB',(1000,290),BG);d=ImageDraw.Draw(im)
        d.text((34,28),'Zaki.',font=title,fill='#edf2f7')
        d.text((35,84),'Building. Learning. Leaving traces.',font=body,fill='#c5d1dc')
        for x,y,ch in stars:d.text((x,y),ch,font=tiny,fill='#4d6376')
        for layer in range(13):
            for col in range(125):
                x=col*8
                y=155+layer*8+math.sin(x*.012+phase+layer*.17)*(10+layer*.6)+math.sin(x*.022-phase+layer*.2)*6
                shade=75+int(60*(.5+.5*math.sin(x*.01+layer*.7-phase)))
                color=(max(0,shade-35),shade,min(220,shade+35))
                glyph='.:;+=*'[int((.5+.5*math.sin(x*.014+layer))*5)]
                d.text((x,y),glyph,font=tiny,fill=color)
        bob=int(3*math.sin(phase))
        blink=frame in range(70,76)
        cat=[' /\\_/\\', '( -.- )' if blink else '( ^.^ )',' /|   |\\','(_|___|_)']
        for row,line in enumerate(cat):d.text((794,98+bob+row*13),line,font=catfont,fill='#dce9f1')
        tail=['  ~)','  ~\\','   )'][int((.5+.5*math.sin(phase))*2)]
        d.text((852,128+bob),tail,font=catfont,fill='#dce9f1')
        frames.append(im)
    # A fixed palette prevents shimmer between frames.
    pal=frames[0].quantize(colors=96)
    frames=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
    frames[0].save(OUT/'ascii-tide.gif',save_all=True,append_images=frames[1:],duration=40,loop=0,optimize=False,disposal=1)
    frames[0].convert('RGB').save(ROOT.parent/'ascii-tide-preview.png')
    print('Rendered ASCII Tide:',(OUT/'ascii-tide.gif').stat().st_size,'bytes, 192 frames at 25 fps')
if __name__=='__main__':
    build(json.loads((OUT/'data.json').read_text()))
    if '--banner' in sys.argv:banner()
