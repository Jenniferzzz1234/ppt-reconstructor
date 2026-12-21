"""Inspect slide structure and chart values."""
import sys,math,argparse,io,zipfile
from pathlib import Path
from openpyxl import load_workbook
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.shapes import MSO_SHAPE_TYPE
from lxml.etree import fromstring
from pptx.oxml.ns import qn

def walk(shapes):
    for obj in shapes:
        if obj.shape_type==MSO_SHAPE_TYPE.GROUP:yield from walk(obj.shapes)
        else:yield obj

def audit(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip():raise ValueError('File corruption')
        for n in z.namelist():
            if n.endswith(('.xml','.rels')):fromstring(z.read(n))
    p=Presentation(path)
    for page,s in enumerate(p.slides,1):
        objs=list(walk(s.shapes))
        tx=[a for a in objs if a.has_text_frame and a.text]
        pics=[a for a in objs if a.shape_type==MSO_SHAPE_TYPE.PICTURE]
        charts=[a for a in objs if a.has_chart]
        print(page,'对象',len(objs),'文字框',len(tx),'图片',len(pics),'图表',len(charts),'表格',sum(a.has_table for a in objs))
        for a in pics:
            if not a.image.blob:raise ValueError(a.name)
            if a.width*a.height>.9*p.slide_width*p.slide_height:print('检查整页背景是否带字',a.name)
        for a in charts:
            print(a.name,[list(b.values) for b in a.chart.series])
    return p

if __name__=='__main__':audit(sys.argv[1])
