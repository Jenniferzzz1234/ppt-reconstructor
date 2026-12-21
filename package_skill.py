"""Build an importable skill archive from an explicit resource list."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
files = ['SKILL.md', 'references/layout.md']
files += ['scripts/' + name for name in (
    'batch.py build.py check_edits.py extra.py layers.py prepare.py report.py '
    'ocr.cjs package.json requirements.txt chi_sim.traineddata '
    'LICENSE-tessdata.txt ppt_check.py'
).split()]
dest = root / 'dist' / 'ppt-reconstructor.skill'
dest.parent.mkdir(exist_ok=True)
with ZipFile(dest, 'w', ZIP_DEFLATED) as archive:
    for name in files:
        archive.write(root / name, 'ppt-reconstructor/' + name)
print(dest)
