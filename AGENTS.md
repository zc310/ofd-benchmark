# AGENTS.md — OFD Benchmark

## 项目简介

OFD（开放版式文档，GB/T 33190-2016）转 PDF 速度对比测试项目。比较多种语言的 OFD→PDF 转换库的性能、输出质量和文本提取能力。

## 构建

```bash
# 编译所有 Go 二进制
cd /home/go/workspace/ofd-benchmark
export GOWORK=off  # 上级存在 go.work 时需关闭 workspace，否则报 not one of the workspace modules
export BENCHMARK_BUILD_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
mkdir -p "$BENCHMARK_BUILD_DIR/bin" "$BENCHMARK_BUILD_DIR/java"
go build -o "$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" .
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-convert" ./cmd/ofdgo-convert
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs-png" ./cmd/ofdrw-rs-png
go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-convert" ./cmd/zc310-convert
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-pdf2ofd" ./cmd/ofdgo-pdf2ofd
go build -o "$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" ./cmd/pdf2ofd-benchmark
go build -o "$BENCHMARK_BUILD_DIR/bin/ofd2svg-benchmark" ./cmd/ofd2svg-benchmark
go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-svg" ./cmd/zc310-svg
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-svg" ./cmd/ofdgo-svg
go build -o "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs-svg" ./cmd/ofdrw-rs-svg

# 编译 zc310 通用转换器（PDF→OFD / OFD→PDF / OFD→TXT），来自本地 zc310/ofd 仓库
(cd /home/go/workspace/ofd && go build -o "$BENCHMARK_BUILD_DIR/bin/ofd-converter" ./cmd/ofd-converter)

# .NET NetOfd SVG 适配器（需先 clone ofdrwnet 默认分支）
git clone https://github.com/sdhzth/ofdrwnet.git dotnet/sdhzth-ofdrwnet
dotnet publish dotnet/sdhzth-ofdrwnet-svg/OfdrwNetSvg.csproj -c Release --artifacts-path "$BENCHMARK_BUILD_DIR/dotnet" -o "$BENCHMARK_BUILD_DIR/bin/sdhzth-ofdrwnet-svg"

# Rust vofdreader SVG 适配器（固定 commit）
git clone https://github.com/btstream/vofdreader.git rust/btstream-vofdreader
git -C rust/btstream-vofdreader checkout 6b838f96f6f3271d347fbf60d0e3ef89b0eb9a36
cargo build --release --locked --manifest-path rust/btstream-vofdreader-svg/Cargo.toml --target-dir "$BENCHMARK_BUILD_DIR/rust-target"
cp "$BENCHMARK_BUILD_DIR/rust-target/release/btstream-vofdreader-svg" "$BENCHMARK_BUILD_DIR/bin/"

# ofdrw-rs 参与 PNG 与 SVG 评测，Go bindings 运行还需匹配版本的 Linux x64 原生库
mkdir -p "$BENCHMARK_BUILD_DIR/downloads" "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs"
curl -fL -o "$BENCHMARK_BUILD_DIR/downloads/ofdrw-native.zip" https://github.com/lihongjie0209/ofdrw-rs/releases/download/v0.5.0/ofdrw-native-linux-x64-v0.5.0.zip
unzip -o "$BENCHMARK_BUILD_DIR/downloads/ofdrw-native.zip" -d "$BENCHMARK_BUILD_DIR/downloads/ofdrw-native"
cp "$BENCHMARK_BUILD_DIR/downloads/ofdrw-native/ofdrw-native-linux-x64-v0.5.0/libofdrw_ffi.so" "$BENCHMARK_BUILD_DIR/bin/ofdrw-rs/"

# Java Pdf2Ofd（ofdrw PDF→OFD）——需排除损坏的占位 jar 才能通过 javac
CP=$(find java/lib -name '*.jar' ! -name 'jaxen.jar' ! -name 'pdfbox-sandbox.jar' ! -name 'sqlite.jar' -printf '%p:')
javac -d "$BENCHMARK_BUILD_DIR/java" -cp "$CP" java/Ofd2Pdf.java java/Pdf2Ofd.java java/Ofd2Png.java

# Java 运行还需 zip4j.jar（ofdrw 打包 OFD 时用到），Maven Central 下载后放 java/lib/
curl -fsSL -o java/lib/zip4j.jar https://repo1.maven.org/maven2/net/lingala/zip4j/zip4j/2.11.5/zip4j-2.11.5.jar
```

Java 依赖位于 `java/lib/`，类文件及所有编译产物位于 `$BENCHMARK_BUILD_DIR`（默认 `/tmp/ofd-benchmark/build`）。在项目目录外运行基准时设置 `BENCHMARK_PROJECT_DIR` 为项目根目录。

Node 依赖位于 `node/node_modules/`，按锁文件安装：

```bash
cd node && npm ci
```

## 运行基准测试

```bash
# 运行全部转换器（单个文件）
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" testdata/ofd-creator/hello.ofd

# 运行指定转换器
"$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" testdata/ofd-creator/hello.ofd ofdgo zc310

# 批量运行所有测试文件
for f in testdata/ofd-creator/*.ofd testdata/ofdrw/*.ofd; do
  "$BENCHMARK_BUILD_DIR/bin/ofd-benchmark" "$f"
done
```

## 运行 PDF→OFD 基准测试

```bash
# 运行全部转换器（zc310 / ofdgo / java-ofdrw / node-jsofd）
"$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" testdata/suwell/hello.pdf

# 运行指定转换器
"$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" testdata/suwell/hello.pdf zc310 ofdgo jsofd

# 批量运行所有测试文件
for f in testdata/suwell/*.pdf testdata/standards/*.pdf; do
  "$BENCHMARK_BUILD_DIR/bin/pdf2ofd-benchmark" "$f"
done
```

结果保存到 `/tmp/ofd-benchmark/output_ofd/<name>_<converter>.ofd`。回环还原度/文本对比：

```bash
python3 tools/compare_pdf2ofd.py 96
```

## 运行 OFD→PNG 基准测试

图片评测固定 **200 DPI**，默认运行 11 个原生转换器（zc310 / ofdgo / ofdrw-rs / ofdbox-folio / sOFD / Java ofdrw / ofdmanager / linuxdeepin-rofd / sdhzth-ofdrwnet / vofdreader / ofdrw-viewer）。Python ofd2img / easyofd 图片接口固定 144 DPI 且经过 PDF，Node ofd2pdf 仅提供 PDF 输出，均不参加 PNG 评测；不接受 PDF 中转或放大低 DPI 图片。完整构建及版本固定策略见 `docs/ofd-to-png.md`（rust-feuvan-ofdmanager、dotnet-sdhzth-ofdrwnet、rust-ofdbox-folio 不固定 commit，CI 每次取默认分支最新并记录当次实际 commit）；ofdmanager 使用自建 CLI（`rust/feuvan-ofdmanager-png`）一次解析逐页渲染。

```bash
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" ./cmd/ofd2png-benchmark
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/zc310-png" ./cmd/zc310-png
GOWORK=off go build -o "$BENCHMARK_BUILD_DIR/bin/ofdgo-png" ./cmd/ofdgo-png
for name in 999 intro zsbk; do
  "$BENCHMARK_BUILD_DIR/bin/ofd2png-benchmark" "testdata/ofdrw/$name.ofd"
done
python3 tools/compare_png.py
GOWORK=off go run ./tools/gen-benchmarks
```

## 运行 OFD→SVG 基准测试

SVG 评测固定每页输出一个 SVG，质量对比时用 cairosvg 按 **200 DPI** 栅格化并合成白底，再与同一批数科直接导出的 200 DPI 参考 PNG 比较（复用 PNG 评测的全页/内容/F1/SSIM 指标）。当前 5 个原生转换器：zc310 / ofdgo / ofdrw-rs / vofdreader / sdhzth-ofdrwnet。

```bash
for name in 999 intro zsbk; do
  "$BENCHMARK_BUILD_DIR/bin/ofd2svg-benchmark" "testdata/ofdrw/$name.ofd"
done
python3 tools/compare_svg.py
GOWORK=off go run ./tools/gen-benchmarks
```

输出位于 `/tmp/ofd-benchmark/output_svg/<name>_<converter>/page_<页码>.svg`，结果写入现有 `docs/benchmark-results.yaml` 的 `ofd-to-svg` report 与 `docs/ofd-to-svg.md`。

数科直接导出的参考 PNG 位于 `testdata/suwell/{999,intro,zsbk}/<name>_<页码>.png`（由 ofd-fixtures 同步）。输出位于 `/tmp/ofd-benchmark/output_png/<name>_<converter>/page_<页码>.png`，统计总耗时、毫秒/页、PNG 总大小、内容/全页相似度和前景 F1，结果写入现有 `docs/benchmark-results.yaml`。PNG 比较使用全部页面，**包含 intro 第 14～19 页**，不得继承参考 PDF 的缺背景页排除规则。

## 测试文件

位于 `testdata`，来源：https://github.com/zc310/ofd-fixtures

| 文件 | 大小 | 说明 |
|------|------|------|
| hello.ofd | 1.4KB | 最小示例 |
| ano.ofd | 702KB | 发票 |
| 999.ofd | 29KB | 简单文档 |
| 1000-pages.ofd | 456KB | 多页文档 |
| intro.ofd | 7.1MB | 复杂文档 |
| zsbk.ofd | 1.5MB | 签章文件 |

## 项目结构

```
ofd-benchmark/
├── main.go                    # 基准测试主程序（OFD→PDF 单文件输入）
├── cmd/
│   ├── ofdgo-convert/         # Go xiaoqidun/ofdgo 转换器封装
│   ├── ofdgo-pdf2ofd/         # Go xiaoqidun/ofdgo PDF→OFD 转换器封装
│   ├── zc310-convert/         # Go zc310/ofd 转换器封装
│   └── pdf2ofd-benchmark/     # PDF→OFD 基准测试驱动
├── python/
│   ├── ofd2pdf.py             # 旧独立脚本，仅供参考，不参与评测
│   ├── ofd2pdf_ofd2pdf.py     # Python ofd2pdf 转换脚本
│   ├── ofd2pdf_ofdreader.py   # Python ofdreader 转换脚本
│   └── pdf2ofd_convert.py     # 旧独立脚本，仅供参考，不参与评测
├── java/
│   ├── Ofd2Pdf.java           # Java ofdrw OFD→PDF 转换器
│   ├── Pdf2Ofd.java           # Java ofdrw PDF→OFD 转换器
│   ├── ofd2pdf_java.sh        # Java 转换启动脚本
│   ├── pdf2ofd_java.sh        # Java PDF→OFD 启动脚本
│   └── lib/                   # Java 依赖 JAR（含 zip4j）
├── node/
│   ├── ofd2pdf.mjs            # Node.js ofd-to-pdf 转换脚本
│   ├── ofd2pdf_node.sh        # Node 转换启动脚本
│   ├── pdf2ofd_jsofd.mjs      # Node jsOFD PDF→OFD 转换脚本
│   └── node_modules/          # Node 依赖（@miconvert、@hufe921/jsofd、pdfjs-dist）
├── dotnet/
│   ├── sdhzth-ofdrwnet-pdf/   # .NET NetOfd OFD→PDF 转换器
│   ├── sdhzth-ofdrwnet-png/   # .NET NetOfd 原生 200 DPI PNG 适配器
│   ├── sdhzth-ofdrwnet-svg/   # .NET NetOfd 原生 SVG 适配器
│   └── sdhzth-ofdrwnet/       # 上游源码副本，构建时拉取，不提交
├── rust/
│   ├── btstream-vofdreader-png/ # vofdreader PNG 适配器
│   ├── btstream-vofdreader-svg/ # vofdreader SVG 适配器
│   └── btstream-vofdreader/    # 上游源码副本，固定 commit，不提交
├── testdata/                  # OFD/PDF 测试文件（ofd-creator/ ofdrw/ standards/ suwell/）
├── tools/
│   ├── compare_pdf.py         # 与数科参考 PDF 的像素级对比脚本
│   ├── compare_png.py         # 原生 200 DPI PNG 与数科直接导出 PNG 的对比脚本
│   ├── compare_svg.py         # 原生 SVG 栅格化后与参考 PNG 的对比脚本
│   ├── compare_text.py        # 与数科参考 PDF 的文本相似度对比脚本
│   ├── compare_pdf2ofd.py     # PDF→OFD 回环还原度/文本对比脚本
│   ├── warmup.sh              # CI 测量前预热 fontconfig 与全部转换器
│   └── gen-libraries/         # 库汇总表生成器（Go，读 yaml 生成 md）
├── docs/
│   ├── libraries.yaml         # OFD 库汇总数据源（列定义+图例+库条目）
│   ├── ofd-libraries.md       # OFD 库汇总对比表（由 gen-libraries 生成，勿手改）
│   ├── ofd-to-pdf.md          # OFD→PDF 基准测试结果
│   ├── ofd-to-png.md          # 原生 OFD→PNG 基准测试结果（200 DPI）
│   ├── ofd-to-svg.md          # 原生 OFD→SVG 基准测试结果（200 DPI 栅格化对比）
│   └── pdf-to-ofd.md          # PDF→OFD 基准测试结果
└── README.md                  # 项目索引
```

## 基准测试流程

`main.go` 对每个输入文件依次执行所有转换器：

1. 每个转换器是一个独立进程，接收 `<input.ofd> <output.pdf>` 参数
2. 转换器在 `os.TempDir()` 中执行
3. 生成的 PDF 移动到 `/tmp/ofd-benchmark/output/<input>_<converter>.pdf`
4. 输出转换耗时和文件大小

## 文本提取测试

从生成的 PDF 中提取文本，统计字符数：

```python
import fitz  # pip install pymupdf

doc = fitz.open("/tmp/ofd-benchmark/output/hello_go-zc310.pdf")
text = ""
for page in doc:
    text += page.get_text()
print(len(text.strip()))
```

## 与数科版式输出对比

`testdata` 为各 OFD 的参考转换结果（数科版式阅读器导出）。对比转换后 PDF 与参考 PDF：

```bash
# 像素级对比（默认 96 DPI），可传多个文件名
python3 tools/compare_pdf.py 96 hello ano 999 1000-pages intro zsbk

# 文本相似度对比（4-gram Jaccard，与数科参考 PDF 的提取文本比较）
python3 tools/compare_text.py
```

图片对比同时输出原有像素/内容相似度、前景 F1 及新增 SSIM（RGB、7×7 均匀窗口、样本协方差、data_range=255；窗口及通道平均后负分截为 0 并乘 100%，各页等权平均）。SSIM 不缩放、不平移图片，仍需结合内容/F1 判断缺字，不得将旧像素分数改标为 SSIM。PDF→OFD 回环也输出 SSIM。文本对比输出：参考/转换后字符数、字符数比、文本相似度。

> **注意事项**：
> - `testdata` 来自数科版式阅读器，勿删除（像素对比基准）
> - 像素对比仍检查总页数一致；1000-pages 的全页/内容区域相似度及前景 F1 仅采样前 3 页，文本比较仍处理全篇

## 添加新转换器

1. 在对应语言目录创建转换脚本，接收 `<input.ofd> <output.pdf>` 参数
2. 在 `main.go` 的 `converters` map 中添加条目
3. 将编译后的二进制放在 `$BENCHMARK_BUILD_DIR/bin/` 下
4. 运行测试验证

## 库汇总表维护

`docs/ofd-libraries.md` 为生成物，**勿直接编辑**。数据源是 `docs/libraries.yaml`（列定义+图例+库条目，值仅限 ✅/⚠️/❌）：

```bash
GOWORK=off go run ./tools/gen-libraries          # 改完 yaml 重新生成 md
GOWORK=off go run ./tools/gen-libraries -check   # 校验 md 与数据源一致（CI 可用）
```

- 加库/改能力值：只改 `libraries.yaml` 对应条目后重新生成
- 加新列：`columns` 里插入新条目（建议带 `legend` 图例文案），并为**每个**库补齐 `caps` 中同名键，否则校验报错
- 新增列在表中的位置 = `columns` 里的顺序（name/license 为固定结构列）

## 注意事项

- `go-ofdrw-rs` 参与原生 200 DPI PNG 与原生 SVG 评测，已移出 OFD→PDF 评测、PDF 结果表与 Release PDF/OFD 打包；保留 Go bindings 依赖及原生库。
- OFD→SVG 评测（`docs/ofd-to-svg.md`）：5 个原生转换器（zc310 / ofdgo / ofdrw-rs / vofdreader / sdhzth-ofdrwnet）逐页输出 SVG 到 `/tmp/ofd-benchmark/output_svg/`；质量对比由 `tools/compare_svg.py` 用 cairosvg 按 200 DPI 栅格化并合成白底，复用 PNG 评测指标。cairosvg 已锁定在 `python/requirements.txt`。vofdreader SVG 适配器固定 commit `6b838f...`，构建需 `--locked` 且 `rust/btstream-vofdreader-svg/Cargo.lock` 已纳入版本管理。
- `dotnet-sdhzth-ofdrwnet`（NetOfd）已接入 OFD→PDF、原生 200 DPI PNG 与原生 SVG 评测；取默认分支最新并记录当次 commit，其 PDF 输出体积明显偏大（内嵌字体/图像资源未优化），阅读结果时注意。
- `rust-feuvan-ofdmanager` 参与 OFD→PDF 与原生 200 DPI PNG 评测。PNG 使用项目自建 CLI（`rust/feuvan-ofdmanager-png`，基于 ofdmanager-core，一次解析逐页渲染，渲染 mask 上限提至 8 GiB，默认 4 GiB 时 `intro` 会超限）；OFD→PDF 使用上游 CLI `convert`（默认 150 DPI，输出可搜索 PDF），PDF 转换耗时明显偏长，暂保留观察。取默认分支最新并记录当次 commit。
- `rust-ofdbox-folio` 参与 OFD→PDF 与原生 200 DPI PNG 评测；取默认分支最新并记录当次 commit（不固定 revision），CI 构建不加 `--locked`。
- `easyofd-rust` 已移出全部评测、CI 构建及结果表；仅在库汇总表保留介绍。
- `python-ofdreader` 已移出基准配置与结果表，也不再作为 easyofd 的回退；旧独立脚本仅保留供参考
- `python-easyofd` 已移出 OFD→PDF 评测、CI 依赖安装、结果表及 Release 打包；旧独立脚本仅供参考，库汇总表保留介绍。
- `ofd2img` 与 `python-ofd2pdf` 已移出评测配置、依赖安装及结果表；easyofd 不再回退到 ofd2img。ofd2img / Python easyofd 的图片接口固定 144 DPI 且经 PDF，故不加入原生 200 DPI PNG 比较。旧独立 ofd2pdf 脚本仅供参考
- Python 依赖按 `python/requirements.txt` 安装（含间接依赖的版本与哈希）；`python-pdf2ofd` 因输出为栅格图片，已移出评测配置、CI 依赖安装、结果表及 Release 打包，旧独立脚本仅供参考，库汇总表保留介绍
- CI 回环 PDF/TXT 生成由 `tools/roundtrip-pdf2ofd.sh` 执行，每个格式默认限时 15 分钟；`BENCHMARK_ROUNDTRIP_TIMEOUT` 可按 GNU timeout 格式调整（如 `30m`，不接受 `1m30s`）
- CI 在 Build 后、测量前运行 `tools/warmup.sh`，用 `hello.ofd`/`hello.pdf` 预热 fontconfig 与全部转换器（输出到 `$BENCHMARK_OUTPUT_DIR/warmup`，best-effort，不写结果表）
- `java/lib/` 中有 3 个损坏占位 jar（jaxen/pdfbox-sandbox/sqlite，554 字节）：`javac` 需排除，运行时 `java` 会自动忽略
- ofdrw PDF→OFD（Pdf2Ofd.java）运行需要 `java/lib/zip4j.jar`
- Java ofdrw 的 PDF→OFD 输出不含可提取文本（转矢量轮廓）
- ofdgo 的 PDF→OFD（ConvertPDF + pdfgo）7 个测试文件 7/7 全部成功（2026-09-25 15:21 版修复非 Identity-H 复合字体编码、Stamp 注解、nil panic）；输出 OFD 写 16 位色值，新版 zc310 ofd-converter 已兼容读取（回环可测）
- node-jsofd（@hufe921/jsofd + pdfjs-dist）：`npm install` 在 node/ 下；Node <22 需补 `process.getBuiltinModule`（见 `node/pdf2ofd_jsofd.mjs`）否则 CMap 加载失败丢 CJK；不转换注解/渐变/图案
- 构建 ofd-benchmark 时若存在上级 `go.work`（workspace 模式），需 `GOWORK=off` 否则报 “not one of the workspace modules”
- 测试文件需从本地 `/home/go/workspace/ofd/test/testdata/` 复制（网络下载超时）
- `testdata` 是数科版式阅读器的参考输出，作像素对比基准，同时用作 PDF→OFD 的输入
- intro.pdf 的像素对比自动跳过 14～19 页（数科导出这几页背景图丢失）：`tools/compare_pdf.py` 与 `compare_pdf2ofd.py` 内置 `EXCLUDE_PAGES`
- 运行环境：Ubuntu 26.04.1 LTS，已安装中文字体（wqy-zenhei, noto-cjk）
