"""Round-trip single series charts, table cells and text in memory only."""
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn
from io import BytesIO
from openpyxl import load_workbook
import sys
def check(ok,label):
 if not ok:raise ValueError(label)
def values(c):
 check(len(c.series)==1,'仅支持单系列')
 v=[r[1] for r in list(load_workbook(BytesIO(c.part.chart_workbook.xlsx_part.blob),data_only=True).active.values)[1:]]
 data=c.series[0].values
 check(len(v)==len(data) and all(abs(x-y)<1e-7 for x,y in zip(v,data)),'图表缓存与工作簿不一致')
 return v
p=Presentation(sys.argv[1]);tests=[];txt=False
for i,s in enumerate(p.slides):
 ids=[a.get('id') for a in s._element.iter(qn('p:cNvPr'))]
 check(len(ids)==len(set(ids)),f'第{i+1}页重复对象编号')
 for j,a in enumerate(s.shapes):
  if a.has_chart:
   c=a.chart;v=values(c);v[0]+=1
   d=CategoryChartData();d.categories=[x.label for x in c.plots[0].categories];d.add_series('test',v);c.replace_data(d);tests.append((i,j,'chart',v))
  elif a.has_table:
   a.table.cell(0,0).text='test';tests.append((i,j,'table','test'))
  elif not txt and a.has_text_frame and a.text.strip():
   txt=True;a.text='test';tests.append((i,j,'text','test'))
check(tests,'未找到测试对象')
b=BytesIO();p.save(b);b.seek(0);p=Presentation(b)
for i,j,k,v in tests:
 a=p.slides[i].shapes[j]
 actual=values(a.chart) if k=='chart' else a.table.cell(0,0).text if k=='table' else a.text
 check(actual==v,(i+1,j,k))
print('通过',len(p.slides),'页',len(tests),'项修改回读')
