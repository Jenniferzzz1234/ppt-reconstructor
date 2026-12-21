from copy import deepcopy
from io import BytesIO
from pptx.oxml.ns import qn
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.dml.color import RGBColor
from pptx.util import Pt
from lxml.etree import SubElement
def append_flat(dest,path):
 src=Presentation(path)
 if abs(src.slide_width/src.slide_height-dest.slide_width/dest.slide_height)>.001:raise ValueError("aspect mismatch")
 for old in src.slides:
  new=dest.slides.add_slide(dest.slide_layouts[6]);ids={}
  for rel in old.part.rels.values():
   typ=rel.reltype.split('/')[-1]
   if typ=='image':ids[rel.rId]=new.part.get_or_add_image_part(BytesIO(rel.target_part.blob))[1]
   elif typ not in ('slideLayout','notesSlide'):raise ValueError('unsupported '+typ)
  for obj in old.shapes:
   node=deepcopy(obj._element)
   for elem in node.iter():
    for prop,val in elem.attrib.items():
     if prop.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'):elem.set(prop,ids[val])
   new.shapes._spTree.insert_element_before(node,'p:extLst')
def donut(slide,bounds,names,amounts,colors,total,title):
 if not len(names)==len(amounts)==len(colors) or abs(sum(amounts)-total)>1e-6 or min(amounts)<0 or total<=0:raise ValueError('invalid budget')
 data=CategoryChartData();data.categories=names;data.add_series(title,amounts)
 shape=slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT,*bounds,data);shape.name=title
 c=shape.chart;c.has_title=False;c.has_legend=False
 for pt,col in zip(c.series[0].points,colors):
  pt.format.fill.solid();pt.format.fill.fore_color.rgb=RGBColor.from_string(col)
  pt.format.line.color.rgb=RGBColor.from_string('FFFFFF');pt.format.line.width=Pt(.8)
 for k,v in [('firstSliceAng',270),('holeSize',67)]:c._chartSpace.find('.//'+qn('c:'+k)).set('val',str(v))
 return c
