"""Write a separate QA deck. Do not overwrite the delivery file."""
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as T
from pathlib import Path
import sys
p=Presentation(sys.argv[1])
for s in p.slides:
    for a in list(s.shapes):
        if a.shape_type==T.GROUP or a.has_table or a.has_chart or (a.has_text_frame and a.text) or (a.shape_type==T.PICTURE and a.name not in sys.argv[3:]):
            a._element.getparent().remove(a._element)
with Path(sys.argv[2]).open('xb') as f:p.save(f)
