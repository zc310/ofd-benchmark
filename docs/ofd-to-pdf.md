# OFD → PDF 对比测试

> [OFD 库汇总](ofd-libraries.md)：各 OFD 库能力 / 许可证对比表
>
> [PDF → OFD 对比测试](pdf-to-ofd.md)：反方向 PDF→OFD 转换对比

## 测试库

| 库 | 版本 | 说明 |
|---|---|---|
| [go-zc310-ofd](https://github.com/zc310/ofd) | v0.3.3-0.20261231123355-bc0294e5bdf7 | `converter.PDF`，150 DPI |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | v1.8.1 | `ofdgo.RenderToMultiPagePDF`，150 DPI |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 7845f1a5ed49069e84467f7d6da78a164bf71aed | 原生 CPU 渲染，fontconfig 定位字体（无 DPI 参数） |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.5.5 | `PDFExporterPDFBox`（无 DPI 参数） |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 0.2.3 | `@miconvert/ofd-to-pdf`，`dpi: 150` |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | b671be84c925ad708009ca76f5d48885132bbc8d | `ConvertHelper.ToPdf`（无 DPI 参数，PDF 体积偏大） |

## 测试环境

<!-- benchmark-environment:start -->

- 系统：Ubuntu 24.04.5 LTS (x86_64)
- CPU：Intel(R) Xeon(R) Platinum 8370C CPU @ 2.80GHz（4 逻辑核心）
- 内存：15.6 GiB
<!-- benchmark-environment:end -->
- 系统已安装 `apt-get install fonts-wqy-zenhei fonts-noto-cjk`
- 测试前运行 `bash tools/install-fonts.sh`，下载 `doc-foundertype.zip`、`doc-zhongyi-etc.zip`、`latin-fonts.zip` 并安装到用户目录 `~/.local/share/fonts/hanzi-fonts/`，随后刷新字体缓存。字体下载链接与依赖安装命令见 [README：快速开始](../README.md#快速开始)；GitHub Actions 已加入此准备步骤。
- 栅格化 DPI：`go-zc310-ofd`（`converter.DPI(150)`）、`go-xiaoqidun-ofdgo`（`WithDPI(150)`）、`node-ofd-to-pdf`（`dpi: 150`）统一为 150 DPI；`rust-ofdbox-folio`、`java-ofdrw`、`dotnet-sdhzth-ofdrwnet` 的 PDF 导出无 DPI 参数（矢量/内嵌资源）。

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

图表按库累加全部文件的耗时、CPU 总时间和输出大小；耗时为单次测量，多页文件可能主导总耗时。

<!-- benchmark-charts:ofd:start -->

![OFD → PDF 各库总耗时、CPU 总时间及输出总大小](charts/ofd-to-pdf-combined.svg)

每项仅在全部文件有有效结果时显示；缺失项标为“无完整结果”。时间列中深色为总耗时（墙钟），浅色为 CPU 总时间，二者共用秒刻度；CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程，包含启动和包装脚本开销，多核并行时可超过墙钟时间。大小按表格中的取整数值累加，MB 为 100 万字节。文件较小不一定表示质量更好，请结合还原度等结果查看。
<!-- benchmark-charts:ofd:end -->

<!-- benchmark-table:ofd-speed:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 17ms | 43ms | 355ms | 104ms | 34ms | 88ms | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **12ms** | **26ms** | **135ms** | **47ms** | **25ms** | **72ms** | 6 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 146ms | 179ms | 581ms | 6.58s | 422ms | 357ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 1.39s | 2.11s | 4.02s | 4.42s | 3.03s | 2.97s | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 333ms | 884ms | 2.19s | 13.80s | 626ms | 1.37s | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 342ms | 289ms | 1.10s | 2.26s | 649ms | 833ms | 0 |
<!-- benchmark-table:ofd-speed:end -->

### CPU 总时间

CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程；包含启动和包装脚本开销。多核并行时可超过墙钟时间。历史数据未采集此指标，FAILED 表示尚未采集或转换失败，需重新运行基准。

<!-- benchmark-table:ofd-cpu:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 21ms | 51ms | 430ms | 126ms | 46ms | 107ms | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **14ms** | **37ms** | **353ms** | **123ms** | **40ms** | **87ms** | 6 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 146ms | 179ms | 580ms | 6.58s | 422ms | 357ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 3.37s | 5.53s | 11.40s | 13.41s | 7.50s | 8.27s | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 585ms | 1.84s | 3.68s | 20.36s | 1.25s | 2.49s | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 355ms | 361ms | 1.33s | 2.84s | 659ms | 861ms | 0 |
<!-- benchmark-table:ofd-cpu:end -->

### 进程树内存峰值

Linux 下每 10ms 采样转换进程及其存活子孙进程的 RSS（驻留物理内存）之和，取采样峰值，包含包装脚本和运行时；MB 为 100 万字节。共享内存会重复计数，不等于实际独占物理内存；短于采样间隔的峰值、采样期间退出或脱离进程树的进程可能遗漏，读取受限也可能低估。采样带来少量额外开销。历史数据或未采到有效 RSS 显示为 FAILED，需重新运行基准。

<!-- benchmark-table:ofd-memory:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 25.60MB | 34.44MB | 117.74MB | **29.85MB** | **31.05MB** | 46.27MB | 2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **0.09MB** | **29.49MB** | **69.56MB** | 34.19MB | 34.58MB | **38.28MB** | 4 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 36.07MB | 35.60MB | 70.49MB | 239.18MB | 71.91MB | 45.86MB | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 366.78MB | 544.63MB | 699.24MB | 564.34MB | 1181.40MB | 728.20MB | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | 96.05MB | 149.61MB | 271.01MB | 1054.57MB | 133.08MB | 190.18MB | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 91.23MB | 76.54MB | 192.63MB | 100.48MB | 137.00MB | 179.19MB | 0 |
<!-- benchmark-table:ofd-memory:end -->

> - `java-ofdrw`: `org.ofdrw:ofdrw-converter:2.5.5`
> - `node-ofd2pdf`: `npm install @miconvert/ofd-to-pdf`，优先使用 CJS 入口，失败后回退 ESM 入口
> - `rust-ofdbox-folio`: 跟踪 GitHub 默认分支 `main` 最新代码（不固定 commit）；CI 每次构建取最新代码并把当次实际 commit 记入 `docs/benchmark-results.yaml` 与上方版本表；字体由 `fc-match` 按系统 fontconfig 配置解析，不依赖特定用户目录
>
> 各转换器的成功或失败情况以本轮结果表为准。

### PDF 文件大小

<!-- benchmark-table:ofd-pdf-size:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 2.18KB | 86.95KB | 7.50MB | 285.64KB | **60.88KB** | 1.41MB | 1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 3.37KB | **49.66KB** | 7.28MB | **250.97KB** | 74.75KB | 1.29MB | 2 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 81.64KB | 258.43KB | 9.03MB | 32.78MB | 602.89KB | 1.90MB | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 11.31MB | 18.93MB | 10.61MB | 2.00MB | 28.96MB | 21.44MB | 0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **1.64KB** | 196.51KB | **1.08MB** | 9.18MB | 82.92KB | **559.27KB** | 3 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 3.68MB | 193.49KB | 9.95MB | 1.94MB | 6.43MB | 7.81MB | 0 |
<!-- benchmark-table:ofd-pdf-size:end -->

### 提取文本字符数

<!-- benchmark-table:ofd-text-extraction:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 22 | 7234 | 5544 | 242999 | 3934 | 1162 | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 22 | 7091 | 5542 | 242999 | 3947 | 1150 | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 8 | 6497 | 1959 | 129999 | 773 | 717 | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 22 | **7282** | 5550 | 242999 | 3934 | 1162 | 1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **31** | 6489 | **9614** | **325999** | **4249** | **1938** | 5 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 26 | 6582 | 5545 | 242999 | 4151 | 1157 | 0 |
<!-- benchmark-table:ofd-text-extraction:end -->

> - 单位为字符数（chars）
> - 本轮使用 PyMuPDF 1.26.7 与 NumPy 2.3.5；表格数值为本轮测试结果
> - `FAILED` 表示暂无有效结果；`1000-pages` 的字符数由 CI 对完整文档提取后更新，不使用像素比较的前 3 页采样。

### 与数科版式输出对比

以数科版式阅读器导出的 `http://github.com/zc310/ofd-fixtures/tree/main/testdata/suwell` 为基准，对比转换效果。

**全页像素相似度**（96 DPI，1 - 平均归一化色差，100% 为完全相同；白底可能稀释内容差异）：

<!-- benchmark-table:ofd-pixel-similarity:start -->

| 转换器                                                                 |    hello.ofd |     ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | ----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     99.3837% | **99.891%** |     99.9274% |       99.4696% | **99.5218%** | **99.7192%** |        3 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **99.6297%** |    99.7046% | **99.9373%** |   **99.8069%** |     98.5517% |     99.5312% |        3 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     99.6143% |    98.8871% |     99.4565% |       99.5158% |     98.4776% |      97.461% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     99.6254% |    99.7121% |     99.2728% |       99.7592% |     98.4144% |     99.3943% |        0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |     99.0101% |    97.5476% |      96.304% |       97.5646% |      95.815% |     94.3882% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |     99.3881% |    99.5963% |     99.3846% |        99.401% |     98.3576% |     98.2587% |        0 |
<!-- benchmark-table:ofd-pixel-similarity:end -->

**SSIM 结构相似度**（96 DPI）：原尺寸 RGB 三通道分别计算 7×7 均匀窗口 SSIM，使用样本协方差、`K1=0.01`、`K2=0.03`、`data_range=255`；对有效窗口及通道取平均，负分截为 0 后乘 100%，再对页面等权平均。不缩放、不平移，图片至少为 7×7 像素。白底仍可能抬高 SSIM，应结合内容相似度及前景 F1 阅读。新增指标，尚未统一重测的单元格记为 `FAILED`，不将旧像素分数当作 SSIM。

<!-- benchmark-table:ofd-ssim:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     98.1267% | **99.7252%** | **99.9215%** |       98.9348% | **98.6948%** | **99.0126%** |        4 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               |     98.4457% |     96.4102% |     99.8393% |       99.6023% |     94.6081% |     98.6547% |        0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            | **98.5058%** |     91.9001% |     97.6073% |       99.2554% |     94.1465% |     92.1541% |        1 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     98.4593% |     96.4976% |      96.401% |   **99.7294%** |     94.0739% |     97.7405% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |      96.627% |     73.1689% |      89.205% |       90.1236% |     73.7348% |     79.3245% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |     97.9761% |     94.0831% |     97.2152% |       98.6614% |     94.5789% |     91.6375% |        0 |
<!-- benchmark-table:ofd-ssim:end -->

**内容区域像素相似度**（96 DPI）：RGB 任一通道低于 250 视为非白内容。参考内容处的颜色误差与参考内容外的额外输出误差相加，仅除以参考非白像素数；分数为 `max(0, 1 - 归一化误差) × 100%`。不扩边、不裁剪，不允许输出扩大掩码分母稀释误差。双方空白页不参与内容分数平均，全空白文档无内容分数（记 `FAILED`）。此指标有方向性，始终以数科输出为参考；与旧并集扩边分数不可混用。

<!-- benchmark-table:ofd-content-similarity:start -->

| 转换器                                                                 |    hello.ofd |      ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd |     zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -----------: | -----------: | -------------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     45.7959% | **98.3891%** |     99.8775% |       99.3933% | **93.4332%** | **99.6653%** |        3 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **67.4327%** |     96.6491% | **99.8973%** |   **99.7803%** |     80.5202% |     99.4403% |        3 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     66.0797% |     83.1038% |     97.8565% |       99.4459% |     79.6476% |     96.9594% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     67.0568% |     96.6954% |     98.7853% |       99.7238% |     79.3482% |      99.278% |        0 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |     12.9386% |     62.6689% |     91.9556% |       97.2061% |     43.5136% |     93.3086% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |     46.1887% |     95.5282% |     98.0531% |       99.3137% |     78.8958% |     97.9242% |        0 |
<!-- benchmark-table:ofd-content-similarity:end -->

**前景覆盖 F1**：独立衡量形状覆盖，允许约 0.265 mm 的邻域距离（96 DPI 时为 1 像素），兼顾漏画召回率与多画精确率，不替代颜色误差。双方空白页不参与平均。

<!-- benchmark-table:ofd-foreground-f1:start -->

| 转换器                                                                 |    hello.ofd |  ano.ofd |    intro.ofd | 1000-pages.ofd |      999.ofd | zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | -----------: | -------: | -----------: | -------------: | -----------: | -------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |     70.4872% | **100%** | **99.9999%** |       99.9795% | **99.8174%** | **100%** |        4 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               | **85.4085%** | 98.3093% |     99.9993% |       99.9972% |     98.0859% | **100%** |        1 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |     82.6337% | 92.0558% |      99.905% |       99.9997% |     97.5021% | 65.3361% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |     84.5922% | 98.3994% |     99.7586% |       **100%** |     97.9947% | 99.9994% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |      6.0813% |  4.8266% |     92.9024% |       99.2122% |     11.4722% | 20.4144% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |     66.6495% | 58.0085% |     99.9552% |       99.9997% |     98.9676% | **100%** |        0 |
<!-- benchmark-table:ofd-foreground-f1:end -->

> 页面显示尺寸相差超过 0.5 pt 时判失败；像素尺寸仅允许 1 像素舍入差异，差异部分用白色补齐。MuPDF 渲染警告或错误判为 `FAILED`，不对不完整渲染给分。
>
> `1000-pages` 因内容重复，全页像素相似度、SSIM、内容区域像素相似度及前景 F1 仅比较前 3 页，仍校验总页数一致。转换、输出大小及文本比较仍针对完整文档。

**文件大小对比**（转换后 PDF 大小 / 数科参考 PDF 大小）：

<!-- benchmark-table:ofd-size-ratio:start -->

| 转换器 | hello.ofd | ano.ofd | intro.ofd | 1000-pages.ofd | 999.ofd | zsbk.ofd |
|---|---:|---:|---:|---:|---:|---:|
| 数科版式阅读器 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| [go-zc310-ofd](https://github.com/zc310/ofd) | 0.62 | 0.10 | 1.12 | 0.15 | **0.76** | 0.89 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 0.96 | **0.05** | 1.09 | **0.13** | 0.94 | 0.82 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 23.19 | 0.29 | 1.35 | 17.26 | 7.54 | 1.21 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 3289.73 | 21.44 | 1.58 | 1.05 | 370.95 | 13.63 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) | **0.47** | 0.22 | **0.16** | 4.83 | 1.04 | **0.35** |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 1069.78 | 0.21 | 1.48 | 1.02 | 82.33 | 4.97 |
<!-- benchmark-table:ofd-size-ratio:end -->

> - 仿色、抗锯齿等渲染差异会影响像素相似度
> - 若参考页有可见内容而输出页几乎全白，像素对比会标记为 `FAILED`，避免大面积白底虚高
> - intro 的像素对比跳过 14～19 页（数科导出的参考 PDF 这几页背景图丢失，不计入对比）
> - 各转换器失败情况以结果表为准；ofd2img、python-ofd2pdf 已移出评测，`rust-feuvan-ofdmanager` 因 PDF 转换耗时过长仅保留原生 PNG 评测
> - 复现命令：`python3 tools/compare_pdf.py 96 <file>`

**文本相似度**（与数科参考 PDF 提取文本的 4-gram Jaccard 相似度，100% 为文本完全一致；`0%` 表示无文本或提取失败）：

参考文本长度（fitz 1.26.7 口径）：`hello=22` · `ano=7091` · `intro=5543` · `1000-pages=263999` · `999=3934` · `zsbk=1150`

<!-- benchmark-table:ofd-text-similarity:start -->

| 转换器                                                                 | hello.ofd |  ano.ofd |    intro.ofd | 1000-pages.ofd |  999.ofd | zsbk.ofd | 胜出次数 |
| ---------------------------------------------------------------------- | --------: | -------: | -----------: | -------------: | -------: | -------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                           |  **100%** | **100%** | **99.7108%** |       **100%** | **100%** |  98.855% |        4 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)               |  **100%** | **100%** | **99.7108%** |       **100%** | 98.5714% | **100%** |        1 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)            |  26.3158% | 18.0425% |      3.6655% |        3.9886% | 39.6495% |       0% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                           |  **100%** | 72.6644% |     38.2801% |       **100%** | **100%** | 93.4673% |        1 |
| [node-ofd-to-pdf](https://www.npmjs.com/package/@miconvert/ofd-to-pdf) |  10.8108% | 97.3262% |      5.8607% |       83.3078% | 41.2362% |  4.8555% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)           |  41.3793% |  70.771% |     99.0027% |       **100%** | 85.7732% | 95.8647% |        0 |
<!-- benchmark-table:ofd-text-similarity:end -->

> - 复现命令：`python3 tools/compare_text.py <file>`

## 使用方法

```bash
# 编译
export BENCHMARK_BUILD_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
export GOWORK=off
mkdir -p "$BENCHMARK_BUILD_DIR/bin" "$BENCHMARK_BUILD_DIR/java"
go build -o "$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" .
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-convert" ./cmd/ofdgo-convert
go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-convert" ./cmd/zc310-convert
cargo build --release --manifest-path rust/ofdbox-folio-convert/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/ofdbox-folio-convert" "$BENCHMARK_BUILD_DIR/bin/"

# 安装质量比较脚本的 Python 依赖
python -m pip install --only-binary=:all: --require-hashes -r python/requirements.txt

# 编译 Java 转换器（需要先下载依赖，见 java/README.md）
CP=$(find java/lib -name '*.jar' ! -name 'jaxen.jar' ! -name 'pdfbox-sandbox.jar' ! -name 'sqlite.jar' -printf '%p:')
javac -d "$BENCHMARK_BUILD_DIR/java" -cp "$CP" java/Ofd2Pdf.java

# 安装 Node.js 依赖
cd node && npm ci && cd ..

# 编译 .NET ofdrwnet 转换器（需先 git clone https://github.com/sdhzth/ofdrwnet.git dotnet/sdhzth-ofdrwnet）
dotnet publish dotnet/sdhzth-ofdrwnet-pdf/OfdrwNetPdf.csproj -c Release --artifacts-path "$BENCHMARK_BUILD_DIR/dotnet" -o "$BENCHMARK_BUILD_DIR/bin/sdhzth-ofdrwnet-pdf"

# 运行测试（默认测试所有转换器）
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd>

# 只测试某个转换器
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> ofdgo
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> zc310
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> ofdbox-folio
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> java
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> node
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" <file.ofd> ofdrwnet
```

转换后的 PDF 文件保存在 `/tmp/ofd-benchmark/output/` 目录，命名格式：`{原文件名}_{转换器}.pdf`

转换器名称：

- `go-ofdgo`
- `go-zc310`
- `rust-ofdbox-folio`
- `java-ofdrw`
- `node-ofd2pdf`
- `dotnet-sdhzth-ofdrwnet`

## 项目结构

```
ofd-benchmark/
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
