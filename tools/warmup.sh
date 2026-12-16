#!/usr/bin/env bash
# Warm up fontconfig and benchmark converters before measuring.
#
# CI runners are cold: the first run of each converter pays for font scanning,
# JVM/.NET/Node startup and native library loads. Running a tiny file through
# each converter once moves those disk reads into the page cache so the first
# measured run is not dominated by one-time costs.
#
# This is best-effort: a warmup failure must not fail the benchmark workflow.
# Logs are written under $BENCHMARK_OUTPUT_DIR/warmup (default /tmp/ofd-benchmark).
#
# Usage: warmup.sh [group ...]
# Groups: ofd-pdf, pdf-ofd, png, svg (default: all)

set -uo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
build="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}"
bin="$build/bin"
warm="${BENCHMARK_OUTPUT_DIR:-/tmp/ofd-benchmark}/warmup"
ofd="$root/testdata/ofd-creator/hello.ofd"
pdf="$root/testdata/suwell/hello.pdf"

mkdir -p "$warm"

run() {
  local name="$1"
  shift
  "$@" >"$warm/$name.log" 2>&1 || true
}

warm_ofd_pdf() {
  run ofdgo-convert        "$bin/ofdgo-convert" "$ofd" "$warm/hello_ofdgo.pdf"
  run zc310-convert        "$bin/zc310-convert" "$ofd" "$warm/hello_zc310.pdf"
  run ofdbox-folio-convert "$bin/ofdbox-folio-convert" "$ofd" "$warm/hello_ofdbox-folio.pdf"
  run java-ofd2pdf         bash "$root/java/ofd2pdf_java.sh" "$ofd" "$warm/hello_java.pdf"
  run node-ofd2pdf         bash "$root/node/ofd2pdf_node.sh" "$ofd" "$warm/hello_node.pdf"
  run ofdrwnet-pdf        "$bin/sdhzth-ofdrwnet-pdf/OfdrwNetPdf" "$ofd" "$warm/hello_ofdrwnet.pdf"
}

warm_pdf_ofd() {
  run zc310-pdf2ofd       "$bin/ofd-converter" --from pdf -o "$warm/hello_zc310.ofd" "$pdf"
  run ofdgo-pdf2ofd       "$bin/ofdgo-pdf2ofd" "$pdf" "$warm/hello_ofdgo.ofd"
  run java-pdf2ofd        bash "$root/java/pdf2ofd_java.sh" "$pdf" "$warm/hello_java.ofd"
  run node-jsofd          node "$root/node/pdf2ofd_jsofd.mjs" "$pdf" "$warm/hello_jsofd.ofd"
}

warm_png() {
  local png_root="$warm/png"
  local name out
  mkdir -p "$png_root"
  png_run() {
    name="$1"
    shift
    out="$png_root/$name"
    mkdir -p "$out"
    run "$name" "$@" "$ofd" "$out"
  }
  png_run zc310            "$bin/zc310-png"
  png_run ofdgo            "$bin/ofdgo-png"
  png_run ofdrw-rs         "$bin/ofdrw-rs-png"
  png_run ofdbox-folio     "$bin/ofdbox-folio-convert" --png
  png_run sofd             python3 "$root/tools/native_cli_png.py" sofd "$bin/sofd-cli"
  png_run java             bash "$root/java/ofd2png_java.sh"
  png_run ofdmanager       "$bin/feuvan-ofdmanager-cli"
  png_run linuxdeepin-rofd "$bin/linuxdeepin-rofd-png"
  png_run sdhzth-ofdrwnet  "$bin/sdhzth-ofdrwnet-png/OfdrwNetPng"
  png_run vofdreader       "$bin/btstream-vofdreader-png"
  png_run ofdrw-viewer     python3 "$root/tools/ofdrw_viewer_png.py"
}

warm_svg() {
  local svg_root="$warm/svg"
  local name out
  mkdir -p "$svg_root"
  svg_run() {
    name="$1"
    shift
    out="$svg_root/$name"
    mkdir -p "$out"
    run "$name" "$@" "$ofd" "$out"
  }
  svg_run zc310            "$bin/zc310-svg"
  svg_run ofdgo            "$bin/ofdgo-svg"
  svg_run ofdrw-rs         "$bin/ofdrw-rs-svg"
  svg_run vofdreader       "$bin/btstream-vofdreader-svg"
  svg_run sdhzth-ofdrwnet  "$bin/sdhzth-ofdrwnet-svg/OfdrwNetSvg"
}

groups=("$@")
if [[ ${#groups[@]} -eq 0 ]]; then
  groups=(ofd-pdf pdf-ofd png svg)
fi

# Rebuild the fontconfig cache so the first measured run does not pay for it.
fc-cache -f >/dev/null 2>&1 || true

for group in "${groups[@]}"; do
  case "$group" in
    ofd-pdf) warm_ofd_pdf ;;
    pdf-ofd) warm_pdf_ofd ;;
    png)     warm_png ;;
    svg)     warm_svg ;;
    *)
      echo "Unknown warmup group: $group" >&2
      exit 2
      ;;
  esac
done

printf 'Warmup complete: logs in %s\n' "$warm"
