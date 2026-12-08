# OFD → PDF 对比测试

> [OFD 库汇总](ofd-libraries.md)：各 OFD 库能力 / 许可证对比表
>
> [PDF → OFD 对比测试](pdf-to-ofd.md)：反方向 PDF→OFD 转换对比

## 测试库

| 库 | 版本 | 说明 |
|---|---|---|
| [go-zc310-ofd](https://github.com/zc310/ofd) | v0.2.8-0.20261208043334-9ee67a645a3d | `converter.PDF`，150 DPI |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | v1.3.5-0.20261208025611-3ea06a07ae84 | `ofdgo.RenderToMultiPagePDF`，150 DPI |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | `36e6877` | 原生 CPU 渲染，fontconfig 定位字体（无 DPI 参数） |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.5.3 | `PDFExporterPDFBox`（无 DPI 参数） |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 0.2.3 | `@miconvert/ofd-to-pdf`，`dpi: 150` |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | c0f1ed183b9a4502d5ac7b4f203bef9cabfe7307 | `ConvertHelper.ToPdf`（无 DPI 参数，PDF 体积偏大） |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 183e7521df714cfdb4e41705667c8e166086a2b4 | CLI `convert --dpi 150`，可搜索 PDF |

## 测试环境

<!-- benchmark-environment:start -->

- 系统：Ubuntu 24.04.5 LTS (x86_64)
- CPU：Intel(R) Xeon(R) 6975P-C（4 逻辑核心）
- 内存：15.3 GiB
<!-- benchmark-environment:end -->
- 系统已安装 `apt-get install fonts-wqy-zenhei fonts-noto-cjk`
- 测试前运行 `bash tools/install-fonts.sh`，下载 `doc-foundertype.zip`、`doc-zhongyi-etc.zip`、`latin-fonts.zip` 并安装到用户目录 `~/.local/share/fonts/hanzi-fonts/`，随后刷新字体缓存。字体下载链接与依赖安装命令见 [README：快速开始](../README.md#快速开始)；GitHub Actions 已加入此准备步骤。
- 栅格化 DPI：`rust-feuvan-ofdmanager`（`--dpi 150`）、`go-zc310-ofd`（`converter.DPI(150)`）、`go-xiaoqidun-ofdgo`（`WithDPI(150)`）、`node-ofd-to-pdf`（`dpi: 150`）统一为 150 DPI；`rust-ofdbox-folio`、`java-ofdrw`、`dotnet-sdhzth-ofdrwnet` 的 PDF 导出无 DPI 参数（矢量/内嵌资源）。

> 所有转换器均由 GitHub Actions 在上述环境统一评测。转换耗时、文件大小、文本提取及像素比较分别记录。

## 测试文件

测试用 OFD 文件来自：https://github.com/zc310/ofd-fixtures

| 文件           | 大小 | 说明         |
|----------------|------|--------------|
| hello.ofd      | 1.50K | 简单测试文件 |
| ano.ofd        | 702.00K | 带签章文件   |
| intro.ofd      | 7.20M | 介绍文档     |
| 1000-pages.ofd | 508.00K | 1000页文件   |
| 999.ofd        | 30.00K  | 带签章文件   |
| zsbk.ofd       | 1.50M | 数科签章文件 |

> `testdata/suwell/` 下的 `*.pdf` 为各 OFD 的参考转换结果，由**数科版式阅读器**导出，用作像素级对比基准。

## 测试结果

### 转换速度

图表按库累加全部文件的耗时和输出大小；耗时为单次测量，多页文件可能主导总耗时。

<!-- benchmark-charts:ofd:start -->

![OFD → PDF 各库总耗时及输出总大小](charts/ofd-to-pdf-combined.svg)

每项仅在全部文件有有效结果时显示；缺失项标为“无完整结果”。大小按表格中的取整数值累加，MB 为 100 万字节。文件较小不一定表示质量更好，请结合还原度等结果查看。

耗时无完整结果：`dotnet-sdhzth-ofdrwnet`（hello.ofd、ano.ofd、intro.ofd、1000-pages.ofd、999.ofd、zsbk.ofd）；`rust-feuvan-ofdmanager`（hello.ofd、ano.ofd、intro.ofd、1000-pages.ofd、999.ofd、zsbk.ofd）。

大小无完整结果：`dotnet-sdhzth-ofdrwnet`（hello.ofd、ano.ofd、intro.ofd、1000-pages.ofd、999.ofd、zsbk.ofd）；`rust-feuvan-ofdmanager`（hello.ofd、ano.ofd、intro.ofd、1000-pages.ofd、999.ofd、zsbk.ofd）。
<!-- benchmark-charts:ofd:end -->

<!-- benchmark-table:ofd-speed:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | **63ms** | 116ms | 283ms | 122ms | 150ms | **172ms** | 2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 321ms | **87ms** | **174ms** | **61ms** | **94ms** | 179ms | 4 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 112ms | 141ms | 449ms | 5.40s | 333ms | 273ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 1.22s | 1.42s | 2.65s | 3.18s | 2.57s | 2.02s | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 257ms | 580ms | 1.47s | 8.69s | 423ms | 922ms | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
<!-- benchmark-table:ofd-speed:end -->

### CPU 总时间

CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程；包含启动和包装脚本开销。多核并行时可超过墙钟时间。历史数据未采集此指标，FAILED 表示尚未采集或转换失败，需重新运行基准。

<!-- benchmark-table:ofd-cpu:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 61ms | 127ms | **327ms** | 146ms | 161ms | **191ms** | 2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **44ms** | **114ms** | 499ms | **145ms** | **114ms** | 203ms | 4 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 112ms | 138ms | 449ms | 5.40s | 333ms | 273ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.15s | 3.83s | 6.96s | 9.77s | 5.53s | 5.61s | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 421ms | 1.26s | 2.52s | 13.55s | 872ms | 1.71s | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
<!-- benchmark-table:ofd-cpu:end -->

### 进程树内存峰值

Linux 下每 10ms 采样转换进程及其存活子孙进程的 RSS（驻留物理内存）之和，取采样峰值，包含包装脚本和运行时；MB 为 100 万字节。共享内存会重复计数，不等于实际独占物理内存；短于采样间隔的峰值、采样期间退出或脱离进程树的进程可能遗漏，读取受限也可能低估。采样带来少量额外开销。历史数据或未采到有效 RSS 显示为 FAILED，需重新运行基准。

<!-- benchmark-table:ofd-memory:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 54.65MB | 102.76MB | 125.03MB | **31.80MB** | 134.72MB | 124.77MB | 1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **32.54MB** | 72.23MB | 86.67MB | 37.34MB | 77.26MB | 97.96MB | 1 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 35.57MB | **32.25MB** | **70.04MB** | 240.64MB | **68.65MB** | **46.12MB** | 4 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 303.44MB | 583.31MB | 537.24MB | 548.91MB | 972.57MB | 710.39MB | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 100.00MB | 148.82MB | 269.46MB | 1076.36MB | 133.90MB | 188.36MB | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
<!-- benchmark-table:ofd-memory:end -->

> - `java-ofdrw`: `org.ofdrw:ofdrw-converter:2.5.3`
> - `node-ofd2pdf`: `npm install @miconvert/ofd-to-pdf`，优先使用 CJS 入口，失败后回退 ESM 入口
> - `rust-ofdbox-folio`: 固定 Git revision `36e6877`；字体由 `fc-match` 按系统 fontconfig 配置解析，不依赖特定用户目录
>
> 各转换器的成功或失败情况以本轮结果表为准。

### PDF 文件大小

<!-- benchmark-table:ofd-pdf-size:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 10.01KB | 90.14KB | 7.49MB | **285.67KB** | 111.30KB | 1.44MB | 1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 4.91KB | **55.22KB** | 7.43MB | 353.21KB | **66.17KB** | 1.42MB | 2 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 81.64KB | 258.43KB | 9.03MB | 32.78MB | 602.89KB | 1.90MB | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 11.31MB | 18.93MB | 9.38MB | 2.00MB | 28.98MB | 21.03MB | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **1.64KB** | 196.51KB | **1.08MB** | 9.18MB | 82.92KB | **559.27KB** | 3 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
<!-- benchmark-table:ofd-pdf-size:end -->

### 提取文本字符数

<!-- benchmark-table:ofd-text-extraction:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 22 | 7232 | 5544 | 242999 | 3934 | 1162 | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 22 | 7091 | 5541 | 242999 | 3971 | 1150 | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 8 | 6497 | 1959 | 129999 | 773 | 717 | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 22 | **7282** | 5550 | 242999 | 3934 | 1162 | 1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **31** | 6489 | **9614** | **325999** | **4249** | **1938** | 5 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED | 0 |
<!-- benchmark-table:ofd-text-extraction:end -->

> - 单位为字符数（chars）
> - 本轮使用 PyMuPDF 1.26.7 与 NumPy 2.3.5；表格数值为本轮测试结果
> - `FAILED` 表示暂无有效结果；`1000-pages` 的字符数由 CI 对完整文档提取后更新，不使用像素比较的前 3 页采样。

### 与数科版式输出对比

以数科版式阅读器导出的 `http://github.com/zc310/ofd-fixtures/tree/main/testdata/suwell` 为基准，对比转换效果。

**全页像素相似度**（96 DPI，1 - 平均归一化色差，100% 为完全相同；白底可能稀释内容差异）：

<!-- benchmark-table:ofd-pixel-similarity:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     99.6256% |     99.6994% |     99.9274% |       99.4696% |     98.5522% | **99.5107%** |        1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **99.6276%** | **99.7132%** | **99.9333%** |       99.5904% | **98.5589%** |     99.5084% |        4 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     99.6143% |     98.8871% |     99.4565% |       99.5158% |     98.4776% |     97.4610% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     99.6254% |     99.7121% |     99.2703% |   **99.7592%** |     98.4226% |     99.3930% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |     99.0101% |     97.5476% |     96.3040% |       97.5646% |     95.8150% |     94.3882% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)         |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
<!-- benchmark-table:ofd-pixel-similarity:end -->

**SSIM 结构相似度**（96 DPI）：原尺寸 RGB 三通道分别计算 7×7 均匀窗口 SSIM，使用样本协方差、`K1=0.01`、`K2=0.03`、`data_range=255`；对有效窗口及通道取平均，负分截为 0 后乘 100%，再对页面等权平均。不缩放、不平移，图片至少为 7×7 像素。白底仍可能抬高 SSIM，应结合内容相似度及前景 F1 阅读。新增指标，尚未统一重测的单元格记为 `FAILED`，不将旧像素分数当作 SSIM。

<!-- benchmark-table:ofd-ssim:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     98.4147% |     96.4019% | **99.9215%** |       98.9348% |     94.6114% | **98.2950%** |        2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               |     98.4451% | **96.5059%** |     99.8261% |       99.3847% | **94.6349%** |     98.2859% |        2 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            | **98.5058%** |     91.9001% |     97.6073% |       99.2554% |     94.1465% |     92.1541% |        1 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     98.4593% |     96.4976% |     96.4117% |   **99.7294%** |     94.1317% |     97.7588% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |     96.6270% |     73.1689% |     89.2050% |       90.1236% |     73.7348% |     79.3245% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)         |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
<!-- benchmark-table:ofd-ssim:end -->

**内容区域像素相似度**（96 DPI）：RGB 任一通道低于 250 视为非白内容。参考内容处的颜色误差与参考内容外的额外输出误差相加，仅除以参考非白像素数；分数为 `max(0, 1 - 归一化误差) × 100%`。不扩边、不裁剪，不允许输出扩大掩码分母稀释误差。双方空白页不参与内容分数平均，全空白文档无内容分数（记 `FAILED`）。此指标有方向性，始终以数科输出为参考；与旧并集扩边分数不可混用。

<!-- benchmark-table:ofd-content-similarity:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     67.0756% |     96.5414% |     99.8775% |       99.3933% |     80.5243% | **99.4160%** |        1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **67.2914%** | **96.7361%** | **99.8821%** |       99.5318% | **80.6387%** |     99.4131% |        4 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     66.0797% |     83.1038% |     97.8565% |       99.4459% |     79.6476% |     96.9594% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     67.0568% |     96.6954% |     98.7733% |   **99.7238%** |     79.4245% |     99.2765% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |     12.9386% |     62.6689% |     91.9556% |       97.2061% |     43.5136% |     93.3086% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)         |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |       FAILED |        0 |
<!-- benchmark-table:ofd-content-similarity:end -->

**前景覆盖 F1**：独立衡量形状覆盖，允许约 0.265 mm 的邻域距离（96 DPI 时为 1 像素），兼顾漏画召回率与多画精确率，不替代颜色误差。双方空白页不参与平均。

<!-- benchmark-table:ofd-foreground-f1:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |      zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | ------------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           | **86.4575%** |     98.2966% | **99.9999%** |       99.9795% |     98.0859% | **100.0000%** |        3 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               |     85.4085% |     98.3852% |     99.9993% |       99.9972% | **98.0981%** | **100.0000%** |        1 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     82.6337% |     92.0558% |     99.9050% |       99.9997% |     97.5021% |      65.3361% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     84.5922% | **98.3994%** |     99.7659% |  **100.0000%** |     98.0404% |      99.9994% |        2 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |      6.0813% |      4.8266% |     92.9024% |       99.2122% |     11.4722% |      20.4144% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |        FAILED |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)         |       FAILED |       FAILED |       FAILED |         FAILED |       FAILED |        FAILED |        0 |
<!-- benchmark-table:ofd-foreground-f1:end -->

> 页面显示尺寸相差超过 0.5 pt 时判失败；像素尺寸仅允许 1 像素舍入差异，差异部分用白色补齐。MuPDF 渲染警告或错误判为 `FAILED`，不对不完整渲染给分。
>
> `1000-pages` 因内容重复，全页像素相似度、SSIM、内容区域像素相似度及前景 F1 仅比较前 3 页，仍校验总页数一致。转换、输出大小及文本比较仍针对完整文档。

**文件大小对比**（转换后 PDF 大小 / 数科参考 PDF 大小）：

<!-- benchmark-table:ofd-size-ratio:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd |
|---|---:|---:|---:|---:|---:|---:|
| 数科版式阅读器 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| [go-zc310-ofd](https://github.com/zc310/ofd) | 2.84 | 0.10 | 1.12 | **0.15** | 1.39 | 0.92 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 1.39 | **0.06** | 1.11 | 0.18 | **0.83** | 0.91 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 23.19 | 0.29 | 1.35 | 17.26 | 7.54 | 1.21 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 3289.73 | 21.44 | 1.40 | 1.05 | 371.25 | 13.37 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **0.47** | 0.22 | **0.16** | 4.83 | 1.04 | **0.35** |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | FAILED | FAILED | FAILED | FAILED | FAILED | FAILED |
<!-- benchmark-table:ofd-size-ratio:end -->

> - 仿色、抗锯齿等渲染差异会影响像素相似度
> - 若参考页有可见内容而输出页几乎全白，像素对比会标记为 `FAILED`，避免大面积白底虚高
> - intro 的像素对比跳过 14～19 页（数科导出的参考 PDF 这几页背景图丢失，不计入对比）
> - 各转换器失败情况以结果表为准；ofd2img、python-ofd2pdf 已移出评测
> - 复现命令：`python3 tools/compare_pdf.py 96 <file>`

**文本相似度**（与数科参考 PDF 提取文本的 4-gram Jaccard 相似度，100% 为文本完全一致；`0.0000%` 表示无文本或提取失败）：

参考文本长度（fitz 1.26.7 口径）：`hello=22` · `ano=7091` · `intro=5543` · `1000-pages=263999` · `999=3934` · `zsbk=1150`

<!-- benchmark-table:ofd-text-similarity:start -->

| 转换器                                                                 |     hello.ofd |       ano.ofd |    intro.ofd | 1000-pages.ofd |       999.ofd |      zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | ------------: | ------------: | -----------: | -------------: | ------------: | ------------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           | **100.0000%** |      99.0642% | **99.7108%** |  **100.0000%** | **100.0000%** |      98.8550% |        3 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **100.0000%** | **100.0000%** |     99.5998% |  **100.0000%** |      95.8466% | **100.0000%** |        2 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |      26.3158% |      18.0425% |      3.6655% |        3.9886% |      39.6495% |       0.0000% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           | **100.0000%** |      72.6644% |     38.2801% |  **100.0000%** | **100.0000%** |      93.4673% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |      10.8108% |      97.3262% |      5.8607% |       83.3078% |      41.2362% |       4.8555% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |        FAILED |        FAILED |       FAILED |         FAILED |        FAILED |        FAILED |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)         |        FAILED |        FAILED |       FAILED |         FAILED |        FAILED |        FAILED |        0 |
<!-- benchmark-table:ofd-text-similarity:end -->

> - 复现命令：`python3 tools/compare_text.py <file>`

## 使用方法

```bash
# 编译
go build -o bin/ofd-benchmark .
go build -o bin/ofdgo-convert ./cmd/ofdgo-convert
go build -o bin/zc310-convert ./cmd/zc310-convert
cargo build --release --locked --manifest-path rust/ofdbox-folio-convert/Cargo.toml --target-dir rust/target
cp rust/target/release/ofdbox-folio-convert bin/ofdbox-folio-convert

# 安装质量比较脚本的 Python 依赖
python -m pip install --only-binary=:all: --require-hashes -r python/requirements.txt

# 编译 Java 转换器（需要先下载依赖，见 java/README.md）
cd java && javac -cp "$(ls lib/*.jar | tr '\n' ':')" Ofd2Pdf.java && cd ..

# 安装 Node.js 依赖
cd node && npm ci && cd ..

# 编译 .NET ofdrwnet 转换器（需先 git clone https://github.com/sdhzth/ofdrwnet.git ofdrwnet）
dotnet publish dotnet/sdhzth-ofdrwnet-pdf/OfdrwNetPdf.csproj -c Release -o bin/sdhzth-ofdrwnet-pdf

# 构建 ofdmanager CLI（Rust；取默认分支最新）
cargo install --git https://github.com/feuvan/ofdmanager --locked --bin ofd-cli --root /tmp/ofdmanager-install ofdmanager-cli
cp /tmp/ofdmanager-install/bin/ofd-cli bin/feuvan-ofdmanager-cli

# 运行测试（默认测试所有转换器）
./bin/ofd-benchmark <file.ofd>

# 只测试某个转换器
./bin/ofd-benchmark <file.ofd> ofdgo
./bin/ofd-benchmark <file.ofd> zc310
./bin/ofd-benchmark <file.ofd> ofdbox-folio
./bin/ofd-benchmark <file.ofd> java
./bin/ofd-benchmark <file.ofd> node
./bin/ofd-benchmark <file.ofd> ofdrwnet
./bin/ofd-benchmark <file.ofd> ofdmanager
```

转换后的 PDF 文件保存在 `/tmp/ofd-benchmark/output/` 目录，命名格式：`{原文件名}_{转换器}.pdf`

转换器名称：

- `go-ofdgo`
- `go-zc310`
- `rust-ofdbox-folio`
- `java-ofdrw`
- `node-ofd2pdf`
- `dotnet-sdhzth-ofdrwnet`
- `rust-feuvan-ofdmanager`

## 项目结构

```
ofd-benchmark/
├── bin/
│   ├── ofd-benchmark       # 主程序
│   ├── ofdgo-convert       # Go 转换器
│   ├── zc310-convert       # Go 转换器
│   └── output/             # 转换后的 PDF 文件
├── python/
│   ├── ofd2pdf.py          # 旧独立脚本，仅供参考，不参与评测
│   └── ofd2pdf_ofd2pdf.py  # 旧独立脚本，仅供参考，不参与评测
├── java/
│   ├── Ofd2Pdf.java        # Java 转换器（ofdrw）
│   ├── ofd2pdf_java.sh     # Java 启动脚本
│   ├── lib/                # JAR 依赖
│   └── README.md           # 依赖下载说明
├── node/
│   ├── ofd2pdf.mjs         # Node.js 转换器（@miconvert/ofd-to-pdf）
│   ├── ofd2pdf_node.sh     # Node.js 启动脚本
│   └── package.json
├── dotnet/
│   └── sdhzth-ofdrwnet-pdf/ # .NET NetOfd OFD→PDF 转换器
├── cmd/
│   ├── ofdgo-convert/
│   └── zc310-convert/
├── main.go
├── go.mod
└── README.md
```
