"""Generate a self-contained review page for a source image, its render and a removed-layer render."""
import base64,sys,json
from pathlib import Path
def data(p):
    return 'data:image/png;base64,'+base64.b64encode(Path(p).read_bytes()).decode()
a,b,c,out=sys.argv[1:]
html='''<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>分层复核</title>
<style>body{margin:2% auto;width:94%;max-width:1300px;background:#f3f5fc;color:#13224a;font:16px/1.55 system-ui}h1{font-size:23px}nav,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:12px 0}button{font:inherit;color:inherit;background:#e1e6f6;border:none;border-radius:8px;padding:7px 14px;cursor:pointer}button.active{color:white;background:#1235ba}main{position:relative;overflow:hidden;box-shadow:0 6px 15px #13224a22}img{display:block;width:100%}#upper,i{position:absolute;top:0;left:0}i{height:100%;width:2px;background:#ff3862}input{flex:1;accent-color:#1235ba}</style><h1>图片转 PowerPoint · 分层复核</h1><nav><button>拖动对比</button><button>原图</button><button>重建预览</button><button>仅看底层</button></nav><main><img alt=原图 id=src><img alt=重建预览 id=upper><i></i></main><footer>原图<input type=range aria-label=对比 min=0 max=100 value=50>预览</footer><p>“仅看底层”隐藏文字框、表格、图表和前景图片，保留底板及其他原生形状。预览来自独立渲染器，字体可能与 PowerPoint 略有不同。</p><script>
const pics='''+json.dumps([data(a),data(b),data(c)])+''',q=x=>document.querySelector(x),buttons=[...document.querySelectorAll('button')],slider=q('input');q('#src').src=pics[0];function mode(i){buttons.forEach((b,j)=>b.classList.toggle('active',i===j));q('#upper').src=pics[i===3?2:1];slider.value=[50,100,0,0][i];slide()}function slide(){q('i').style.left=slider.value+'%';q('#upper').style.clipPath='inset(0 0 0 '+slider.value+'%)'}buttons.forEach((b,i)=>b.onclick=()=>mode(i));slider.oninput=slide;mode(0)</script></html>'''
with Path(out).open('x',encoding='utf8') as f:f.write(html)
