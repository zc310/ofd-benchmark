# PDF → OFD 对比测试

> [OFD 库汇总](ofd-libraries.md)：各 OFD 库能力 / 许可证对比表
>
> [OFD → PDF 对比测试](ofd-to-pdf.md)：反方向 OFD→PDF 转换对比



## 测试库

| 库 | 版本 | 说明 |
|---|---|---|
| [go-zc310-ofd](https://github.com/zc310/ofd) | v0.3.1-0.20261216023341-ab2c54e860d6 | 基于 pdfcpu 的 PDF→OFD 导入器（路径/文本/图片/注解/渐变/图案/网格/大纲/元数据），文本保留为可提取 TextObject |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | v1.4.3-0.20261215233020-15a132aa4877 | 使用 ConvertPDF + pdfgo，支持路径/文本/图片/注解 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.5.4 | 使用 ofdrw-converter PDFConverter，文本转为矢量轮廓 |
| [node-jsofd](https://github.com/Hufe921/jsOFD) | 1.0.1 | 使用 pdfToOfd + pdfjs-dist 重放绘制指令流（路径/文本/图片），不转换注解/渐变/图案/Type3/剪裁 |

> `node-jsofd` 安装：`npm install @hufe921/jsofd pdfjs-dist`（Node <22 需补 `process.getBuiltinModule`，见 `node/pdf2ofd_jsofd.mjs`）

## 测试文件

直接使用数科版式阅读器导出的参考 PDF（即 OFD→PDF 测试的对比基准），保证与 OFD→PDF 测试同一组文档。

| 文件               | 大小 | 页数    | 说明                                           |
|--------------------|------|---------|------------------------------------------------|
| hello.pdf          | 3.50K | 1 页    | 简单文本                                       |
| ano.pdf            | 904.00K | 3 页    | 发票                                           |
| 999.pdf            | 80.00K  | 5 页    | 简单文档                                       |
| intro.pdf          | 6.70M | 42 页   | 介绍文档                                       |
| zsbk.pdf           | 1.60M | 2 页    | 签章文件                                       |
| 1000-pages.pdf     | 2.40M | 1000 页 | 多页文档                                       |
| GBT_33190-2016.pdf | 4.80M | 132 页  | GB/T 33190-2016 标准正文（字体全内嵌、图表多） |

## 测试环境

<!-- benchmark-environment:start -->

- 系统：Ubuntu 24.04.5 LTS (x86_64)
- CPU：AMD EPYC 7763 64-Core Processor（4 逻辑核心）
- 内存：15.6 GiB
<!-- benchmark-environment:end -->
- 系统已安装 `apt-get install fonts-wqy-zenhei fonts-noto-cjk`
- 测试前运行 `bash tools/install-fonts.sh`，下载 `doc-foundertype.zip`、`doc-zhongyi-etc.zip`、`latin-fonts.zip` 并安装到用户目录 `~/.local/share/fonts/hanzi-fonts/`，随后刷新字体缓存。字体下载链接与依赖安装命令见 [README：快速开始](../README.md#快速开始)；GitHub Actions 已加入此准备步骤。

> 所有转换器均由 GitHub Actions 在上述环境统一评测。回环统一使用 go-zc310-ofd，不改用各库自身回环；转换耗时、文件大小、回环像素及文本比较分别记录。

## 转换速度

图表按库累加全部文件的耗时、CPU 总时间和输出大小；耗时为单次测量，多页文件可能主导总耗时。

<!-- benchmark-charts:pdf:start -->

![PDF → OFD 各库总耗时、CPU 总时间及输出总大小](charts/pdf-to-ofd-combined.svg)

每项仅在全部文件有有效结果时显示；缺失项标为“无完整结果”。时间列中深色为总耗时（墙钟），浅色为 CPU 总时间，二者共用秒刻度；CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程，包含启动和包装脚本开销，多核并行时可超过墙钟时间。大小按表格中的取整数值累加，MB 为 100 万字节。文件较小不一定表示质量更好，请结合还原度等结果查看。
<!-- benchmark-charts:pdf:end -->

<!-- benchmark-table:pdf-speed:start -->

| 转换器 | hello.pdf | ano.pdf | 999.pdf | intro.pdf | zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | **22ms** | **83ms** | **81ms** | 506ms | 786ms | 1.15s | 1.67s | 3 |
| go-xiaoqidun-ofdgo | 38ms | 134ms | **81ms** | **332ms** | **570ms** | **544ms** | **946ms** | 4 |
| java-ofdrw | 1.14s | 2.38s | 2.68s | 7.20s | 3.95s | 6.58s | 88.90s | 0 |
| node-jsofd | 341ms | 629ms | 3.40s | 10.61s | 5.61s | 3.45s | 9.58s | 0 |
<!-- benchmark-table:pdf-speed:end -->

### CPU 总时间

CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程；包含启动和包装脚本开销。多核并行时可超过墙钟时间。历史数据未采集此指标，FAILED 表示尚未采集或转换失败，需重新运行基准。

<!-- benchmark-table:pdf-cpu:start -->

| 转换器 | hello.pdf | ano.pdf | 999.pdf | intro.pdf | zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | **32ms** | **104ms** | **103ms** | **553ms** | **836ms** | **1.45s** | **1.91s** | 7 |
| go-xiaoqidun-ofdgo | 46ms | 195ms | 137ms | 794ms | 1.38s | 1.51s | 2.80s | 0 |
| java-ofdrw | 3.03s | 7.07s | 7.96s | 16.62s | 10.40s | 17.20s | 110.86s | 0 |
| node-jsofd | 415ms | 1.07s | 969ms | 7.22s | 6.50s | 5.43s | 11.93s | 0 |
<!-- benchmark-table:pdf-cpu:end -->

### 进程树内存峰值

Linux 下每 10ms 采样转换进程及其存活子孙进程的 RSS（驻留物理内存）之和，取采样峰值，包含包装脚本和运行时；MB 为 100 万字节。共享内存会重复计数，不等于实际独占物理内存；短于采样间隔的峰值、采样期间退出或脱离进程树的进程可能遗漏，读取受限也可能低估。采样带来少量额外开销。历史数据或未采到有效 RSS 显示为 FAILED，需重新运行基准。

<!-- benchmark-table:pdf-memory:start -->

| 转换器 | hello.pdf | ano.pdf | 999.pdf | intro.pdf | zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | **31.85MB** | **50.49MB** | **60.38MB** | 122.05MB | **217.84MB** | 188.94MB | **138.19MB** | 5 |
| go-xiaoqidun-ofdgo | 45.28MB | 87.65MB | 88.42MB | **105.42MB** | 230.98MB | **120.05MB** | 203.92MB | 2 |
| java-ofdrw | 206.84MB | 461.07MB | 499.70MB | 629.40MB | 740.55MB | 726.95MB | 1698.01MB | 0 |
| node-jsofd | 138.93MB | 212.66MB | 181.90MB | 528.35MB | 452.50MB | 649.07MB | 1040.07MB | 0 |
<!-- benchmark-table:pdf-memory:end -->

## OFD 文件大小

<!-- benchmark-table:pdf-ofd-size:start -->

| 转换器 | hello.pdf | ano.pdf | 999.pdf | intro.pdf | zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | **1.68K** | 406.36K | 61.16K | 7.31M | 1.59M | 4.83M | **7.03M** | 2 |
| go-xiaoqidun-ofdgo | 5.02K | **83.94K** | **54.18K** | **7.14M** | **1.41M** | **642.85K** | 8.09M | 5 |
| java-ofdrw | 5.55K | 601.33K | 817.81K | 8.65M | 1.55M | 3.48M | 28.80M | 0 |
| node-jsofd | 2.95K | 2.18M | 590.22K | 34.76M | 12.87M | 31.75M | 34.32M | 0 |
<!-- benchmark-table:pdf-ofd-size:end -->

## 文件大小对比（输出 OFD / 原 PDF）

比值为输出 OFD 字节数除以源 PDF 字节数，`1.00` 表示与源 PDF 等大；**加粗**为最小值。

<!-- benchmark-table:pdf-size-ratio:start -->

| 转换器 | hello.pdf | ano.pdf | 999.pdf | intro.pdf | zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf |
|---|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | **0.48** | 0.45 | 0.77 | 1.09 | 1.01 | 2.54 | **1.45** |
| go-xiaoqidun-ofdgo | 1.42 | **0.09** | **0.68** | **1.06** | **0.90** | **0.33** | 1.67 |
| java-ofdrw | 1.58 | 0.67 | 10.23 | 1.29 | 0.99 | 1.83 | 5.96 |
| node-jsofd | 0.84 | 2.47 | 7.38 | 5.18 | 8.18 | 16.72 | 7.10 |
<!-- benchmark-table:pdf-size-ratio:end -->

## 还原度对比

将每个转换器输出的 OFD 再经 go-zc310-ofd 转回 PDF（回环），与源 PDF 做像素对比（96 DPI）与文本对比。

像素脚本对 `1000-pages` 仅取前 3 页（仍校验总页数一致）；文本比较仍处理完整文档。所有转换器均使用相同的采样与评测规则。

**像素相似度**（100% 为完全相同）：

<!-- benchmark-table:pdf-pixel-similarity:start -->

| 转换器             |    hello.pdf |      ano.pdf |      999.pdf |    intro.pdf |     zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
| ------------------ | -----------: | -----------: | -----------: | -----------: | -----------: | -------------: | -----------------: | -------: |
| go-zc310-ofd       |     99.6836% | **99.9788%** | **99.5648%** | **99.9959%** | **99.8003%** |   **99.8448%** |       **99.9783%** |        6 |
| go-xiaoqidun-ofdgo |     99.6840% |     98.6131% |     98.8882% |     97.7070% |     99.5634% |       99.6366% |           99.8222% |        0 |
| java-ofdrw         | **99.8475%** |     98.7176% |     98.7505% |     99.5671% |     99.1697% |       97.9930% |           99.6430% |        1 |
| node-jsofd         |     99.4301% |     95.3899% |     99.3818% |       FAILED |     99.1837% |       99.5017% |           99.9439% |        0 |
<!-- benchmark-table:pdf-pixel-similarity:end -->

**SSIM 结构相似度**（96 DPI）：与 OFD→PDF 使用相同的 RGB 7×7 均匀窗口 SSIM（样本协方差，`K1=0.01`、`K2=0.03`、`data_range=255`），窗口和通道平均后负分截为 0 并乘 100%，各页等权平均。沿用相同的页面尺寸、缺页和近乎空白输出检查，以及 `intro` 排除页和 `1000-pages` 前 3 页采样规则。新增指标尚无统一重测结果时记 `FAILED`。

<!-- benchmark-table:pdf-ssim:start -->

| 转换器             |    hello.pdf |      ano.pdf |      999.pdf |    intro.pdf |     zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
| ------------------ | -----------: | -----------: | -----------: | -----------: | -----------: | -------------: | -----------------: | -------: |
| go-zc310-ofd       |     98.7609% | **99.9834%** | **98.7053%** | **99.9957%** | **99.1629%** |   **99.6360%** |       **99.9912%** |        6 |
| go-xiaoqidun-ofdgo |     98.7631% |     81.8531% |     95.3989% |     94.5968% |     97.5629% |       99.6324% |           99.7088% |        0 |
| java-ofdrw         | **99.3623%** |     90.1064% |     96.0226% |     98.3258% |     96.7755% |       95.4830% |           98.9734% |        1 |
| node-jsofd         |     98.2724% |     89.4175% |     97.9812% |       FAILED |     97.3311% |       99.0147% |           99.9209% |        0 |
<!-- benchmark-table:pdf-ssim:end -->

**提取文本字符数**（从转换后 OFD 提取，参考 PDF 提取字符数见括号）：

<!-- benchmark-table:pdf-text-extraction:start -->

| 转换器 | hello.pdf(22) | ano.pdf(7091) | 999.pdf(3934) | intro.pdf(5543) | zsbk.pdf(1150) | 1000-pages.pdf(263999) | GBT_33190-2016.pdf(107779) |
|---|---:|---:|---:|---:|---:|---:|---:|
| go-zc310-ofd | 22 | 8465 | 9706 | 6979 | 2296 | 344451 | 171097 |
| go-xiaoqidun-ofdgo | 22 | 11353 | 9614 | 6809 | 2774 | 321998 | 167873 |
| java-ofdrw | 0 | 7048 | 0 | 1588 | 3 | 321998 | 714 |
| node-jsofd | 25 | 7417 | 9913 | 10222 | 2776 | 326448 | 226107 |
<!-- benchmark-table:pdf-text-extraction:end -->

**文本相似度**（4-gram Jaccard，100% 为与源 PDF 提取文本完全一致）：

<!-- benchmark-table:pdf-text-similarity:start -->

| 转换器             |     hello.pdf |      ano.pdf |      999.pdf |    intro.pdf |     zsbk.pdf | 1000-pages.pdf | GBT_33190-2016.pdf | 胜出次数 |
| ------------------ | ------------: | -----------: | -----------: | -----------: | -----------: | -------------: | -----------------: | -------: |
| go-zc310-ofd       | **100.0000%** |     50.3382% | **64.5852%** |     70.5441% | **43.9967%** |       93.0736% |           42.0165% |        3 |
| go-xiaoqidun-ofdgo | **100.0000%** |     29.8165% |     34.2127% | **72.9782%** |      9.3659% |   **98.8604%** |       **44.4123%** |        3 |
| java-ofdrw         |       0.0000% | **64.1196%** |      0.0000% |      4.5795% |      0.0000% |   **98.8604%** |            0.0159% |        1 |
| node-jsofd         | **100.0000%** |     36.1158% |     18.4070% |     15.1217% |      6.9421% |       30.2548% |            1.0827% |        0 |
<!-- benchmark-table:pdf-text-similarity:end -->


## 复现

```bash
export BENCHMARK_BUILD_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
export GOWORK=off
mkdir -p "$BENCHMARK_BUILD_DIR/bin"
# 编译 zc310 ofd-converter（PDF→OFD / OFD→PDF / OFD→TXT）
(cd /home/go/workspace/ofd && go build -o "$BENCHMARK_BUILD_DIR/bin/ofd-converter" ./cmd/ofd-converter)

# 编译基准测试驱动（上级存在 go.work 时需 GOWORK=off）
go build -o "$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" ./cmd/pdf2ofd-benchmark

# 编译 ofdgo PDF→OFD 转换器
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-pdf2ofd" ./cmd/ofdgo-pdf2ofd

# 运行全部转换器（单个文件）
"$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" testdata/suwell/hello.pdf

# 批量运行所有测试文件
for f in testdata/suwell/*.pdf testdata/standards/*.pdf; do
  "$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" "$f"
done

# 还原度/文本对比（输出位于 /tmp/ofd-benchmark/output_ofd/）
python3 tools/compare_pdf2ofd.py 96
```
