"""Rebuild original design into UFO, OpenType CFF, TrueType and WOFF2."""
import sys, os, subprocess, tempfile, unicodedata as ud, re, json
from pathlib import Path
from xml.etree import ElementTree as ET
from types import SimpleNamespace
from fontTools import agl
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.svgLib.path import parse_path
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ufoLib import UFOWriter
from fontTools.ttLib import TTFont
from design import D

ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'source'; OUT=ROOT/'fonts'; OUT.mkdir(exist_ok=True)
NS='http://www.w3.org/2000/svg'
def draw_svg():
    svg=ET.Element('svg',xmlns=NS,width='1200',height='1200',viewBox='0 0 1200 1200')
    source_dir=SRC/'centerlines'; source_dir.mkdir(exist_ok=True)
    for i,(ch,strokes) in enumerate(D.items()):
        group=ET.SubElement(svg,'g',id=f'g{i:03d}')
        individual=ET.Element('svg',xmlns=NS,width='1200',height='1200',viewBox='-150 -200 1400 1400')
        for path,weight in strokes:
            attrs={'d':path,'fill':'none','stroke':'#170c20','stroke-width':str(weight),'stroke-linecap':'round','stroke-linejoin':'round'}
            ET.SubElement(group,'path',attrs); ET.SubElement(individual,'path',attrs)
        ET.ElementTree(individual).write(source_dir/(f'g{i:03d}.svg'),encoding='utf-8')
    (source_dir/'index.json').write_text(json.dumps({f'g{i:03d}':ch for i,ch in enumerate(D)},ensure_ascii=False,indent=2))
    return svg
def outlines():
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/'in.svg'; o=Path(t)/'out.svg'
        ET.ElementTree(draw_svg()).write(p,encoding='utf-8')
        actions=[]
        for i in range(len(D)):
            actions += [f'select-by-id:g{i:03d}','selection-ungroup','object-stroke-to-path','path-union','select-clear']
        actions += [f'export-filename:{o}','export-do']
        subprocess.run(['inkscape',str(p),'--actions='+';'.join(actions)],check=True,stdout=subprocess.DEVNULL)
        root=ET.parse(o).getroot()
        paths=root.findall(f'{{{NS}}}path')
        if len(paths)!=len(D): raise ValueError(f'Expected {len(D)} outline paths, got {len(paths)}')
        result={}
        for ch,el in zip(D,paths):
            if el.get('transform'): raise ValueError('Unexpected transform')
            r=RecordingPen(); parse_path(el.attrib['d'],TransformPen(r,(1,0,0,-1,0,800)))
            result[ch]=r
        return result
def bbox(r):
    p=BoundsPen(None); r.replay(p); return p.bounds
def transformed(r,sx=1,sy=1,dx=0,dy=0):
    p=RecordingPen(); r.replay(TransformPen(p,(sx,0,0,sy,dx,dy))); return p
def combine(*rs):
    p=RecordingPen()
    for r in rs:r.replay(p)
    return p
def name(c):
    return agl.UV2AGL.get(ord(c),f'uni{ord(c):04X}')
raw=outlines()
glyphs={}; metrics={}; cmap={}; compositions=[]
def install(n,r,advance=None):
    glyphs[n]=r
    b=bbox(r)
    metrics[n]=(round(advance if advance is not None else b[2]+56),round(b[0] if b else 0))
def normalized(r,left,right):
    b=bbox(r); p=transformed(r,dx=left-b[0]); return p,round(b[2]-b[0]+left+right)
for c,r in raw.items():
    if c.startswith('mark_') or c=='dotlessj': continue
    n=name(c) if len(c)==1 else (c if c=='.notdef' else 'lig.'+c)
    left=right=57
    if c in 'AVWX YT' or c in ['v','w','x','y']: left=right=38
    if c in '.:,;!?\'"`°·•…': left=right=45
    if c in 'ilI':left=right=64
    if c in 'fjrt':left=right=48
    if c in '()[]{}': left=right=44
    p,w=normalized(r,left,right); install(n,p,w)
    if len(c)==1: cmap[ord(c)]=n
for c,w in [(' ',290),('\u00a0',290),('\u2009',150),('\u202f',150),('\u2002',500),('\u2003',1000),('\u200b',0),('\u00ad',0)]:
    n=name(c); install(n,RecordingPen(),w); cmap[ord(c)]=n
# Unencoded dotless j for accented forms.
# j is a two-stroke drawing; the first stroke alone can be reconstructed
# by the separately drawn dotless j in the source.
if 'dotlessj' in raw:
    p,w=normalized(raw['dotlessj'],48,57)
    install('j.dotless',p,w)
# Combining marks (drawn as zero-width marks with negative x coordinates).
mark_map={0x301:'acute',0x300:'grave',0x302:'circ',0x30c:'caron',0x303:'tilde',0x304:'macron',0x306:'breve',0x307:'dot',0x308:'dia',0x30a:'ring',0x30b:'doubleacute',0x327:'cedilla',0x328:'ogonek'}
for cp,m in mark_map.items():
    r=raw['mark_'+m]; b=bbox(r)
    p=transformed(r,dx=-b[2]-35,dy=(-180 if m not in ['cedilla','ogonek'] else -800))
    n=name(chr(cp)); install(n,p,0); cmap[cp]=n
# Accents are aligned optically to the body, not the total advance.
for cp in range(0x00c0,0x0180):
    c=chr(cp)
    if cp in cmap: continue
    decomp=ud.normalize('NFD',c)
    if len(decomp)!=2 or ord(decomp[0]) not in cmap or ord(decomp[1]) not in mark_map: continue
    base,mark=decomp; m=mark_map[ord(mark)]
    bn=cmap[ord(base)]
    drawbase=cmap[ord('ı')] if base=='i' and m not in ('cedilla','ogonek') else bn
    if base=='j' and m not in ('cedilla','ogonek'): drawbase='j.dotless'
    r=glyphs[drawbase]; b=bbox(r); accent=raw['mark_'+m]; a=bbox(accent)
    mid=(b[0]+b[2])/2
    if c=='ģ':
        accent=raw['mark_acute']; a=bbox(accent)
        ay=b[3]+53-a[1]
    elif m in ('cedilla','ogonek'):
        if m=='ogonek': mid=b[2]-55
        ay=b[1]+18-a[3]
    else: 
        ay=b[3]+53-a[1]
        if base in 'iI': mid=(b[0]+b[2])/2
    ar=transformed(accent,dx=mid-(a[0]+a[2])/2,dy=ay)
    n=name(c); install(n,combine(r,ar),metrics[bn][0]); cmap[cp]=n
    compositions.append((bn,cmap[ord(mark)],n))
# Ordinals, superscripts, fractions and common symbols.
def derivative(c,src,scale,top):
    r=glyphs[cmap[ord(src)]]; b=bbox(r)
    p=transformed(r,scale,scale,dy=top-b[3]*scale)
    p,w=normalized(p,37,37); n=name(c); install(n,p,w); cmap[ord(c)]=n
for c,s in [('ª','a'),('º','o'),('¹','1'),('²','2'),('³','3')]: derivative(c,s,.58,700)
for frac,num,den in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
    r1=glyphs[cmap[ord(num)]]; r2=glyphs[cmap[ord(den)]]; slash=glyphs[cmap[ord('/')]]
    a=transformed(r1,.5,.5,dy=355); b=transformed(slash,.75,.9,dx=180,dy=34); c=transformed(r2,.5,.5,dx=475,dy=0)
    r,w=normalized(combine(a,b,c),35,35); n=name(frac); install(n,r,w); cmap[ord(frac)]=n
# Tabular figures (not default): center all original figures in common advance.
tabw=max(metrics[cmap[ord(c)]][0] for c in '0123456789')
for c in '0123456789':
    n=cmap[ord(c)]; w=metrics[n][0]; install(n+'.tnum',transformed(glyphs[n],dx=(tabw-w)/2),tabw)
# OpenType features.
fea=['languagesystem DFLT dflt;','languagesystem latn dflt;','feature ccmp {']
for b,m,n in compositions: fea.append(f' sub {b} {m} by {n};')
fea+=['} ccmp;','feature liga {',' sub f i by lig.fi;',' sub f l by lig.fl;','} liga;','feature dlig {']
for c in ['ft','co','cv','nv','ui','st','ct','tt']: fea.append(f' sub {c[0]} {c[1]} by lig.{c};')
fea+=['} dlig;','feature tnum {']
for c in '0123456789':
    n=cmap[ord(c)]; fea.append(f' sub {n} by {n}.tnum;')
fea+=['} tnum;','feature kern {']
# Explicit pairs, inherited by accented family members. Values in design units.
pairs={}
def kern(l,r,v):
    for a in l:
        for b in r:pairs[a,b]=v
kern('A','VWY',-53);kern('A','T',-65);kern('A','C GOQ',-20)
kern('VWY','A',-58);kern('VWY','aoeucg',-43);kern('VWY','.,',-72);kern('T','aoeucg',-73);kern('T','rnmiy',-44);kern('T','A',-68);kern('T','.,',-65)
kern('F','Aaoe',-37);kern('F','.,',-65);kern('P','Aao',-29);kern('P','.,',-82);kern('L','T VWY',-58);kern('L','OQ',-20);kern('R','TVWY',-19)
kern('r','.,',-57);kern('r','aoe',-18);kern('vwy','.,',-49);kern('vwy','aoe',-14);kern('f','.,',-20);kern('f','’”',20);kern('‘“','A',-28);kern('A','’”',-35);kern('o','vwy',-12);kern('c','o',-9);kern('n','v',-11)
variants={}
for cp,n in cmap.items():
    c=chr(cp); base=ud.normalize('NFD',c)[0]; variants.setdefault(base,[]).append(n)
count=0
for (l,r),v in pairs.items():
    if ' ' in (l,r): continue
    a=variants.get(l,[]); b=variants.get(r,[])
    if a and b:
        aa=a[0] if len(a)==1 else '['+' '.join(a)+']'
        bb=b[0] if len(b)==1 else '['+' '.join(b)+']'
        fea.append(f' pos {aa} {bb} {v};'); count+=len(a)*len(b)
fea+=['} kern;']; features='\n'.join(fea)+'\n'; (SRC/'features.fea').write_text(features)
order=['.notdef']+[n for n in glyphs if n!='.notdef']
names={'familyName':'Convui Organic','styleName':'Regular','uniqueFontIdentifier':'Convui Organic Regular 0.100; Convui','fullName':'Convui Organic Regular','psName':'ConvuiOrganic-Regular','version':'Version 0.100','manufacturer':'Convui','designer':'Convui','description':'Original organic geometric sans, initial development build.','typographicFamily':'Convui Organic','typographicSubfamily':'Regular'}
def common(fb):
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1050,descent=-300,lineGap=0)
    fb.setupNameTable(names)
    fb.setupOS2(version=4,sTypoAscender=1050,sTypoDescender=-300,sTypoLineGap=0,usWinAscent=1050,usWinDescent=300,sxHeight=540,sCapHeight=700,usWeightClass=400,fsSelection=0xC0)
    fb.setupPost(); fb.setupMaxp()
fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(order); tt={}
for n in order:
    p=TTGlyphPen(None); glyphs[n].replay(Cu2QuPen(p,0.8,reverse_direction=True)); tt[n]=p.glyph()
fb.setupGlyf(tt); common(fb); addOpenTypeFeaturesFromString(fb.font,features); fb.save(OUT/'ConvuiOrganic-Regular.ttf')
fb=FontBuilder(1000,isTTF=False); fb.setupGlyphOrder(order); cs={}
for n in order:
    p=T2CharStringPen(metrics[n][0],None); glyphs[n].replay(p); cs[n]=p.getCharString(private=None,globalSubrs=None)
fb.setupCFF('ConvuiOrganic-Regular',{'FullName':'Convui Organic Regular','FamilyName':'Convui Organic','Weight':'Regular','version':'0.100'},cs,{})
common(fb); addOpenTypeFeaturesFromString(fb.font,features); fb.save(OUT/'ConvuiOrganic-Regular.otf')
try:
    f=TTFont(OUT/'ConvuiOrganic-Regular.ttf'); f.flavor='woff2'; f.save(OUT/'ConvuiOrganic-Regular.woff2')
except ImportError:
    subprocess.run(['/usr/bin/python3','-c','from fontTools.ttLib import TTFont; import sys; f=TTFont(sys.argv[1]); f.flavor="woff2"; f.save(sys.argv[2])',str(OUT/'ConvuiOrganic-Regular.ttf'),str(OUT/'ConvuiOrganic-Regular.woff2')],check=True)
# Editable cubic source in UFO v3.
ufo=SRC/'ConvuiOrganic-Regular.ufo'
with UFOWriter(ufo,formatVersion=3) as wr:
    info=SimpleNamespace(familyName='Convui Organic',styleName='Regular',unitsPerEm=1000,ascender=1050,descender=-300,xHeight=540,capHeight=700,versionMajor=0,versionMinor=100,openTypeOS2WeightClass=400)
    wr.writeInfo(info); wr.writeFeatures(features); wr.writeLib({'public.glyphOrder':order})
    gs=wr.getGlyphSet()
    for n in order:
        obj=SimpleNamespace(width=metrics[n][0],unicodes=[cp for cp,gn in cmap.items() if gn==n])
        def points(p,n=n): glyphs[n].replay(SegmentToPointPen(p))
        gs.writeGlyph(n,obj,points)
    gs.writeContents(); wr.writeLayerContents()
stats={'glyphs':len(order),'encoded_codepoints':len(cmap),'kerning_pairs_expanded':count,'ligatures':10,'compositions':len(compositions),'coverage':[f'U+{cp:04X}' for cp in sorted(cmap)]}
(ROOT/'proof'/'coverage.json').write_text(json.dumps(stats,indent=2))
print(stats | {'coverage':'omitted'})
