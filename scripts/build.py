"""Build reviewed slide layouts, preserving overlapping artwork as single objects."""
from pathlib import Path
from io import BytesIO
import json,sys
from PIL import Image
from lxml.etree import SubElement
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as S
from pptx.enum.text import PP_ALIGN,MSO_ANCHOR,MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from batch import donut
from extra import bars,dots

def build(spec,out):
    base=spec.parent
    cfg=json.loads(spec.read_text(encoding='utf8'))
    pres=Presentation(base/cfg['base']) if cfg.get('base') else Presentation()
    if not cfg.get('base'):pres.slide_width=12192000;pres.slide_height=6858000
    for page in cfg['pages']:
        if page.get('reviewed') is not True:raise ValueError('逐页核对后方可生成')
        src=Image.open(base/page['source'])
        W=page.get('width',src.width);scale=pres.slide_width/W;H=pres.slide_height/scale
        if abs(src.width/src.height-W/H)>.004:raise ValueError('page aspect ratio mismatch')
        def u(v):return round(v*scale)
        rgb=lambda c:RGBColor.from_string(c.strip('#'))
        slide=pres.slides.add_slide(pres.slide_layouts[6])
        slide.background.fill.solid();slide.background.fill.fore_color.rgb=rgb(page.get('background','FFFFFF'))
        def write(tf,value,size,color,bold,align='left',pad=0):
            tf.word_wrap=False;tf.auto_size=MSO_AUTO_SIZE.NONE;tf.vertical_anchor=MSO_ANCHOR.MIDDLE
            tf.margin_left=u(pad);tf.margin_right=tf.margin_top=tf.margin_bottom=0
            for i,line in enumerate(value.split('\n')):
                p=tf.add_paragraph() if i else tf.paragraphs[0]
                p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[align]
                p.space_before=p.space_after=Pt(0)
                r=p.add_run();r.text=line;r.font.name=cfg.get('font','Microsoft YaHei');r.font.size=Pt(size*scale/12700)
                r.font.bold=bold;r.font.color.rgb=rgb(color)
                SubElement(r._r.get_or_add_rPr(),qn('a:ea'),typeface=r.font.name)
        names=set()
        for o in page['objects']:
            k,n=o['kind'],o['name'];x,y,w,h=o['box'];bounds=list(map(u,o['box']))
            if n in names or min(x,y)<0 or min(w,h)<=0 or x+w>W+.5 or y+h>H+.5:raise ValueError(n)
            names.add(n)
            if o.get('occluded') and k!='composite' and not o.get('completeAsset'):raise ValueError('遮挡未处理 '+n)
            if k in ['composite','picture','background']:
                if k=='background' and not o.get('clean'):raise ValueError('确认无残留后再使用底图')
                if 'asset' in o:buf=str(base/o['asset'])
                else:
                    if k=='background' or w*h>.94*W*H:raise ValueError('禁止以完整原图作底')
                    l,t,r,b=o.get('crop',[x,y,x+w,y+h]);f=src.width/W
                    buf=BytesIO();src.crop(tuple(round(v*f) for v in [l,t,r,b])).save(buf,'PNG');buf.seek(0)
                sh=slide.shapes.add_picture(buf,*bounds)
            elif k=='bars':
                if not len(o['vs'])==len(o['labs'])==len(o['cols']) or not 0<=min(o['vs'])<=max(o['vs'])<=o['limit'] or o['limit']<=0:raise ValueError(n)
                sh=bars(slide,bounds,o)
            elif k=='dots':
                if not isinstance(o['count'],int) or o['count']<1 or (o['count']-1)//5*6+5>h+.01 or w<31.7:raise ValueError(n)
                sh=dots(slide,o,u)
            elif k=='text':
                sh=slide.shapes.add_textbox(*bounds);write(sh.text_frame,o['text'],o['size'],o['color'],o.get('bold',True),o.get('align','left'))
            elif k=='shape':
                radius=o.get('radius',0)
                sh=slide.shapes.add_shape(S.OVAL if o.get('oval') else S.ROUNDED_RECTANGLE if radius else S.RECTANGLE,*bounds)
                if radius:sh.adjustments[0]=min(.5,radius/min(w,h))
                sh.fill.solid();sh.fill.fore_color.rgb=rgb(o['color']);sh.line.fill.background()
                st=sh._element.find(qn('p:style'))
                if st is not None:sh._element.remove(st)
            elif k=='table':
                rows=o['rows'];widths=o['columns'];heights=o['heights']
                if len(rows)!=len(heights) or sum(widths)!=w or sum(heights)!=h or any(len(row)!=len(widths) for row in rows):raise ValueError('table dimensions')
                sh=slide.shapes.add_table(len(rows),len(widths),*bounds);tbl=sh.table;tbl.first_row=False;tbl.horz_banding=False
                for j,v in enumerate(widths):tbl.columns[j].width=u(v)
                for i,row in enumerate(rows):
                    tbl.rows[i].height=u(heights[i])
                    for j,t in enumerate(row):
                        c=tbl.cell(i,j);c.vertical_anchor=MSO_ANCHOR.MIDDLE;c.margin_left=u(o.get('padding',12));c.margin_top=c.margin_bottom=c.margin_right=0
                        c.fill.solid();c.fill.fore_color.rgb=rgb(o['header'] if i==0 else o['stripe'] if i%2 else 'FFFFFF')
                        fmt=o.get('cells',{}).get(f'{i},{j}',{})
                        if 'fill' in fmt:c.fill.fore_color.rgb=rgb(fmt['fill'])
                        c.margin_left=u(fmt.get('padding',o.get('padding',12)))
                        pr=c._tc.get_or_add_tcPr()
                        for side in 'BTRL':
                            ln=pr.makeelement(qn('a:ln'+side),w=str(u(.7)));pr.insert(0,ln)
                            SubElement(SubElement(ln,qn('a:solidFill')),qn('a:srgbClr'),val=fmt.get('horizontal' if side in 'BT' else 'vertical','D6D9F1'))
                        write(c.text_frame,t,o['size'],fmt.get('color','FFFFFF' if i==0 else o['color']),fmt.get('bold',i==0 or j==0))
            elif k=='donut':
                ch=donut(slide,bounds,o['labels'],o['values'],o['colors'],o['total'],n)
                if 'hole' in o:
                    ch._chartSpace.find('.//'+qn('c:firstSliceAng')).set('val',str(o.get('angle',0)))
                    ch._chartSpace.find('.//'+qn('c:holeSize')).set('val',str(o['hole']))
                    for pt in ch.series[0].points:pt.format.line.fill.background()
                continue
            else:raise ValueError(k)
            if k=='shape' and 'alpha' in o:
                if not 0<=o['alpha']<=100:raise ValueError(n)
                SubElement(sh._element.find('.//'+qn('a:srgbClr')),qn('a:alpha'),val=str(round(1000*o['alpha'])))
            sh.name=n
    with out.open('xb') as file:pres.save(file)
if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
