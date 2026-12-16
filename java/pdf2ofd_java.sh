#!/bin/bash
# Java PDF to OFD converter using ofdrw (PDFConverter)
# Usage: pdf2ofd_java.sh <input.pdf> <output.ofd>

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CLASS_DIR="${BENCHMARK_BUILD_DIR:-${TMPDIR:-/tmp}/ofd-benchmark/build}/java"
CP=$(ls "$SCRIPT_DIR"/lib/*.jar | tr '\n' ':')

java -cp "$CP:$CLASS_DIR" Pdf2Ofd "$1" "$2"
