from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_TICK_LABEL_POSITION
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as S
from pptx.oxml.ns import qn
from lxml.etree import SubElement
from copy import deepcopy
def bars(slide,bounds,o):
 d=CategoryChartData();d.categories=o['labs'][::-1];d.add_series(o['name'],o['vs'][::-1])
 sh=slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED,*bounds,d);c=sh.chart
 c.has_legend=False;c.has_title=False
 c.value_axis.minimum_scale=0;c.value_axis.maximum_scale=o['limit']
 if o['rev']:c.value_axis.reverse_order=True
 for a in (c.category_axis,c.value_axis):a.visible=False;a.tick_label_position=XL_TICK_LABEL_POSITION.NONE;a.has_major_gridlines=False;a.format.line.fill.background()
 c.plots[0].gap_width=o['gap']
 for pt,col in zip(c.series[0].points,o['cols'][::-1]):
  pt.format.fill.solid();pt.format.fill.fore_color.rgb=RGBColor.from_string(col);pt.format.line.fill.background()
 c.series[0].format.line.fill.background()
 for key in ['axId','crossAx']:
  for el in c._chartSpace.iter(qn('c:'+key)):el.set('val',str(abs(int(el.get('val')))))
 return sh
def dots(slide,o,u):
 group=slide.shapes.add_group_shape();x,y,w,h=o['box']
 seed=group.shapes.add_shape(S.OVAL,u(x),u(y),u(4.9),u(4.9))
 seed.fill.solid();seed.fill.fore_color.rgb=RGBColor.from_string(o['color']);seed.line.fill.background()
 seed._element.remove(seed._element.find(qn('p:style')))
 gid=seed.shape_id
 for i in range(o['count']):
  el=deepcopy(seed._element) if i else seed._element
  tag=el.find('.//'+qn('p:cNvPr'));tag.set('name',o['name']+'-'+str(i+1));tag.set('id',str(gid+i))
  off=el.find('.//'+qn('a:off'));off.set('x',str(u(x+i%5*6.7)));off.set('y',str(u(y+h-5-i//5*6)))
  if i:group.shapes._spTree.insert_element_before(el,'p:extLst')
 group.shapes._spTree.recalculate_extents()
 return group
