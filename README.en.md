# PPT Reconstructor

[中文](README.md) · v0.2

Rebuild image-based slides as editable PowerPoint objects. An assistant reviews the layout, checks the text and decides which overlapping elements can move independently. The builder consumes a reviewed JSON file. OCR alone cannot produce this layout.

![Synthetic field observations](examples/original.png)

## Quick start

Use Python 3.12 on macOS or Linux. The setup script creates a virtual environment, installs dependencies and runs the smoke test. Use an unused output filename.

```sh
sh setup.sh
.venv/bin/python scripts/build.py examples/layout.json demo.pptx
.venv/bin/python scripts/check_edits.py demo.pptx
python3 package_skill.py
```

Import `dist/ppt-reconstructor.skill` from the personal Skills page. In a new chat, select the skill and attach the source slides. Ask it to preserve the design, make text editable and inspect layers after moving foreground objects.

The synthetic [example](examples/layout.json) produces five text boxes, a shape, a chart with an embedded workbook and a table. Update standalone labels and table cells separately when changing chart values.

## New inputs

Activate the virtual environment. Run `python scripts/prepare.py source.pdf inputs` for images, image folders, PDFs or presentations with one uncropped full-slide picture per page. Preserve mixed decks and export a separate reference PDF. For optional Simplified Chinese OCR, install Node.js 22 and npm, run `sh setup.sh --ocr`, then `node scripts/ocr.cjs inputs ocr`.

Review every page and author a [layout](references/layout.md) using the example schema. Check asset paths before processing external JSON. Keep occluded subjects together when complete assets are unavailable. Never infer precise values from bar heights. Build with your JSON, run the edit checks and render both the deck and a copy stripped of foreground objects. Supply a separate renderer. Inspection copies may retain media.

No open-source license has been granted for the project code. The bundled Chinese model comes from [tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast) under [Apache 2.0](scripts/LICENSE-tessdata.txt).
