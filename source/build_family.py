"""Compatible outlines/weight interpolation from the approved Convui Organic Regular.
No external font is used. All weights retain the Regular's original point topology.
"""
from pathlib import Path
import math, copy, unicodedata, json, sys, subprocess
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.fontBuilder import FontBuilder
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools.varLib import build
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ufoLib import UFOWriter
from fontTools.pens.pointPen import SegmentToPointPen
from types import SimpleNamespace
R=Path(__file__).resolve().parents[1]; S=R/'source'; F=R/'fonts'; M=S/'masters'; M.mkdir(exist_ok=True); F.mkdir(exist_ok=True)
STYLES=[(100,'Thin',-29),(200,'ExtraLight',-21),(300,'Light',-13),(400,'Regular',0),(500,'Medium',11),(600,'SemiBold',22),(700,'Bold',32),(800,'ExtraBold',41)]
BASE=TTFont(S/'ConvuiOrganic-Regular.ttf')
ORDER=BASE.getGlyphOrder(); cmap=BASE.getBestCmap(); inverse={n:chr(cp) for cp,n in cmap.items()}
def norm(x,y):
    l=math.hypot(x,y)
    return (x/l,y/l) if l>1e-7 else (0,0)
def offset_contour(coords,d):
    # Left side of clockwise outer contours is outward; counter contours
    # have opposite winding and their white area shrinks automatically.
    N=len(coords); q=[]
    if not N:return q
    for i,(x,y) in enumerate(coords):
        j=(i-1)%N;k=(i+1)%N
        for _ in range(N-1):
            if math.hypot(x-coords[j][0],y-coords[j][1])>.5:break
            j=(j-1)%N
        for _ in range(N-1):
            if math.hypot(coords[k][0]-x,coords[k][1]-y)>.5:break
            k=(k+1)%N
        v1=norm(x-coords[j][0],y-coords[j][1]); v2=norm(coords[k][0]-x,coords[k][1]-y)
        n1=(-v1[1],v1[0]); n2=(-v2[1],v2[0])
        long_corner=min(math.hypot(x-coords[j][0],y-coords[j][1]),math.hypot(coords[k][0]-x,coords[k][1]-y))>20
        cap=3.7 if long_corner else 1.55
        denom=max(.12 if long_corner else .62,1+n1[0]*n2[0]+n1[1]*n2[1])
        nx=(n1[0]+n2[0])/denom; ny=(n1[1]+n2[1])/denom
        ml=math.hypot(nx,ny)
        if ml>cap:nx*=cap/ml;ny*=cap/ml
        q.append((x+d*nx,y+d*ny))
    return q
def area(p):
    return sum(x*y2-x2*y for (x,y),(x2,y2) in zip(p,p[1:]+p[:1]))/2
def metadata(f,w,style):
    nm=f['name']; family='Convui Organic'; ps='ConvuiOrganic-'+style
    legFamily=family if style in ['Regular','Bold'] else family+' '+style
    legStyle=style if style in ['Regular','Bold'] else 'Regular'
    vals={0:'Copyright (c) 2026 The Convui Project Authors (https://github.com/convui/organic), with Reserved Font Name "Convui Organic".',13:'Licensed under the SIL Open Font License, Version 1.1.',14:'https://openfontlicense.org',1:legFamily,2:legStyle,3:f'Convui Organic {style} 0.201; Convui',4:f'{family} {style}',5:'Version 0.201',6:ps,16:family,17:style}
    for idx,value in vals.items():
        for p,e,l in [(3,1,0x409),(1,0,0)]:nm.setName(value,idx,p,e,l)
    os2=f['OS/2'];os2.usWeightClass=w
    os2.fsSelection=(1<<7)|((1<<5) if style=='Bold' else ((1<<6) if legStyle=='Regular' else 0))
    f['head'].macStyle=1 if style=='Bold' else 0
    f['head'].fontRevision=.201
    os2.usWinAscent=1100; os2.usWinDescent=330
    os2.sTypoAscender=1050;os2.sTypoDescender=-300
    f['hhea'].ascent=1050;f['hhea'].descent=-300
def create_master(weight,style,delta):
    f=TTFont(S/'ConvuiOrganic-Regular.ttf'); glyf=f['glyf'];hmtx=f['hmtx']
    if delta==0:
        metadata(f,weight,style); return f
    # Base metrics for accents, and tabular figures share a common advance.
    shifted={}
    for n in ORDER:
        g=glyf[n]
        if not g.numberOfContours:continue
        old=list(g.coordinates); endpoints=list(g.endPtsOfContours); allcoords=[]; start=0
        c=inverse.get(n,'')
        derivative=c in 'ªº¹²³¼½¾' if c else False
        local_delta=delta*(.60 if derivative else 1.0)
        if c and (unicodedata.category(c).startswith(('P','S')) or unicodedata.combining(c)):
            local_delta*=.72
        dec=unicodedata.normalize('NFD',c)
        mark_type=ord(dec[1]) if len(dec)==2 and unicodedata.combining(dec[1]) else 0
        base_contours=None
        if mark_type and ord(dec[0]) in cmap:
            bn=cmap[ord(dec[0])]
            if dec[0]=='i' and mark_type not in (0x327,0x328):bn=cmap[ord('ı')]
            if dec[0]=='j' and mark_type not in (0x327,0x328):bn='j.dotless'
            base_contours=BASE['glyf'][bn].numberOfContours
        contour_index=0
        for end in endpoints:
            contour=old[start:end+1]; start=end+1
            a=area(contour); xs=[p[0] for p in contour];ys=[p[1] for p in contour]
            d=local_delta
            is_mark=base_contours is not None and contour_index>=base_contours
            contour_index+=1
            if is_mark:d*=.63
            size=min(max(xs)-min(xs),max(ys)-min(ys))
            # Protect tight counters and delicate, compact marks at extremes.
            if a>0 and d>0:d=min(d,size*.32)
            if a<0 and d<0:d=max(d,-size*.33)
            q=offset_contour(contour,d)
            # Regular's boolean outlines include a few microscopic union
            # remnants. Collapse those in non-default masters to prevent
            # them becoming visible when offsetting.
            if abs(a)<15 and len(contour)>1:
                cx=sum(x for x,y in contour)/len(contour);cy=sum(y for x,y in contour)/len(contour)
                q=[(cx,cy)]*len(contour)
            # A's top-left has a tiny backtracking segment from the initial
            # stroke union. Align the redundant points with their neighbor.
            if (c=='A' or (dec and dec[0]=='A')) and contour_index==1 and len(q)==34:
                q[25]=q[26]=q[27]
            # Retain visual separation as letter and diacritic gain weight.
            if delta>0 and n in ('i','j','lig.fi','lig.ui') and min(ys)>545:
                q=[(x,y+delta*1.9) for x,y in q]
            if delta>0 and n=='lig.ui' and min(xs)>565:
                q=[(x+delta*1.9,y) for x,y in q]
            if is_mark and delta>0 and mark_type not in (0x327,0x328):
                q=[(x,y+delta*1.2) for x,y in q]
            # The Latvian g with cedilla uses an upper mark.
            elif is_mark and delta>0 and c=='ģ':
                q=[(x,y+delta*1.2) for x,y in q]
            allcoords.extend(q)
        if delta:
            yscale=700/(700+2*delta)
            # Preserve primary baseline while keeping overshoots and cap-height stable.
            allcoords=[(x,(y+delta)*yscale) for x,y in allcoords]
        oldxmin=min(x for x,y in old); newxmin=min(x for x,y in allcoords); oldxmax=max(x for x,y in old); newxmax=max(x for x,y in allcoords)
        # Stabilize original side bearings as weight changes; slightly relax Thin.
        space_adj=round(max(0,-delta)*.10)
        dx=oldxmin-newxmin+(space_adj if hmtx[n][0] else 0)
        coords=[(round(x+dx),round(y)) for x,y in allcoords]
        g.coordinates=GlyphCoordinates(coords);g.recalcBounds(glyf)
        w,lsb=hmtx[n]
        nw=0 if w==0 else round(w+newxmax-newxmin-(oldxmax-oldxmin)+2*space_adj)
        hmtx[n]=(max(0,nw),g.xMin)
        shifted[n]=(oldxmin,oldxmax,nw)
    # Accented forms keep the advance of their base. Compensate any x bearing
    # variation when the mark itself is wider than the letter.
    for cp,n in cmap.items():
        c=chr(cp);dec=unicodedata.normalize('NFD',c)
        if len(dec)==2 and ord(dec[0]) in cmap:
            bn=cmap[ord(dec[0])]; g=glyf[n]
            if g.numberOfContours:hmtx[n]=(hmtx[bn][0],g.xMin)
    tn=[cmap[ord(c)]+'.tnum' for c in '0123456789']; target=max(hmtx[n][0] for n in tn)
    for n in tn:
        g=glyf[n];w,lsb=hmtx[n];dx=round((target-w)/2)
        if dx:g.coordinates=GlyphCoordinates([(x+dx,y) for x,y in g.coordinates]);g.recalcBounds(glyf)
        hmtx[n]=(target,g.xMin)
    metadata(f,weight,style)
    return f
def woff(font,path):
    try:
        t=TTFont(font);t.flavor='woff2';t.save(path)
    except ImportError:
        subprocess.run(['/usr/bin/python3','-c','from fontTools.ttLib import TTFont; import sys; f=TTFont(sys.argv[1]); f.flavor="woff2"; f.save(sys.argv[2])',str(font),str(path)],check=True)
def cff_from_ttf(ttf,path,weight,style):
    # Convert quadratic source to cubic using BasePen's exact segment conversion.
    fb=FontBuilder(1000,isTTF=False);fb.setupGlyphOrder(ORDER);fb.setupCharacterMap(cmap)
    gs=ttf.getGlyphSet(); chars={}
    for n in ORDER:
        p=T2CharStringPen(ttf['hmtx'][n][0],None);gs[n].draw(p);chars[n]=p.getCharString(private=None,globalSubrs=None)
    fb.setupCFF('ConvuiOrganic-'+style,{'FullName':'Convui Organic '+style,'FamilyName':'Convui Organic','Weight':style,'version':'0.201'},chars,{})
    fb.setupHorizontalMetrics(ttf['hmtx'].metrics);fb.setupHorizontalHeader(ascent=1050,descent=-300)
    fb.setupNameTable({'familyName':'Convui Organic','styleName':style,'psName':'ConvuiOrganic-'+style})
    fb.setupOS2(version=4,sTypoAscender=1050,sTypoDescender=-300,usWinAscent=1100,usWinDescent=330,sxHeight=540,sCapHeight=700,usWeightClass=weight,fsSelection=0x80)
    fb.setupPost();fb.setupMaxp()
    for tag in ['GSUB','GPOS','GDEF','STAT']:
        if tag in ttf:fb.font[tag]=copy.deepcopy(ttf[tag])
    metadata(fb.font,weight,style);fb.save(path)
def ufo(ttf,path,weight,style):
    with UFOWriter(path,formatVersion=3) as wr:
        wr.writeInfo(SimpleNamespace(familyName='Convui Organic',styleName=style,unitsPerEm=1000,ascender=1050,descender=-300,xHeight=540,capHeight=700,versionMajor=0,versionMinor=201,openTypeOS2WeightClass=weight,copyright='Copyright (c) 2026 The Convui Project Authors (https://github.com/convui/organic), with Reserved Font Name "Convui Organic".',openTypeNameLicense='Licensed under the SIL Open Font License, Version 1.1.',openTypeNameLicenseURL='https://openfontlicense.org'))
        wr.writeFeatures((S/'regular-original'/'features.fea').read_text())
        wr.writeLib({'public.glyphOrder':ORDER}); gs=wr.getGlyphSet(); gset=ttf.getGlyphSet()
        for n in ORDER:
            obj=SimpleNamespace(width=ttf['hmtx'][n][0],unicodes=[cp for cp,gn in cmap.items() if n==gn])
            def points(p,n=n):gset[n].drawPoints(p)
            gs.writeGlyph(n,obj,points)
        gs.writeContents();wr.writeLayerContents()
def main():
    ds=DesignSpaceDocument(); axis=AxisDescriptor();axis.name='Weight';axis.tag='wght';axis.minimum=100;axis.default=400;axis.maximum=800;ds.addAxis(axis)
    for w,style,delta in STYLES:
        print('master',w,style,flush=True);f=create_master(w,style,delta)
        path=M/f'ConvuiOrganic-{style}.ttf'; f.save(path)
        sd=SourceDescriptor();sd.path=str(path);sd.name=style;sd.familyName='Convui Organic';sd.styleName=style;sd.location={'Weight':w};sd.copyInfo=(w==400);sd.copyFeatures=(w==400);ds.addSource(sd)
        ins=InstanceDescriptor();ins.name=style;ins.familyName='Convui Organic';ins.styleName=style;ins.location={'Weight':w};ds.addInstance(ins)
    ds.write(S/'ConvuiOrganic.designspace')
    ufo_ds=copy.deepcopy(ds)
    for sd in ufo_ds.sources:sd.path=str(Path(sd.path).with_suffix('.ufo'))
    ufo_ds.write(S/'ConvuiOrganic-UFO.designspace')
    var,_,_=build(ds)
    metadata(var,400,'Regular')
    for p,e,l in [(3,1,0x409),(1,0,0)]:var['name'].setName('ConvuiOrganicVariable',25,p,e,l)
    buildStatTable(var,[dict(tag='wght',name='Weight',values=[dict(value=w,name=s,flags=2 if w==400 else 0) for w,s,_ in STYLES])])
    vp=F/'ConvuiOrganic-Variable.ttf';var.save(vp);woff(vp,F/'ConvuiOrganic-Variable.woff2')
    for w,style,d in STYLES:
        print('static',w,style,flush=True)
        f=TTFont(S/'ConvuiOrganic-Regular.ttf') if w==400 else instantiateVariableFont(TTFont(vp),{'wght':w},inplace=False);metadata(f,w,style)
        stem=F/f'ConvuiOrganic-{style}';f.save(str(stem)+'.ttf');woff(str(stem)+'.ttf',str(stem)+'.woff2')
        if w==400:
            # Preserve original approved cubic outlines exactly.
            otf=TTFont(S/'ConvuiOrganic-Regular.otf');metadata(otf,w,style);otf.save(str(stem)+'.otf')
        else:cff_from_ttf(f,str(stem)+'.otf',w,style)
    # Editable compatible source masters, matching font variation point topology.
    for w,style,d in STYLES:
        f=TTFont(M/f'ConvuiOrganic-{style}.ttf')
        ufo(f,M/f'ConvuiOrganic-{style}.ufo',w,style)
    print('DONE',flush=True)
if __name__=='__main__':main()
