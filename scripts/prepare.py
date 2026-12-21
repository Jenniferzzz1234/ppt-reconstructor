"""Raster input normalizer. Refuse to flatten a mixed/editable deck silently."""
from pathlib import Path
import sys,re,io
from PIL import Image,ImageOps
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
def images(src):
    if src.is_dir():
        files=[p for p in src.iterdir() if p.suffix.lower() in {'.png','.jpeg','.jpg','.webp'}]
        for p in sorted(files,key=lambda p:re.split('(\\d+)',re.sub(r'\d+',lambda m:m.group().zfill(12),p.name.lower()))):
            yield ImageOps.exif_transpose(Image.open(p))
    elif src.suffix.lower()=='.pdf':
        import pypdfium2 as pdf
        doc=pdf.PdfDocument(src)
        for page in doc:
            yield page.render(scale=2560/page.get_width()).to_pil().copy()
    elif src.suffix.lower()=='.pptx':
        deck=Presentation(src)
        for i,s in enumerate(deck.slides,1):
            if len(s.shapes)!=1 or s.shapes[0].shape_type!=MSO_SHAPE_TYPE.PICTURE:
                raise ValueError(f'第 {i} 页包含其他对象，请先导出 PDF 保留原排版')
            a=s.shapes[0]
            if a.rotation or any((a.crop_left,a.crop_right,a.crop_top,a.crop_bottom)) or any(abs(x)>1000 for x in [a.left,a.top,a.width-deck.slide_width,a.height-deck.slide_height]) or a._element.xpath('.//a:xfrm[@flipH="1" or @flipV="1"]'):
                raise ValueError(f'第 {i} 页含裁切或变换，请用 PDF')
            im=Image.open(io.BytesIO(a.image.blob))
            if abs(im.width/im.height-deck.slide_width/deck.slide_height)>.005:raise ValueError('图片比例已变化，请用 PDF')
            yield im
    else:yield ImageOps.exif_transpose(Image.open(src))
if __name__=='__main__':
    src,dest=map(Path,sys.argv[1:]);dest.mkdir(parents=True,exist_ok=False)
    for i,im in enumerate(images(src),1):im.save(dest/f'{i:03}.png')
    if not list(dest.glob('*.png')):raise ValueError('未找到图片')
