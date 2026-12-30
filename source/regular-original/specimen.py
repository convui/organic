from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
R=Path(__file__).resolve().parents[1]; F=R/'fonts'/'ConvuiOrganic-Regular.ttf'
W,H=1800,1500
im=Image.new('RGB',(W,H),'#f8f5f0'); d=ImageDraw.Draw(im)
ink='#210d2c'; muted='#665b68'; violet='#7339ca'; orange='#ff711a'; line='#cbbfc9'
def font(size): return ImageFont.truetype(str(F),size)
def txt(x,y,s,size,color=ink,features=None,maxw=None):
    f=font(size)
    if maxw:
        while d.textlength(s,font=f,features=features)>maxw: size-=1;f=font(size)
    d.text((x,y),s,font=f,fill=color,anchor='lt',features=features)
def label(x,y,s):
    txt(x,y,s.upper(),24,muted)
def rule(y): d.line((70,y,1730,y),fill=line,width=2)
# Header with typeset logo and title.
d.rectangle((0,0,1800,346),fill=ink)
txt(72,52,'convui',155,'#fffaf5',['dlig'])
# Wordmark rendered from discretionary ligatures; no added symbol.
txt(77,238,'ORGANIC / REGULAR',28,'#e5d7ed')
d.line((735,48,735,294),fill='#80678b',width=2)
txt(785,52,'Fluidez que',103,'#fffaf5',maxw=925)
txt(785,158,'conecta.',103,'#fffaf5',maxw=925)
txt(789,280,'TYPE SPECIMEN  /  0.1.0',26,'#fa9a56')
# Main repertoire.
label(72,380,'01 / Alfabeto')
txt(69,422,'ABCDEFGHIJKLM',82,maxw=815)
txt(920,422,'NOPQRSTUVWXYZ',82,maxw=808)
txt(69,521,'abcdefghijklm',82,maxw=815)
txt(920,521,'nopqrstuvwxyz',82,maxw=808)
rule(628)
label(72,654,'02 / Português e diacríticos')
txt(69,699,'Á À Â Ã Ä É Ê Í Ó Ô Õ Ú Ü Ç',65,maxw=1655)
txt(69,782,'á à â ã ä é ê í ó ô õ ú ü ç',65,maxw=1655)
rule(875)
label(72,900,'03 / Numerais e símbolos')
txt(69,944,'0123456789',81,features=['tnum'],maxw=705)
txt(820,946,'! ? @ # % & * ( ) { } [ ]',62,maxw=905)
txt(820,1020,'+ − × ÷ = →',54,maxw=905) if False else txt(820,1020,'+ − × ÷ = / < > € R$',54,maxw=905)
rule(1101)
label(72,1126,'04 / Ligaturas OpenType')
txt(70,1170,'co  cv  nv  ui  fi  fl  ft  st  ct  tt',75,features=['dlig'],maxw=1660)
# Bottom use text, real font both sizes.
d.rectangle((0,1292,W,H),fill='#eadff3')
txt(72,1321,'A comunicação ganha forma.',67,ink,maxw=1650)
txt(74,1412,'Informação, interação e evolução.  •  373 glifos / 351 caracteres Unicode',31,ink,maxw=1650)
im.save(R/'proof'/'ConvuiOrganic-Specimen.png',optimize=True)
# Complete second proof with all encoded glyphs from font.
from fontTools.ttLib import TTFont
cmap=TTFont(F).getBestCmap(); chars=[cp for cp in sorted(cmap) if chr(cp).isprintable()]
cols=16; cellw=104; cellh=110; rows=(len(chars)+cols-1)//cols
im=Image.new('RGB',(cols*cellw+80,rows*cellh+160),'#f8f5f0'); d=ImageDraw.Draw(im)
txt(40,30,'Convui Organic / Mapa de caracteres',46)
for i,cp in enumerate(chars):
    x=40+i%cols*cellw; y=120+i//cols*cellh
    d.rectangle((x,y,x+cellw,y+cellh),outline='#d9cfd9')
    f=font(52); d.text((x+cellw/2,y+42),chr(cp),font=f,fill=ink,anchor='mm')
    d.text((x+cellw/2,y+88),f'{cp:04X}',font=font(17),fill=muted,anchor='mm')
im.save(R/'proof'/'ConvuiOrganic-GlyphMap.png',optimize=True)
