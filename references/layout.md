# 执行与标注

将 scripts 复制到本次任务的工作目录，保留文件名。Python 3.12 和 Node 22 可用。优先使用已有依赖，缺少时在隔离环境安装 requirements.txt 和 package.json 中的依赖。OCR 可选，使用随附简体中文模型，来源 https://github.com/tesseract-ocr/tessdata_fast ，许可见 scripts/LICENSE-tessdata.txt。若不可用，逐页视觉识别。

在脚本副本目录执行，输入输出名按任务替换，每次使用新输出名。

```sh
python3 prepare.py source.pdf inputs
node ocr.cjs inputs ocr
python3 build.py layout.json editable.pptx
python3 ppt_check.py editable.pptx
python3 check_edits.py editable.pptx
python3 layers.py editable.pptx inspection.pptx 背景
```

prepare 支持单图、目录、PDF 和无变换的逐页全幅图片 PPTX。OCR 只产出识别候选。助手负责对照原图创建 layout.json。source、asset 和 base 相对于 JSON。新建默认 16∶9，其他比例请用相同比例的无幻灯片空白演示作为顶层 base。对象名页内唯一，box 依次为左、上、宽、高，按页面 width 等比换算，颜色为六位十六进制。布局结构示意如下，按实际情况替换全部内容。

```json
{"font":"Microsoft YaHei","pages":[{"source":"inputs/001.png","width":960,"background":"FFFFFF","reviewed":false,"objects":[{"kind":"shape","name":"标题底色","box":[40,40,350,70],"color":"173995"},{"kind":"text","name":"标题","box":[52,45,324,60],"size":32,"text":"标题示例","color":"FFFFFF"},{"kind":"composite","name":"产品组合","box":[500,60,400,430],"occluded":true}]}]}
```

- text 指定 text、size、color，bold 默认真，align 可选 left、center、right，显式换行。
- shape 指定 color，可加 radius 或 oval。颜色使用六位十六进制值。
- table 指定 rows、columns、heights、size、color、header、stripe。各列宽及各行高须分别与外框吻合。
- picture、composite 可指定 asset 为透明 PNG，或使用原图裁片，crop 为左、上、右、下，省略时按 box 截取。裁片不可带走无关字或相邻对象。非纯色背景若裁片有明显矩形边界，应使用透明素材或扩大保留范围。遮挡组写 occluded 为 true、kind 为 composite，只有确认独立素材完整时才用 completeAsset。background 需提供已去字、去前景的 asset 和 clean 为 true。
- bars 为原生横向条形图，按从上到下的顺序提供 vs、labs、cols 三个等长数组，分别为非负数值、分类名和颜色。limit 为横轴上限，gap 为间距百分比，rev 为是否反向。坐标轴隐藏，另建文本标签。
- dots 生成可整体移动的圆点组。count 为正整数，color 为颜色。每行 5 个，自下而上排列，框宽至少 32，高度建议为行数乘 6。各组数量要与原图标注及合计逐一对照。
- shape 可加 alpha 表示不透明度，0 至 100。donut 可加 hole 表示内径百分比，配合 angle 设置起始角度。
- table 可加 cells。键为从零开始的行列号，如 "2,1" 表示第三行第二列。属性可选 fill、color、bold、padding、horizontal、vertical，最后两项为横竖边线颜色。

- donut 提供 labels、values、colors、total，合计需准确。外置标签必须另行同步。
- layers 会移除组合、前景图片、表格、图表和非空文本框，保留原生基础形状及参数指定名称的图片。检查副本不用于脱敏。check_edits 在内存中试改第一个文字、各表首格和单系列图表并回读，复杂第三方图表需另验。
- 分别渲染成同尺寸 PNG，再逐页调用 python3 report.py inputs/001.png render1.png inspection1.png compare1.html。脚本自身不渲染 PPTX。
