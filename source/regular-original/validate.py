from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from PIL import ImageFont
from pathlib import Path
import unicodedata as ud, json, subprocess
R=Path(__file__).resolve().parents[1]; p=R/'fonts'/'ConvuiOrganic-Regular'
pt='ÁÀÂÃÄÉÊÍÓÔÕÚÜÇáàâãäéêíóôõúüç'
expected=set(range(32,127))|set(range(160,256))|set(map(ord,pt))
tests={}; maps=[]
for ext in ['ttf','otf']:
 f=TTFont(str(p)+'.'+ext); m=f.getBestCmap();maps.append(m)
 assert expected<=set(m), sorted(expected-set(m))
 gs=f.getGlyphSet(); bounds=[]
 for n in f.getGlyphOrder():
  pen=BoundsPen(gs); gs[n].draw(pen)
  if pen.bounds: bounds.append(pen.bounds)
 assert min(b[1] for b in bounds)>=-300
 assert max(b[3] for b in bounds)<=1050
 font=ImageFont.truetype(str(p)+'.'+ext,72)
 words=['ação','órgão','Ímã','bênção','Açaí','João','Às','informação','linguística','português','maçã']
 for word in words:
  a=font.getmask(word); b=font.getmask(ud.normalize('NFD',word))
  assert a.size==b.size and bytes(a)==bytes(b),word
 assert font.getlength('AV',features=['kern'])<font.getlength('AV',features=['-kern'])
 assert font.getlength('co',features=['dlig'])!=font.getlength('co',features=['-dlig'])
 assert len(set(font.getlength(c,features=['tnum']) for c in '0123456789'))==1
 assert font.getlength('fi',features=['liga'])!=font.getlength('fi',features=['-liga'])
 tests[ext]={'glyphs':len(f.getGlyphOrder()),'encoded':len(m),'ascii_printable':True,'latin1_printable':True,'portuguese_NFC_NFD_pixel_match':words,'kern_AV':True,'liga_fi':True,'dlig_co':True,'tnum':True,'y_min':round(min(b[1] for b in bounds),2),'y_max':round(max(b[3] for b in bounds),2)}
assert maps[0]==maps[1]
# Decode actual WOFF2 and compare cmap, glyph inventory, advance and layout tables.
code="""from fontTools.ttLib import TTFont
import sys
a,b=TTFont(sys.argv[1]),TTFont(sys.argv[2])
assert a.getBestCmap()==b.getBestCmap()
assert a.getGlyphOrder()==b.getGlyphOrder()
assert a['hmtx'].metrics==b['hmtx'].metrics
assert all(a.getTableData(t)==b.getTableData(t) for t in ['GSUB','GPOS'])
print('WOFF2 decoded: cmap, inventory, hmtx, GSUB and GPOS identical')
"""
# Select a Python with the Brotli extension available.
res=subprocess.run(['/usr/bin/python3','-c',code,str(p)+'.ttf',str(p)+'.woff2'],check=True,capture_output=True,text=True)
tests['woff2']=res.stdout.strip(); (R/'proof'/'validation.json').write_text(json.dumps(tests,ensure_ascii=False,indent=2)); print(json.dumps(tests,ensure_ascii=False,indent=2))
