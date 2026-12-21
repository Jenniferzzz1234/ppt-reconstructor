# PPT Reconstructor

[English](README.en.md) · v0.2 · 个人技能与本地工具

把图片版演示文稿还原成可以改字、移动图片和调整图表数据的 PowerPoint。适用于单张图片、图片目录、PDF 和逐页全幅图片型 PPTX。由助手判断版式和遮挡关系，脚本根据核对过的标注生成原生对象。

![虚构的三处观测点数据示例](examples/original.png)

示例使用虚构数字生成。运行后可更改标题，编辑环形图的内嵌数据，或逐格修改表格。图中数字与表格各自独立，修改数据后需同步更新。

## 在聊天中使用

运行 `python3 package_skill.py`，在个人技能页选择「添加技能」→「从电脑上传」，导入 `dist/ppt-reconstructor.skill`。已安装的用户直接选中技能并上传原稿即可。

> 把附件按原版式还原为可编辑 PPTX。标题、正文、色块分别可改。相互遮挡且没有完整素材的产品和装饰保留为一张可移动图片。交付前检查图层移开后的底图，并提供对比预览。

## 本地试跑

推荐 Python 3.12。macOS 或 Linux 在项目根目录执行。安装步骤需要能访问软件包源。

```sh
sh setup.sh
.venv/bin/python scripts/build.py examples/layout.json demo.pptx
.venv/bin/python scripts/check_edits.py demo.pptx
```

首次运行安装脚本会在本项目建立虚拟环境并运行测试。输出文件名须未被占用。需要本地简体中文 OCR 时准备 Node.js 22 和 npm，运行 `sh setup.sh --ocr`。其他平台可在虚拟环境内使用 `python -m pip install -r scripts/requirements.txt` 和 `python smoke_test.py`。

## 处理自己的稿件

1. 用 `python scripts/prepare.py source.pdf inputs` 导出页面。已有原生对象的混合稿应保留原件，另导出 PDF 对照。
2. 可选运行 `node scripts/ocr.cjs inputs ocr`。结果只含文字候选和位置。结合原图逐页核对数字、断行和单位。
3. 按[版式规范](references/layout.md)和[示例](examples/layout.json)创建自己的 JSON。优先复用完整素材，缺失的遮挡部分保留在最小完整组合中。没有分项金额时不按柱高猜数。
4. 用自己的 JSON 替换示例路径生成文件。检查保存回读，并渲染原稿、成品和隐藏前景的副本。渲染器需另备，检查副本可能仍含原始媒体。

## 范围与授权

本项目为半自动工作流。示例演示已标注页面的生成，不代表任意图片都能自动拆层。运行前检查外部 JSON 引用的文件路径。请勿将客户资料提交到仓库。

项目代码暂未授予开源许可。随附中文识别模型来自 [tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast)，保留其 [Apache 2.0 许可](scripts/LICENSE-tessdata.txt)。
