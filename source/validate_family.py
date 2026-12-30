from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ufoLib import UFOReader
from PIL import ImageFont,features
import unicodedata as ud, json, subprocess, sys, importlib.util
R=Path(__file__).resolve().parents[1]; F=R/'fonts'; S=R/'source'
styles=['Thin','ExtraLight','Light','Regular','Medium','SemiBold','Bold','ExtraBold']
required=set(range(32,127))|set(range(160,256))|set(range(256,384))
words=['ação','órgão','Ímã','bênção','Açaí','João','Às','informação','linguística','português','maçã']
assert features.check('raqm')
base=TTFont(S/'ConvuiOrganic-Regular.ttf'); cmap=base.getBestCmap()
v=TTFont(F/'ConvuiOrganic-Variable.ttf')
assert [(a.axisTag,a.minValue,a.defaultValue,a.maxValue) for a in v['fvar'].axes]==[('wght',100,400,800)]
assert len(v['fvar'].instances)==8
assert v.getBestCmap()==cmap
report={'axis':{'tag':'wght','min':100,'default':400,'max':800},'glyphs':len(v.getGlyphOrder()),'characters':len(cmap),'styles':{},'sizes_px':[12,14,16,24,48,96]}
def font(path,size):return ImageFont.truetype(str(path),size)
def mask(a,word):
 m=a.getmask(word);return m.size,bytes(m)
woffs=[]
for i,style in enumerate(styles,1):
 w=100*i; stem=F/f'ConvuiOrganic-{style}'
 ttf=TTFont(str(stem)+'.ttf');otf=TTFont(str(stem)+'.otf')
 assert ttf.getBestCmap()==otf.getBestCmap()==cmap
 for font_obj in (ttf,otf):
  assert 'SIL Open Font License' in font_obj['name'].getDebugName(13)
  assert 'Reserved Font Name' in font_obj['name'].getDebugName(0)
  assert font_obj['name'].getDebugName(14)=='https://openfontlicense.org'
 assert required<=set(cmap)
 assert ttf['OS/2'].usWeightClass==otf['OS/2'].usWeightClass==w
 assert ttf['head'].yMin>=-330 and ttf['head'].yMax<=1100
 for ext in ['ttf','otf']:
  f=font(str(stem)+'.'+ext,72)
  for word in words:
   assert mask(f,word)==mask(f,ud.normalize('NFD',word)),(style,ext,word)
  assert f.getlength('AV',features=['kern'])<f.getlength('AV',features=['-kern'])
  assert f.getlength('co',features=['dlig'])!=f.getlength('co',features=['-dlig'])
  assert f.getlength('nv',features=['dlig'])!=f.getlength('nv',features=['-dlig'])
  assert len(set(f.getlength(c,features=['tnum']) for c in '0123456789'))==1
  for size in report['sizes_px']:
   f=font(str(stem)+'.'+ext,size)
   assert f.getbbox('Ação e informação 012345') is not None
 for size in report['sizes_px']:
  vf=font(F/'ConvuiOrganic-Variable.ttf',size);vf.set_variation_by_axes([w]);sf=font(str(stem)+'.ttf',size)
  assert abs(vf.getlength('Convui – Áção 0123')-sf.getlength('Convui – Áção 0123'))<1
  # FreeType applies variable rounding differently; widths match within 1 px.
 assert len(UFOReader(S/'masters'/f'ConvuiOrganic-{style}.ufo').getGlyphSet())==len(base.getGlyphOrder())
 woffs.append([str(stem)+'.ttf',str(stem)+'.woff2'])
 report['styles'][style]={'weight':w,'ttf_otf_cmap_identical':True,'portuguese_NFC_NFD':True,'kern_dlig_tnum':True,'six_sizes_rendered':True,'variable_advance_match':True,'editable_ufo_readable':True}
# Approved Regular outline coordinates, advances and rendering remain intact.
r=TTFont(F/'ConvuiOrganic-Regular.ttf')
assert all(list(base['glyf'][n].coordinates)==list(r['glyf'][n].coordinates) for n in base.getGlyphOrder() if base['glyf'][n].numberOfContours)
assert base['hmtx'].metrics==r['hmtx'].metrics
for size in report['sizes_px']:
 a=font(S/'ConvuiOrganic-Regular.ttf',size);b=font(F/'ConvuiOrganic-Regular.ttf',size)
 assert mask(a,'Fluidez que conecta. Informação, interação, evolução.')==mask(b,'Fluidez que conecta. Informação, interação, evolução.')
report['source_regular_preserved']=True
# Intermediate weights are truly interpolated, including glyph ink area.
areas=[]
for w in range(100,801,25):
 f=font(F/'ConvuiOrganic-Variable.ttf',100);f.set_variation_by_axes([w])
 areas.append(sum(bytes(f.getmask('HOnu'))))
assert all(a<b for a,b in zip(areas,areas[1:])),areas
report['variable_29_positions_monotonic_ink']=True
woffs.append([str(F/'ConvuiOrganic-Variable.ttf'),str(F/'ConvuiOrganic-Variable.woff2')])
code="""from fontTools.ttLib import TTFont
import json,sys
for a,b in json.loads(sys.argv[1]):
 x,y=TTFont(a),TTFont(b)
 assert x.getBestCmap()==y.getBestCmap()
 assert x.getGlyphOrder()==y.getGlyphOrder()
 assert x['hmtx'].metrics==y['hmtx'].metrics
 assert all(x.getTableData(t)==y.getTableData(t) for t in ['GSUB','GPOS'] if t in x)
 if 'fvar' in x:
  assert 'gvar' in y and 'fvar' in y
print('9 WOFF2 decoded and verified')
"""
python_woff=sys.executable if any(importlib.util.find_spec(n) for n in ('brotli','brotlicffi')) else '/usr/bin/python3'
res=subprocess.run([python_woff,'-c',code,json.dumps(woffs)],capture_output=True,text=True,check=True)
report['woff2']=res.stdout.strip()
(R/'proof'/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
