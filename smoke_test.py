"""Build a synthetic example and test the incomplete-layer guard."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from pptx import Presentation

root = Path(__file__).resolve().parent
def run(script, *args, check=True):
    return subprocess.run([sys.executable, root / 'scripts' / script, *args],
                          check=check, capture_output=not check, text=True)

with tempfile.TemporaryDirectory() as tmp:
    deck = Path(tmp) / 'demo.pptx'
    source = root / 'examples' / 'layout.json'
    run('build.py', source, deck)
    run('ppt_check.py', deck)
    run('check_edits.py', deck)
    run('layers.py', deck, Path(tmp) / 'base.pptx')
    shapes = Presentation(deck).slides[0].shapes
    assert len(shapes) == 8 and sum(s.has_chart for s in shapes) == 1
    assert sum(s.has_table for s in shapes) == 1
    assert len(Presentation(Path(tmp) / 'base.pptx').slides[0].shapes) == 1
    doc = json.loads(source.read_text(encoding='utf8'))
    page = doc['pages'][0]
    page['source'] = str(source.parent / page['source'])
    page['objects'] = [dict(kind='picture', name='fragment', box=[0,0,100,100], occluded=True)]
    bad = Path(tmp) / 'invalid.json'
    bad.write_text(json.dumps(doc), encoding='utf8')
    result = run('build.py', bad, Path(tmp) / 'bad.pptx', check=False)
    assert result.returncode and '遮挡未处理' in result.stderr
    print('PASS')
