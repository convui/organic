from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R=Path(__file__).resolve().parents[1];F=R/'fonts'
styles=['Thin','ExtraLight','Light','Regular','Medium','SemiBold','Bold','ExtraBold']
ink='#210d2c';paper='#f8f5f0';muted='#665b68';accent='#ec7026';line='#d8cdd8'
def f(style,size):return ImageFont.truetype(str(F/f'ConvuiOrganic-{style}.ttf'),size)
im=Image.new('RGB',(1800,1550),paper);d=ImageDraw.Draw(im)
def text(x,y,s,style,size,color=ink,maxw=None,features=None):
 font=f(style,size)
 if maxw:
  while d.textlength(s,font=font,features=features)>maxw:size-=1;font=f(style,size)
 d.text((x,y),s,font=font,fill=color,anchor='lt',features=features)
d.rectangle((0,0,1800,285),fill=ink)
text(65,40,'convui','Bold',160,'#fffaf5',features=['dlig'])
d.line((790,42,790,245),fill='#8c7296',width=2)
text(845,42,'Organic','Light',126,'#fffaf5')
text(849,189,'TYPE FAMILY / 100–800','Regular',29,'#ffa66f')
for i,s in enumerate(styles):
 y=285+i*137
 d.line((65,y,1735,y),fill=line,width=2)
 text(67,y+28,str((i+1)*100),'Regular',24,muted)
 text(67,y+66,s,'Regular',23,muted)
 text(290,y+32,'Fluidez que conecta.','%s'%s,83,maxw=1040)
 text(1385,y+36,'Áãç 012','%s'%s,63,maxw=347)
d.rectangle((0,1382,1800,1550),fill='#e9dcf2')
text(70,1412,'Uma linguagem que ganha forma.','Medium',57,maxw=1660)
text(72,1485,'373 glifos  •  351 caracteres Unicode  •  oito pesos  •  eixo variável wght','Regular',28,maxw=1660)
im.save(R/'proof'/'ConvuiOrganic-Family-Specimen.png',optimize=True)
# UI reading specimen actual pixels in size choices; dark and light.
im=Image.new('RGB',(1700,1050),paper);d=ImageDraw.Draw(im)
text(70,48,'Convui Organic / teste de leitura','SemiBold',55)
text(70,122,'Tamanhos de referência da interface — renderização real','Regular',28,muted)
sizes=[12,14,16,24,48,96]; ys=[208,278,350,440,565,755]
for i,(z,y) in enumerate(zip(sizes,ys)):
 d.line((70,y-16,1630,y-16),fill=line,width=2)
 text(70,y,f'{z} px','Regular',24,muted)
 d.rectangle((225,y-4,917,y+max(36,z+15)),fill='#fff')
 d.rectangle((932,y-4,1630,y+max(36,z+15)),fill=ink)
 line1='Informação. Ação e evolução.' if z<48 else 'A criação'
 text(245,y+8,line1,'Regular',z,ink,maxw=650)
 text(952,y+8,line1,'Medium',z,'#fffaf5',maxw=650)
text(70,995,'Regular 400 (claro) / Medium 500 (escuro)','Regular',25,muted)
im.save(R/'proof'/'ConvuiOrganic-Reading-Specimen.png',optimize=True)
