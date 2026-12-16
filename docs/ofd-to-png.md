# OFD → PNG 基准测试（200 DPI）

仅对比可原生指定 **200 DPI** 的 OFD→PNG 渲染，不使用 PDF 中转，不放大低分辨率图片。参考图为数科版式阅读器从 OFD **直接导出的 200 DPI PNG**，位于 `testdata/suwell/<name>/<name>_<页码>.png`。

当前样本：`999`（5 页）、`intro`（42 页）、`zsbk`（2 页）。测试全部页面，包含 `intro` 第 14～19 页；不继承 PDF 评测的缺背景页排除规则。

## 转换器

| 转换器 | 版本 | 路径 |
|---|---|---|
| [go-zc310-ofd](https://github.com/zc310/ofd) | v0.3.1-0.20261216023341-ab2c54e860d6 | `converter.Image`，PNG / 200 DPI / 白底 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | v1.4.3-0.20261215233020-15a132aa4877 | `ofdgo.Convert`（`FormatPNG` / `PageOutput`），200 DPI |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | v0.5.0 | 原生 `PagePNG(index, 200)`（200 DPI） |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | f6abea8a97d5227696ee678787968a44255c01ec | 原生 CPU 渲染，200 DPI |
| [rust-sOFD](https://github.com/emfox/sOFD) | c11e26729e1ebae0f99a965cb5a0db00403cb5f4 | 原生 CLI `convert --format png --dpi 200` |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.5.4 | 原生 AWT `ImageMaker(reader, 200.0 / 25.4)`（200 DPI） |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 1575cbb3e250334c4e16f12122af2db8ac1d8854 | 自建 CLI（`rust/feuvan-ofdmanager-png`，基于 ofdmanager-core）一次解析逐页渲染，200 DPI，mask 上限 8 GiB |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | af6d562a649df85487e91b88375894a6049ad4de | `rofd-render` Cairo 原生渲染，200 DPI / 白底 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | cf351954e998ac4e8c0f9ba037437fdbaeab1e5f | `OfdImageMaker` Skia 原生渲染，200 DPI / 白底 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 6b838f96f6f3271d347fbf60d0e3ef89b0eb9a36 | `ofd-core::render_page_png`，200 DPI |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 0.3.1 | 原生 Canvas CLI `--format png --dpi 200` |

选择键为 `zc310`、`ofdgo`、`ofdrw-rs`、`ofdbox-folio`、`sofd`、`java`、`ofdmanager`、`linuxdeepin-rofd`、`sdhzth-ofdrwnet`、`vofdreader`、`ofdrw-viewer`，不指定时全部运行。

`rust-feuvan-ofdmanager` 使用项目自建 CLI（`rust/feuvan-ofdmanager-png`，基于 ofdmanager-core）：一次解析文档后逐页渲染，重复解析/字体加载不计入耗时；多文档 OFD 会明确拒绝，不静默只测第一个文档。原生 Java `ImageMaker` 的构造参数是**像素/毫米，不是 DPI**。

`rust-feuvan-ofdmanager`、`dotnet-sdhzth-ofdrwnet` 与 `rust-ofdbox-folio` 不固定源码 commit：CI 每次构建取各自 GitHub 默认分支最新代码，并把当次实际 commit 记录到 `docs/benchmark-results.yaml` 与上方版本表（因此这三个版本号会随每次运行更新）。

sOFD 与现有 PDF 包装器保持一致：仅在返回码 1 且 stderr 完整匹配缺字警告时，保留完整 PNG 继续质量比较，让缺字反映在画质得分中；其他非零退出、缺页及损坏文件仍记失败。

linuxdeepin-rofd 使用系统字体以及 `Noto Sans CJK SC`、`Noto Sans Mono` 回退字体，逐页输出上游渲染诊断；上游签章绘制可能静默跳过无法解码的印章，因此仍须结合图片质量判断。

Python `ofd2img 0.1.2` 与 Python easyofd 的图片接口均先转 PDF，再固定以 144 DPI 渲染，故不参加本项评测；Node `@miconvert/ofd-to-pdf` 当前发布包仅有 PDF 输出接口，也不参与 PNG 比较。

## 评测规则

- 耗时包含进程启动、解析、渲染、PNG 编码及写盘；不含后续质量比较。毫秒/页为总耗时除以完整输出页数。PNG 总大小是所有页面文件的字节数之和，受各库默认无损压缩策略影响。
- 输出页数、连续页码必须与参考一致；图片尺寸只允许 1 像素的栅格取整差异，统一在右侧/底部补白，不缩放、不裁切、不平移。
- 比较时透明度统一合成白底并转 RGB。参考图的 DPI 元数据若存在，须在 200±1 范围内（数科导出的约 200.03 属正常取整）。
- **SSIM 结构相似度**：原尺寸 RGB 三通道分别计算 7×7 均匀窗口 SSIM（样本协方差，`K1=0.01`、`K2=0.03`、`data_range=255`），对有效窗口及通道取平均，负分截为 0 后乘 100%。各页等权平均，不缩放、不平移。SSIM 仍可能被大面积白底抬高，应结合内容相似度与前景 F1 阅读。
- **内容相似度**：沿用 PDF 评测的参考前景归一化色差，计入丢失内容和额外墨迹的误差，以参考非白像素数归一化。
- **前景 F1**：允许约 0.265 mm 的物理位置误差，在 200 DPI 对应 2 像素；仅 F1 有容差，颜色比较不移动图像。
- **全页相似度**：`1 − 平均归一化 RGB 色差`。各页等权平均；全白页不抬高内容/F1 得分。丢失几乎全部前景、损坏 PNG、缺页或尺寸不符均记为 `FAILED`。
- 单次转换默认限时 15 分钟，可通过 `BENCHMARK_CONVERTER_TIMEOUT=30m` 调整；超时终止整个进程组并清理部分输出。重跑时清除该转换器旧输出，质量得分重置，避免沿用旧结果。

## 原生 PNG 结果（11 个转换器）

表格由 `docs/benchmark-results.yaml` 生成，勿直接编辑。`FAILED` 表示尚无本轮有效测量或转换/比较失败；首次正式结果由 CI 统一环境测量，本地验证不覆盖已有 PDF 报告的运行环境。

### 图表概览

图表按库累加三个文件的耗时、CPU 总时间和输出大小；耗时为单次测量，较长的 `intro` 文件对总耗时影响较大。

<!-- benchmark-charts:png:start -->

![OFD → PNG 各库总耗时、CPU 总时间及输出总大小](charts/ofd-to-png-combined.svg)

每项仅在全部文件有有效结果时显示；缺失项标为“无完整结果”。时间列中深色为总耗时（墙钟），浅色为 CPU 总时间，二者共用秒刻度；CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程，包含启动和包装脚本开销，多核并行时可超过墙钟时间。大小按表格中的取整数值累加，MB 为 100 万字节。PNG 大小包含所有页面。文件较小不一定表示质量更好，请结合还原度等结果查看。
<!-- benchmark-charts:png:end -->

### 总耗时

<!-- benchmark-table:png-speed:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 198ms | 3.84s | 1.10s | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **62ms** | **1.43s** | **448ms** | 3 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 5.61s | 34.34s | 6.48s | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 435ms | 6.53s | 1.15s | 0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | 1.12s | 14.47s | 3.06s | 0 |
| [rust-sOFD](https://github.com/emfox/sOFD) | 252ms | 2.74s | 580ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 2.33s | 11.53s | 3.22s | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 410ms | 4.74s | 1.38s | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 1.09s | 11.49s | 2.98s | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 231ms | 4.84s | 717ms | 0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 1.65s | 18.27s | 3.27s | 0 |
<!-- benchmark-table:png-speed:end -->

### CPU 总时间

CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程；包含启动和包装脚本开销。多核并行时可超过墙钟时间。历史数据未采集此指标，FAILED 表示尚未采集或转换失败，需重新运行基准。

<!-- benchmark-table:png-cpu:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 209ms | 3.95s | 1.15s | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **170ms** | 5.48s | 1.38s | 1 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 5.61s | 34.40s | 6.49s | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 435ms | 6.58s | 1.20s | 0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | 1.12s | 14.46s | 3.06s | 0 |
| [rust-sOFD](https://github.com/emfox/sOFD) | 252ms | **2.74s** | **580ms** | 2 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 5.82s | 17.58s | 7.37s | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 410ms | 4.74s | 1.38s | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 1.37s | 12.52s | 3.17s | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 231ms | 4.84s | 717ms | 0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 2.17s | 20.54s | 3.87s | 0 |
<!-- benchmark-table:png-cpu:end -->

### 进程树内存峰值

Linux 下每 10ms 采样转换进程及其存活子孙进程的 RSS（驻留物理内存）之和，取采样峰值，包含包装脚本和运行时；MB 为 100 万字节。共享内存会重复计数，不等于实际独占物理内存；短于采样间隔的峰值、采样期间退出或脱离进程树的进程可能遗漏，读取受限也可能低估。采样带来少量额外开销。历史数据或未采到有效 RSS 显示为 FAILED，需重新运行基准。

<!-- benchmark-table:png-memory:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 98.91MB | 218.44MB | 290.33MB | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 52.38MB | 290.89MB | 192.70MB | 0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 70.62MB | 216.83MB | 149.39MB | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 116.59MB | 151.87MB | 218.48MB | 0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | 223.54MB | 190.16MB | 208.61MB | 0 |
| [rust-sOFD](https://github.com/emfox/sOFD) | 95.26MB | 104.02MB | 157.89MB | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 387.59MB | 666.36MB | 427.23MB | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 177.93MB | 209.62MB | 325.62MB | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 110.93MB | 233.91MB | 206.96MB | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **39.07MB** | **78.09MB** | **87.76MB** | 3 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 304.82MB | 485.47MB | 413.07MB | 0 |
<!-- benchmark-table:png-memory:end -->

### 平均每页耗时

<!-- benchmark-table:png-ms-per-page:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 39.60ms | 91.37ms | 549.40ms | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | **12.35ms** | **34.00ms** | **223.92ms** | 3 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 1122.16ms | 817.60ms | 3241.55ms | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 86.92ms | 155.43ms | 575.41ms | 0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | 224.43ms | 344.50ms | 1530.53ms | 0 |
| [rust-sOFD](https://github.com/emfox/sOFD) | 50.38ms | 65.29ms | 289.84ms | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | 465.86ms | 274.48ms | 1608.84ms | 0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 82.04ms | 112.92ms | 689.43ms | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 218.76ms | 273.46ms | 1491.72ms | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 46.20ms | 115.18ms | 358.44ms | 0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 329.74ms | 434.90ms | 1633.70ms | 0 |
<!-- benchmark-table:png-ms-per-page:end -->

### PNG 总大小

<!-- benchmark-table:png-size:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 870.50KB | 41.88MB | 7.05MB | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 897.05KB | 40.76MB | 7.29MB | 0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 972.55KB | 40.02MB | 7.35MB | 0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio) | 1.41MB | 43.16MB | **3.92MB** | 1 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd) | 1.85MB | 22.28MB | 7.33MB | 0 |
| [rust-sOFD](https://github.com/emfox/sOFD) | 2.40MB | 42.10MB | 9.13MB | 0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw) | **567.95KB** | 25.69MB | 6.99MB | 1 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager) | 2.39MB | 31.92MB | 8.95MB | 0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 1.48MB | **19.18MB** | 6.95MB | 1 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 3.79MB | 61.93MB | 11.31MB | 0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer) | 1.72MB | 42.76MB | 7.28MB | 0 |
<!-- benchmark-table:png-size:end -->

### SSIM 结构相似度

新增指标，尚未统一重测的单元格记为 `FAILED`；原有像素分数不改名、不混用。

<!-- benchmark-table:png-ssim:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     96.3495% | **98.6013%** | **92.7654%** |        2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           |     96.8240% |     98.5255% |     91.2218% |        0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     96.8824% |     97.1827% |     89.5420% |        0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)        |     96.7114% |     95.7257% |     84.3126% |        0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd)       |     96.8055% |     85.1589% |     90.9853% |        0 |
| [rust-sOFD](https://github.com/emfox/sOFD)                         |     91.4255% |     94.7092% |     90.0743% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                       |     95.3582% |     84.8875% |     90.8755% |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)     | **96.9060%** |       FAILED |     90.4407% |        1 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     95.5966% |     85.3323% |     87.4886% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     96.8837% |     97.6939% |     90.4022% |        0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer)         |     94.0946% |     97.9194% |     92.7002% |        0 |
<!-- benchmark-table:png-ssim:end -->

### 内容相似度

<!-- benchmark-table:png-content-similarity:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     66.4801% | **99.1225%** |     98.0299% |        1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           |     69.9419% |     98.9680% |     97.7870% |        0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     69.6528% |     98.3647% |     97.7372% |        0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)        |     68.8659% |     95.0080% |     95.5662% |        0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd)       | **70.2348%** |     94.7796% |     97.8967% |        1 |
| [rust-sOFD](https://github.com/emfox/sOFD)                         |     26.7512% |     96.0890% |     97.4508% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                       |     58.5568% |     93.9562% |     97.8780% |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)     |     69.7961% |       FAILED |     97.8081% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     62.0095% |     94.1656% |     97.1414% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     69.5759% |     98.5850% |     97.7854% |        0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer)         |     51.1456% |     98.7682% | **98.2930%** |        1 |
<!-- benchmark-table:png-content-similarity:end -->

### 前景 F1

<!-- benchmark-table:png-foreground-f1:start -->

| 转换器                                                             |       999.ofd |    intro.ofd |      zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | ------------: | -----------: | ------------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       | **100.0000%** |     99.9950% | **100.0000%** |        2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           | **100.0000%** | **99.9958%** | **100.0000%** |        1 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |      99.9964% |     99.6204% | **100.0000%** |        0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)        |      99.0750% |     99.6675% |      63.3698% |        0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd)       |      99.8192% |     99.9512% | **100.0000%** |        0 |
| [rust-sOFD](https://github.com/emfox/sOFD)                         |      95.9189% |     99.7055% |      99.9942% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                       |      99.7257% |     99.9047% | **100.0000%** |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)     | **100.0000%** |       FAILED | **100.0000%** |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       | **100.0000%** |     99.8825% | **100.0000%** |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **100.0000%** |     99.9907% | **100.0000%** |        0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer)         |      98.2587% |     99.9911% | **100.0000%** |        0 |
<!-- benchmark-table:png-foreground-f1:end -->

### 全页相似度

<!-- benchmark-table:png-pixel-similarity:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     98.8190% | **99.7056%** |     98.3500% |        1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           |     98.9267% |     99.6782% |     98.1465% |        0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     98.9199% |     99.3554% |     98.1046% |        0 |
| [rust-ofdbox-folio](https://github.com/ofdbox/ofdbox-folio)        |     98.8786% |     97.1462% |     96.2988% |        0 |
| [rust-linuxdeepin-rofd](https://github.com/linuxdeepin/rofd)       | **98.9322%** |     95.6102% |     98.2384% |        1 |
| [rust-sOFD](https://github.com/emfox/sOFD)                         |     97.4386% |     96.9713% |     97.8652% |        0 |
| [java-ofdrw](https://github.com/ofdrw/ofdrw)                       |     98.5471% |     95.4657% |     98.2234% |        0 |
| [rust-feuvan-ofdmanager](https://github.com/feuvan/ofdmanager)     |     98.9278% |       FAILED |     98.1643% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     98.6523% |     95.5819% |     97.6073% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     98.9189% |     99.4738% |     98.1451% |        0 |
| [node-ofdrw-viewer](https://github.com/ofdrw/ofdrw-viewer)         |     98.2019% |     99.5542% | **98.5699%** |        1 |
<!-- benchmark-table:png-pixel-similarity:end -->

## 运行

先准备项目字体环境及 `python/requirements.txt` 中的 Python 依赖（见 README）。linuxdeepin-rofd 需要 Cairo、FreeType、fontconfig 和 jbig2dec 开发库，例如 Ubuntu 安装 `libcairo2-dev libfreetype-dev libfontconfig1-dev libjbig2dec0-dev`。

```bash
export BENCHMARK_BUILD_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
mkdir -p "$BENCHMARK_BUILD_DIR/bin" "$BENCHMARK_BUILD_DIR/java"
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" ./cmd/ofd2png-benchmark
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-png" ./cmd/zc310-png
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-png" ./cmd/ofdgo-png
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs-png" ./cmd/ofdrw-rs-png
# Node.js 22+；按锁文件安装 ofdrw-viewer CLI。
npm --prefix node ci
# .NET 10；ofdrwnet 取 GitHub 默认分支最新代码（不固定 commit）。
git clone https://github.com/sdhzth/ofdrwnet.git dotnet/sdhzth-ofdrwnet
dotnet publish dotnet/sdhzth-ofdrwnet-png/OfdrwNetPng.csproj -c Release --artifacts-path "$BENCHMARK_BUILD_DIR/dotnet" -o "$BENCHMARK_BUILD_DIR/bin/sdhzth-ofdrwnet-png"
# Rust；固定 vofdreader 源码版本。
git clone https://github.com/btstream/vofdreader.git rust/btstream-vofdreader
git -C rust/btstream-vofdreader checkout 6b838f96f6f3271d347fbf60d0e3ef89b0eb9a36
cargo build --release --locked --manifest-path rust/btstream-vofdreader-png/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/btstream-vofdreader-png" "$BENCHMARK_BUILD_DIR/bin/"
# Rust；ofdbox-folio 取 GitHub 默认分支最新代码（不固定 commit）。
cargo build --release --manifest-path rust/ofdbox-folio-convert/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/ofdbox-folio-convert" "$BENCHMARK_BUILD_DIR/bin/"
cargo build --release --locked --manifest-path rust/linuxdeepin-rofd-png/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/linuxdeepin-rofd-png" "$BENCHMARK_BUILD_DIR/bin/"
# Java 依赖按 java/pom.xml 安装。排除本地历史损坏占位 JAR。
CP=$(find java/lib -name '*.jar' ! -name 'jaxen.jar' ! -name 'pdfbox-sandbox.jar' ! -name 'sqlite.jar' -printf '%p:')
javac -d "$BENCHMARK_BUILD_DIR/java" -cp "$CP" java/Ofd2Png.java

# Rust 1.93+；ofdmanager 取 GitHub 默认分支最新代码，构建自建 200 DPI PNG CLI。
cargo build --release --manifest-path rust/feuvan-ofdmanager-png/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/feuvan-ofdmanager-cli" "$BENCHMARK_BUILD_DIR/bin/"
# sOFD CLI、ofdrw-rs 原生库按 README 的现有构建说明准备。

# 全部 11 个原生转换器，固定 200 DPI。
for name in 999 intro zsbk; do
  "$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" "testdata/ofdrw/$name.ofd"
done
python3 tools/compare_png.py
GOWORK=off go run ./tools/gen-benchmarks
GOWORK=off go run ./tools/gen-benchmarks -check

# 单独选择转换器；质量比较选择键使用完整输出名称。
"$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" testdata/ofdrw/999.ofd sdhzth-ofdrwnet
python3 tools/compare_png.py 999 --converters dotnet-sdhzth-ofdrwnet
"$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" testdata/ofdrw/999.ofd vofdreader
python3 tools/compare_png.py 999 --converters rust-btstream-vofdreader
"$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" testdata/ofdrw/999.ofd ofdrw-viewer
python3 tools/compare_png.py 999 --converters node-ofdrw-viewer
```

输出保存为 `/tmp/ofd-benchmark/output_png/<name>_<converter>/page_<页码>.png`。仅查看质量、不修改结果 YAML 可加 `--no-write`。

## 运行环境

下列环境与现有报告共用，由 CI 统一记录。

<!-- benchmark-environment:start -->

- 系统：Ubuntu 24.04.5 LTS (x86_64)
- CPU：AMD EPYC 7763 64-Core Processor（4 逻辑核心）
- 内存：15.6 GiB
<!-- benchmark-environment:end -->
