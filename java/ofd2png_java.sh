#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "$0")" && pwd)"
class_dir="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}/java"
java -Djava.awt.headless=true -cp "$script_dir/lib/*:$class_dir" Ofd2Png "$@"
