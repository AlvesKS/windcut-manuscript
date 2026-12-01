"""Render the windcut workflow as editable SVG, vector PDF and 600-dpi PNG.
Dependencies: pip install pillow reportlab pypdfium2. Run from any directory.
The content is maintained in figure_1.json; geometry and typography live here.
"""
from pathlib import Path
import json, os, xml.etree.ElementTree as ET
from PIL import ImageFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'figure_1.json').read_text(encoding='utf-8'))
W,H=1440,1881
MM=185
Y_SCALE=H/1354
NS='http://www.w3.org/2000/svg'
ET.register_namespace('',NS)
S=ET.Element('{'+NS+'}svg',{'width':f'{MM}mm','height':f'{MM*H/W:.4f}mm','viewBox':f'0 0 {W} {H}','role':'img'})
C={'ink':'#27323A','muted':'#58646B','line':'#718089','gray':'#F5F6F6','blue':'#245E82','bluefill':'#EDF4F8','orange':'#A75824','orangefill':'#FCF1E8','white':'#FFFFFF'}
if os.name == 'nt':
    font_dir=Path(os.environ['WINDIR'])/'Fonts'
    FONT='Arial, Liberation Sans, sans-serif'; MONO='Courier New, Liberation Mono, monospace'
    font_names=('arial.ttf','arialbd.ttf','cour.ttf','courbd.ttf')
else:
    font_dir=Path('/usr/share/fonts/truetype/liberation2')
    FONT='Liberation Sans, Arial, sans-serif'; MONO='Liberation Mono, monospace'
    font_names=('LiberationSans-Regular.ttf','LiberationSans-Bold.ttf',
                'LiberationMono-Regular.ttf','LiberationMono-Bold.ttf')
FONT_FILES=dict(zip(('regular','bold','mono','mono-bold'),(str(font_dir/f) for f in font_names)))
# Font measurement is only for wrapping; SVG text remains editable.
def el(tag,**a):
    for key in ('y','cy','height'):
        if key in a:
            a[key] *= Y_SCALE
    if 'points' in a:
        a['points']=' '.join(f'{x},{float(y)*Y_SCALE}' for x,y in
                             (point.split(',') for point in a['points'].split()))
    return ET.SubElement(S,'{'+NS+'}'+tag,{k.replace('_','-'):str(v) for k,v in a.items() if v is not None})
def txt(x,y,s,size=19,weight='normal',color=None,mono=False,anchor='start'):
    e=el('text',x=x,y=y,font_family=MONO if mono else FONT,font_size=size,font_weight=weight,fill=color or C['ink'],text_anchor=anchor)
    e.text=s
    return e

def wrap(s,width,size=19,kind='regular'):
    f=ImageFont.truetype(FONT_FILES[kind],size*4)
    lines=[]; line=''
    for word in s.split():
        trial=(line+' '+word).strip()
        if line and f.getlength(trial)/4>width:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    return lines

def paragraph(x,y,s,width,size=19,leading=23,weight='normal',color=None):
    for line in wrap(s,width,size,'bold' if weight=='bold' else 'regular'):
        txt(x,y,line,size,weight,color); y+=leading
    return y

def rect(x,y,w,h,fill,stroke=None,optional=False,r=5,sw=1.5):
    return el('rect',x=x,y=y,width=w,height=h,rx=r,fill=fill,stroke=stroke or 'none',stroke_width=sw,stroke_dasharray='8 5' if optional else None)

def path(points,color=None,arrow=True,dashed=False,width=1.8):
    # Arrowheads are explicit geometry for reliable SVG/PDF portability.
    color=color or C['line']
    el('polyline',points=' '.join(f'{x},{y}' for x,y in points),fill='none',stroke=color,stroke_width=width,stroke_linejoin='round',stroke_linecap='round',stroke_dasharray='6 5' if dashed else None)
    if arrow:
        import math
        x,y=points[-1]; px,py=points[-2]; l=math.hypot(x-px,y-py); ux,uy=(x-px)/l,(y-py)/l
        a=(x-9*ux+4.5*uy,y-9*uy-4.5*ux); b=(x-9*ux-4.5*uy,y-9*uy+4.5*ux)
        el('polygon',points=f'{x},{y} {a[0]},{a[1]} {b[0]},{b[1]}',fill=color)

def dot(x,y):el('circle',cx=x,cy=y,r=3,fill=C['line'])

def node(key,x,y,w,h,theme='gray',optional=False,title_size=27):
    body_size=title_size-6
    d=D[key]; edge=C['line'] if theme=='gray' else C[theme]; fill=C['gray'] if theme=='gray' else C[theme+'fill']
    rect(x,y,w,h,fill,edge,optional)
    left=x+15; inner=w-30
    yy=paragraph(left,y+30,d['title'],inner,title_size,title_size+1,'bold',C['ink'] if theme=='gray' else edge)
    yy=paragraph(left,yy,d['body'],inner,body_size,body_size+2)
    last=yy-body_size-2
    if d.get('rule'):
        yy=paragraph(left,yy,d['rule'],inner,body_size,body_size+2,'bold')
        last=yy-body_size-2
    if d.get('functions'):
        for i,f in enumerate(d['functions']):
            txt(left,yy,('e.g., ' if d.get('examples') and i==0 else '')+f,23,
                color=C['muted'] if theme=='gray' else edge,mono=True)
            last=yy
            yy+=24
    if d.get('arguments'):
        txt(left,yy,d['arguments'],21,color=C['muted'],mono=True)
        last=yy
    assert last+10<=y+h, (key,last,y+h)

rect(0,0,W,1354,C['white'],r=0)
# Shared preparation and both analytical routes sit inside the package boundary.
rect(24,144,1392,1046,'none','#B0B9BE',r=8,sw=1.5)
rect(42,132,117,25,C['white'],r=0)
txt(51,151,'windcut',23,'bold',C['muted'],mono=True)

# Both inputs reach the routing bus; only the series pass through the transforms.
path([(366,134),(366,150),(262,150),(262,174)])
path([(1054,134),(1054,139),(1405,139),(1405,358),(720,358)],arrow=False)
# Optional preparation can be bypassed with either or both transforms omitted.
path([(476,240),(506,240)])
path([(934,240),(964,240)])
path([(491,240),(491,332),(949,332),(949,240)],arrow=False)
path([(949,332),(949,345),(1320,345),(1320,358)],arrow=False)
path([(1178,321),(1178,345)],arrow=False)
for p in [(491,240),(949,240),(949,332),(1178,345),(720,358)]:dot(*p)
path([(720,358),(373,358),(373,374)],C['blue'])
path([(720,358),(1067,358),(1067,374)],C['orange'])

# Route A has two alternative definitions; both lead to the same extraction.
path([(373,414),(373,426),(201,426),(201,438)],C['blue'])
path([(373,426),(545,426),(545,438)],C['blue'])
path([(1067,414),(1067,438)],C['orange'])
path([(201,612),(201,625),(373,625),(373,638)],C['blue'])
path([(545,612),(545,625),(373,625)],C['blue'],arrow=False)
path([(1067,612),(1067,638)],C['orange'])
path([(110,810),(110,937)],C['blue'])
path([(1330,810),(1330,937)],C['orange'])

# Screening is optional and parallel, with a direct route to external modelling.
path([(373,1028),(373,1048)],dashed=True)
path([(1067,1028),(1067,1048)],dashed=True)
path([(720,1028),(720,1207)])
path([(373,1163),(373,1184),(490,1184),(490,1207)],dashed=True)
path([(1067,1163),(1067,1184),(950,1184),(950,1207)],dashed=True)

node('environment',42,12,648,122)
node('assessment',720,12,678,122)
txt(507,168,'Shared preparation',30,'bold')
node('check',42,174,434,147)
node('derive',506,174,428,147,optional=True)
node('aggregate',964,174,434,147,optional=True)
for x,key,theme in [(42,'a','blue'),(736,'b','orange')]:
    rect(x,374,662,40,C[theme],r=4)
    txt(x+14,404,D[key],31,'bold',C['white'])
node('define',42,438,310,174,'blue',title_size=26)
node('grid',394,438,310,174,'blue',title_size=26)
txt(373,522,'OR',22,'bold',C['blue'],anchor='middle')
node('fda',736,438,662,174,'orange')
node('window',42,638,662,172,'blue')
node('extract',736,638,662,172,'orange')
# Put the common summary guidance side by side, between the outer exit arrows.
rect(135,819,1170,112,C['white'],'#B9C2C7',r=4,sw=1.2)
for key,x,w,arg_x in [('statistics',150,680,479),('conditions',851,439,1047)]:
    rule=D[key]
    txt(x,846,rule['title'],25,'bold')
    txt(arg_x,846,rule['argument'],22,color=C['muted'],mono=True)
    assert paragraph(x,872,rule['body'],w,19,24)-14<=931, key
rect(80,937,1280,91,C['gray'],C['ink'],r=5,sw=1.7)
txt(99,965,D['output']['title'],28,'bold')
for y,key in [(991,'features'),(1015,'coverage')]:
    txt(99,y,key+':',23,'bold',mono=True)
    txt(240,y,D['output'][key],22)
node('redundancy',42,1048,662,115,optional=True)
node('associations',736,1048,662,115,optional=True)
rect(347,1207,746,75,C['gray'],C['line'],r=5)
txt(720,1239,D['modelling']['title'],28,'bold',anchor='middle')
txt(720,1266,D['modelling']['body'],22,color=C['muted'],anchor='middle')
rect(42,1308,40,20,C['white'],C['line'],r=2)
txt(93,1326,'Core workflow',23)
rect(284,1308,40,20,C['white'],C['line'],optional=True,r=2)
txt(335,1326,'Optional step',23)
# Add accessibility title/description without rasterising text.
e=el('title');e.text='windcut workflow for constructing environmental predictors'
e=el('desc');e.text='Shared input preparation, two alternative analytical routes, common predictors and coverage diagnostics, optional screening, and downstream modelling outside windcut.'
svg=ROOT/'figure_1.svg'; ET.ElementTree(S).write(svg,encoding='utf-8',xml_declaration=True)
# Export the same SVG primitives to PDF with embedded, selectable text.
scale=MM*72/25.4/W
pdf=ROOT/'figure_1.pdf'
canvas=Canvas(str(pdf),pagesize=(W*scale,H*scale),invariant=True)
canvas.setTitle('windcut workflow for constructing environmental predictors')
canvas.translate(0,H*scale)
canvas.scale(scale,-scale)
for kind,file in FONT_FILES.items():
    pdfmetrics.registerFont(TTFont(kind,file))
for item in S:
    tag=item.tag.rsplit('}',1)[-1]
    a=item.attrib
    number=lambda key: float(a[key])
    if tag not in ('rect','circle','polygon','polyline','text'):
        continue
    canvas.saveState()
    fill=a.get('fill','none')
    stroke=a.get('stroke','none')
    if fill!='none': canvas.setFillColor(HexColor(fill))
    if stroke!='none': canvas.setStrokeColor(HexColor(stroke))
    canvas.setLineWidth(float(a.get('stroke-width',1)))
    canvas.setDash([float(x) for x in a.get('stroke-dasharray','').split()])
    canvas.setLineJoin(1)
    canvas.setLineCap(1)
    if tag=='rect':
        canvas.roundRect(number('x'),number('y'),number('width'),number('height'),
                         number('rx'),stroke!='none',fill!='none')
    elif tag=='circle':
        canvas.circle(number('cx'),number('cy'),number('r'),0,1)
    elif tag in ('polygon','polyline'):
        points=[tuple(map(float,p.split(','))) for p in a['points'].split()]
        shape=canvas.beginPath()
        shape.moveTo(*points[0])
        for p in points[1:]: shape.lineTo(*p)
        if tag=='polygon': shape.close()
        canvas.drawPath(shape,stroke!='none',fill!='none')
    elif tag=='text':
        mono=a['font-family']==MONO
        bold=a['font-weight']=='bold'
        kind=('mono-bold' if bold else 'mono') if mono else ('bold' if bold else 'regular')
        canvas.translate(number('x'),number('y'))
        canvas.scale(1,-1)
        canvas.setFont(kind,number('font-size'))
        draw=canvas.drawCentredString if a['text-anchor']=='middle' else canvas.drawString
        draw(0,0,item.text)
    canvas.restoreState()
canvas.save()
with pdfium.PdfDocument(pdf) as doc:
    page=doc[0]
    bitmap=page.render(scale=600/72)
    bitmap.to_pil().save(ROOT/'figure_1_600dpi.png',dpi=(600,600))
    bitmap.close()
    page.close()
