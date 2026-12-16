# OFD → SVG 基准测试

仅对比可原生输出**逐页 SVG** 的转换器：每个转换器把每页输出为一个矢量 SVG 文件（`page_1.svg`、`page_2.svg`…）。质量对比时用 cairosvg 把 SVG 按 **200 DPI** 栅格化并合成白底，再与数科版式阅读器从 OFD 直接导出的 200 DPI PNG 比较，复用 PNG 评测的全页相似度、内容相似度、前景 F1 与 SSIM 指标。

当前样本：`999`（5 页）、`intro`（42 页）、`zsbk`（2 页）。测试全部页面，包含 `intro` 第 14～19 页；不继承 PDF 评测的缺背景页排除规则。

## 转换器

| 转换器 | 版本 | 路径 |
|---|---|---|
| [go-zc310-ofd](https://github.com/zc310/ofd) | v0.2.10-0.20261215023425-b9a31153da4b | `converter.Image`（`SVG()`），原生矢量输出；200 DPI 栅格化对比 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | v1.4.1 | `ofdgo.Convert`（`FormatSVG` / `PageOutput`），原生矢量输出；200 DPI 栅格化对比 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | v0.5.0 | 原生 `PageSVG(index)`；200 DPI 栅格化对比 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | 6b838f96f6f3271d347fbf60d0e3ef89b0eb9a36 | `ofd-core` `page_svg(index)`，原生矢量输出；200 DPI 栅格化对比 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 7c0235d7b8e65467c509d1f637f6a6700164dd94 | `ConvertHelper.ToSvg`（PPM=200/25.4），Skia SVG 画布；200 DPI 栅格化对比 |

选择键为 `zc310`、`ofdgo`、`ofdrw-rs`、`vofdreader`、`sdhzth-ofdrwnet`，不指定时全部运行。

SVG 是矢量格式，页面尺寸单位随库而异（`go-zc310-ofd` / `go-xiaoqidun-ofdgo` / `go-ofdrw-rs` / `rust-btstream-vofdreader` 使用 `mm` + `viewBox`，`dotnet-sdhzth-ofdrwnet` 使用像素），栅格化时统一按 200 DPI 换算为位图。各库输出 SVG 的坐标、字体与资源封装方式不同，因此栅格化结果既能反映几何还原度，也包含渲染器差异；应结合内容相似度与前景 F1 阅读。

## 评测规则

- 耗时包含进程启动、解析、渲染、SVG 编码及写盘；不含后续栅格化与质量比较。毫秒/页为总耗时除以完整输出页数。SVG 总大小是所有页面文件的字节数之和，反映各库的矢量指令与资源封装策略。
- 输出页数、连续页码必须与参考一致；每页必须是根元素为 `svg` 的合法 XML。栅格化后的位图尺寸只允许 1 像素的取整差异，统一在右侧/底部补白，不缩放、不裁切、不平移。
- **栅格化**：统一使用 cairosvg 按 200 DPI 渲染，透明像素合成白底后转 RGB。参考图的 DPI 元数据若存在，须在 200±1 范围内。
- **全页相似度**：`1 − 平均归一化 RGB 色差`。各页等权平均；全白页不抬高内容/F1 得分。
- **内容相似度**：参考前景归一化色差，计入丢失内容和额外墨迹的误差，以参考非白像素数归一化。
- **前景 F1**：允许约 0.265 mm 的物理位置误差，在 200 DPI 对应 2 像素；仅 F1 有容差，颜色比较不移动图像。
- **SSIM 结构相似度**：原尺寸 RGB 三通道分别计算 7×7 均匀窗口 SSIM（样本协方差，`K1=0.01`、`K2=0.03`、`data_range=255`），对有效窗口及通道取平均，负分截为 0 后乘 100%。各页等权平均，不缩放、不平移。
- 丢失几乎全部前景、损坏 SVG、缺页、XML 非法或栅格化失败均记为 `FAILED`。
- 单次转换默认限时 15 分钟，可通过 `BENCHMARK_CONVERTER_TIMEOUT=30m` 调整；超时终止整个进程组并清理部分输出。重跑时清除该转换器旧输出，质量得分重置，避免沿用旧结果。

## 原生 SVG 结果（5 个转换器）

表格由 `docs/benchmark-results.yaml` 生成，勿直接编辑。`FAILED` 表示尚无本轮有效测量或转换/栅格化失败；首次正式结果由 CI 统一环境测量。

### 图表概览

<!-- benchmark-charts:svg:start -->

![OFD → SVG 各库总耗时、CPU 总时间及输出总大小](charts/ofd-to-svg-combined.svg)

每项仅在全部文件有有效结果时显示；缺失项标为“无完整结果”。时间列中深色为总耗时（墙钟），浅色为 CPU 总时间，二者共用秒刻度；CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程，包含启动和包装脚本开销，多核并行时可超过墙钟时间。大小按表格中的取整数值累加，MB 为 100 万字节。SVG 大小包含所有页面。文件较小不一定表示质量更好，请结合还原度等结果查看。
<!-- benchmark-charts:svg:end -->

### 总耗时

<!-- benchmark-table:svg-speed:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 72ms | 188ms | 102ms | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 54ms | **83ms** | **74ms** | 2 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 196ms | 1.66s | 130ms | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **10ms** | 486ms | 91ms | 1 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 292ms | 5.39s | 6.14s | 0 |
<!-- benchmark-table:svg-speed:end -->

### CPU 总时间

CPU 总时间为进程用户态与内核态时间之和，累加所有线程及已等待回收的子进程；包含启动和包装脚本开销。多核并行时可超过墙钟时间。

<!-- benchmark-table:svg-cpu:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 82ms | **225ms** | 118ms | 1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 80ms | 233ms | 131ms | 0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 197ms | 1.79s | 139ms | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **9ms** | 486ms | **91ms** | 2 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 294ms | 6.01s | 6.50s | 0 |
<!-- benchmark-table:svg-cpu:end -->

### 进程树内存峰值

Linux 下每 10ms 采样转换进程及其存活子孙进程的 RSS 之和，取采样峰值，包含包装脚本和运行时。共享内存会重复计数；短于采样间隔的峰值可能遗漏。

<!-- benchmark-table:svg-memory:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 81.34MB | 72.56MB | 82.19MB | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 69.03MB | 77.77MB | 75.56MB | 0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 46.14MB | 53.35MB | 47.95MB | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **0.02MB** | **12.84MB** | **14.11MB** | 3 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 78.07MB | 374.59MB | 318.70MB | 0 |
<!-- benchmark-table:svg-memory:end -->

### 平均每页耗时

<!-- benchmark-table:svg-ms-per-page:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 14.38ms | 4.47ms | 51.04ms | 0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 10.76ms | **1.96ms** | **37.23ms** | 2 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 39.20ms | 39.43ms | 65.04ms | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **1.91ms** | 11.57ms | 45.35ms | 1 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 58.39ms | 128.31ms | 3069.61ms | 0 |
<!-- benchmark-table:svg-ms-per-page:end -->

### SVG 总大小

<!-- benchmark-table:svg-size:start -->

| 转换器 | 999.ofd | intro.ofd | zsbk.ofd | 胜出次数 |
|---|---:|---:|---:|---:|
| [go-zc310-ofd](https://github.com/zc310/ofd) | 530.37KB | **12.85MB** | **2.54MB** | 2 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo) | 922.29KB | 13.25MB | 3.19MB | 0 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs) | 433.67KB | 93.99MB | 9.13MB | 0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **197.97KB** | 14.43MB | 3.44MB | 1 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet) | 4.32MB | 38.33MB | 22.05MB | 0 |
<!-- benchmark-table:svg-size:end -->

### 全页相似度

栅格化位图与参考 PNG 的像素级全页相似度。

<!-- benchmark-table:svg-pixel-similarity:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     98.4881% |     98.9376% |     97.5921% |        0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           | **98.9254%** | **99.7003%** | **98.2330%** |        3 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     98.8476% |     99.3721% |     97.6329% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     98.7488% |     99.4734% |     98.2043% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     98.9230% |     95.6231% |     97.9296% |        0 |
<!-- benchmark-table:svg-pixel-similarity:end -->

### SSIM 结构相似度

<!-- benchmark-table:svg-ssim:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     94.9893% |     95.7391% |     88.9573% |        0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           | **96.8614%** | **98.5923%** | **91.3037%** |        3 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     96.4082% |     97.2271% |     90.0988% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     96.0734% |     97.6905% |     91.1640% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     96.8511% |     85.6508% |     90.2484% |        0 |
<!-- benchmark-table:svg-ssim:end -->

### 内容相似度

<!-- benchmark-table:svg-content-similarity:start -->

| 转换器                                                             |      999.ofd |    intro.ofd |     zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | -----------: | -----------: | -----------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |     56.9574% |     97.2451% |     97.1225% |        0 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           | **69.8436%** | **99.0348%** | **97.8901%** |        3 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |     67.8283% |     98.4256% |     97.1688% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) |     64.8162% |     98.6013% |     97.8558% |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       |     69.7676% |     94.3495% |     97.5268% |        0 |
<!-- benchmark-table:svg-content-similarity:end -->

### 前景 F1

<!-- benchmark-table:svg-foreground-f1:start -->

| 转换器                                                             |       999.ofd |    intro.ofd |      zsbk.ofd | 胜出次数 |
| ------------------------------------------------------------------ | ------------: | -----------: | ------------: | -------: |
| [go-zc310-ofd](https://github.com/zc310/ofd)                       |      99.8210% |     99.4377% | **100.0000%** |        1 |
| [go-xiaoqidun-ofdgo](https://github.com/xiaoqidun/ofdgo)           | **100.0000%** | **99.9938%** | **100.0000%** |        2 |
| [go-ofdrw-rs](https://github.com/lihongjie0209/ofdrw-rs)           |      99.9961% |     99.6235% |      99.9783% |        0 |
| [rust-btstream-vofdreader](https://github.com/btstream/vofdreader) | **100.0000%** | **99.9938%** | **100.0000%** |        0 |
| [dotnet-sdhzth-ofdrwnet](https://github.com/sdhzth/ofdrwnet)       | **100.0000%** |     99.8630% | **100.0000%** |        0 |
<!-- benchmark-table:svg-foreground-f1:end -->

## 运行

先准备项目字体环境及 `python/requirements.txt` 中的 Python 依赖（含 cairosvg，见 README）。

```bash
export BENCHMARK_BUILD_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
mkdir -p "$BENCHMARK_BUILD_DIR/bin"
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofd2svg-benchmark" ./cmd/ofd2svg-benchmark
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-svg" ./cmd/zc310-svg
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-svg" ./cmd/ofdgo-svg
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs-svg" ./cmd/ofdrw-rs-svg
# ofdrw-rs 原生库按 README 的现有构建说明准备。
# Rust；固定 vofdreader 源码版本。
git clone https://github.com/btstream/vofdreader.git rust/btstream-vofdreader
git -C rust/btstream-vofdreader checkout 6b838f96f6f3271d347fbf60d0e3ef89b0eb9a36
cargo build --release --locked --manifest-path rust/btstream-vofdreader-svg/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/btstream-vofdreader-svg" "$BENCHMARK_BUILD_DIR/bin/"
# .NET 10；ofdrwnet 取 GitHub 默认分支最新代码（不固定 commit）。
git clone https://github.com/sdhzth/ofdrwnet.git dotnet/sdhzth-ofdrwnet
dotnet publish dotnet/sdhzth-ofdrwnet-svg/OfdrwNetSvg.csproj -c Release --artifacts-path "$BENCHMARK_BUILD_DIR/dotnet" -o "$BENCHMARK_BUILD_DIR/bin/sdhzth-ofdrwnet-svg"

# 全部 5 个原生转换器。
for name in 999 intro zsbk; do
  "$BENCHMARK_BUILD_DIR/bin/ofd2svg-benchmark" "testdata/ofdrw/$name.ofd"
done
python3 tools/compare_svg.py
GOWORK=off go run ./tools/gen-benchmarks
GOWORK=off go run ./tools/gen-benchmarks -check

# 单独选择转换器；质量比较选择键使用完整输出名称。
"$BENCHMARK_BUILD_DIR/bin/ofd2svg-benchmark" testdata/ofdrw/999.ofd vofdreader
python3 tools/compare_svg.py 999 --converters rust-btstream-vofdreader
```

输出保存为 `/tmp/ofd-benchmark/output_svg/<name>_<converter>/page_<页码>.svg`。仅查看质量、不修改结果 YAML 可加 `--no-write`。

## 运行环境

下列环境与现有报告共用，由 CI 统一记录。

<!-- benchmark-environment:start -->

- 系统：Ubuntu 24.04.5 LTS (x86_64)
- CPU：Intel(R) Xeon(R) 6975P-C（4 逻辑核心）
- 内存：15.3 GiB
<!-- benchmark-environment:end -->
