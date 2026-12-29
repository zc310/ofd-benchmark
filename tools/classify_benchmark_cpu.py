#!/usr/bin/env python3
"""Classify OFD benchmark report history by GitHub Actions runner CPU.

Only commits authored by github-actions[bot] that updated
docs/benchmark-results.yaml are considered.  For every distinct CPU model the
four report documents, the result YAML, charts, and the extracted CPU-time
tables are written to a temporary output directory.
"""

from __future__ import annotations

import csv
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = Path(tempfile.gettempdir()) / "opencode" / "ofd-benchmark-cpu-groups"

DOCS = {
    "ofd-to-pdf.md": "ofd",
    "ofd-to-png.md": "png",
    "ofd-to-svg.md": "svg",
    "pdf-to-ofd.md": "pdf",
}
DOC_TITLES = {
    "ofd-to-pdf.md": "OFD → PDF",
    "ofd-to-png.md": "OFD → PNG",
    "ofd-to-svg.md": "OFD → SVG",
    "pdf-to-ofd.md": "PDF → OFD",
}
CHART_NAMES = {
    "ofd-to-pdf.md": "ofd-to-pdf-combined.svg",
    "ofd-to-png.md": "ofd-to-png-combined.svg",
    "ofd-to-svg.md": "ofd-to-svg-combined.svg",
    "pdf-to-ofd.md": "pdf-to-ofd-combined.svg",
}

DISPLAY_NAMES = {
    "intel xeon 6975p-c": "Intel Xeon 6975P-C",
    "intel xeon 6973p-c": "Intel Xeon 6973P-C",
    "intel xeon platinum 8573c": "Intel Xeon Platinum 8573C",
    "intel xeon platinum 8370c": "Intel Xeon Platinum 8370C",
    "amd epyc 9v74 80-core processor": "AMD EPYC 9V74 80-Core Processor",
    "amd epyc 9v45 96-core processor": "AMD EPYC 9V45 96-Core Processor",
    "amd epyc 7763 64-core processor": "AMD EPYC 7763 64-Core Processor",
}


def git(*args: str, check: bool = True) -> str:
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout


def git_ok(*args: str) -> bool:
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode == 0


def canonical_cpu(raw: str) -> str:
    s = raw.strip()
    s = s.replace("(R)", "").replace("(TM)", "")
    s = re.sub(r"\s+CPU\b.*$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*@.*$", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return DISPLAY_NAMES.get(s.lower(), s)


def cpu_slug(display: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", display.lower()).strip("-")


def parse_environment(yaml_text: str) -> dict[str, str]:
    env: dict[str, str] = {}
    m = re.search(r"^benchmark_environment:\n((?:[ \t]+.*\n)+)", yaml_text, re.M)
    if not m:
        return env
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.strip().split(":", 1)
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            env[key] = value
    return env


def extract_cpu_block(text: str, marker: str) -> str | None:
    start = f"<!-- benchmark-table:{marker}-cpu:start -->"
    end = f"<!-- benchmark-table:{marker}-cpu:end -->"
    i = text.find(start)
    if i < 0:
        return None
    j = text.find(end, i)
    if j < 0:
        return text[i:]
    return text[i : j + len(end)]


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    # --full-history is required: default history simplification hides bot
    # commits that changed the YAML on merged side branches.
    log = git(
        "log",
        "--full-history",
        "--format=%H%x09%ad%x09%an%x09%s",
        "--date=short",
        "--",
        "docs/benchmark-results.yaml",
    )

    runs: list[dict] = []
    for line in log.splitlines():
        sha, date, author, subject = line.split("\t", 3)
        if author != "github-actions[bot]":
            continue
        if not git_ok("cat-file", "-e", f"{sha}:docs/benchmark-results.yaml"):
            continue
        yaml_text = git("show", f"{sha}:docs/benchmark-results.yaml")
        env = parse_environment(yaml_text)
        cpu_raw = env.get("cpu_model", "未知 CPU")
        cpu = canonical_cpu(cpu_raw)

        docs: dict[str, str | None] = {}
        charts: dict[str, str | None] = {}
        for doc in DOCS:
            docs[doc] = (
                git("show", f"{sha}:docs/{doc}")
                if git_ok("cat-file", "-e", f"{sha}:docs/{doc}")
                else None
            )
            chart = CHART_NAMES[doc]
            charts[doc] = (
                git("show", f"{sha}:docs/charts/{chart}")
                if git_ok("cat-file", "-e", f"{sha}:docs/charts/{chart}")
                else None
            )

        runs.append(
            {
                "date": date,
                "sha": sha,
                "short": sha[:7],
                "subject": subject,
                "cpu_raw": cpu_raw,
                "cpu": cpu,
                "slug": cpu_slug(cpu),
                "cores": env.get("logical_cores", "?"),
                "memory": env.get("memory", "?"),
                "os": env.get("os", "?"),
                "yaml": yaml_text,
                "docs": docs,
                "charts": charts,
            }
        )

    runs.sort(key=lambda r: (r["date"], r["sha"]))

    groups: dict[str, list[dict]] = defaultdict(list)
    for run in runs:
        groups[run["slug"]].append(run)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    summary_rows: list[dict[str, str]] = []
    group_summaries: list[dict] = []

    for slug, group_runs in sorted(
        groups.items(), key=lambda kv: (-len(kv[1]), kv[1][0]["cpu"])
    ):
        cpu = group_runs[0]["cpu"]
        gdir = OUT / "cpu" / slug
        gdir.mkdir(parents=True)

        cores = sorted({r["cores"] for r in group_runs})
        memories = sorted({r["memory"] for r in group_runs})
        oses = sorted({r["os"] for r in group_runs})

        for run in group_runs:
            run_dir = gdir / "runs" / f"{run['date']}-{run['short']}"
            run_dir.mkdir(parents=True)
            write(run_dir / "benchmark-results.yaml", run["yaml"])
            for doc, text in run["docs"].items():
                if text is not None:
                    write(run_dir / doc, text)
            for doc, chart in run["charts"].items():
                if chart is not None:
                    write(run_dir / "charts" / CHART_NAMES[doc], chart)

            summary_rows.append(
                {
                    "date": run["date"],
                    "commit": run["short"],
                    "cpu": cpu,
                    "vendor": "AMD" if cpu.upper().startswith("AMD") else "Intel",
                    "logical_cores": run["cores"],
                    "memory": run["memory"],
                    "os": run["os"],
                    "ofd-to-pdf": "yes" if run["docs"]["ofd-to-pdf.md"] else "no",
                    "ofd-to-png": "yes" if run["docs"]["ofd-to-png.md"] else "no",
                    "ofd-to-svg": "yes" if run["docs"]["ofd-to-svg.md"] else "no",
                    "pdf-to-ofd": "yes" if run["docs"]["pdf-to-ofd.md"] else "no",
                }
            )

        # latest copy
        latest = group_runs[-1]
        latest_dir = gdir / "latest"
        latest_dir.mkdir()
        write(latest_dir / "benchmark-results.yaml", latest["yaml"])
        for doc, text in latest["docs"].items():
            if text is not None:
                write(latest_dir / doc, text)
        for doc, chart in latest["charts"].items():
            if chart is not None:
                write(latest_dir / "charts" / CHART_NAMES[doc], chart)

        # per-CPU index
        lines = [
            f"# {cpu}",
            "",
            f"- 逻辑核心：{' / '.join(cores)}",
            f"- 内存：{' / '.join(memories)}",
            f"- 系统：{' / '.join(oses)}",
            f"- GitHub Actions 运行次数：{len(group_runs)}",
            f"- 首次：{group_runs[0]['date']} (`{group_runs[0]['short']}`)",
            f"- 最近：{group_runs[-1]['date']} (`{group_runs[-1]['short']}`)",
            "",
            "`latest/` 为最近一次运行；`runs/` 保留每次运行，便于观察同 CPU 的波动。",
            "",
            "| 日期 | 提交 | OFD→PDF | OFD→PNG | OFD→SVG | PDF→OFD | CPU 表 |",
            "|---|---|:---:|:---:|:---:|:---:|:---:|",
        ]
        for run in group_runs:
            marks = [
                "✅" if run["docs"][doc] else "—"
                for doc in ("ofd-to-pdf.md", "ofd-to-png.md", "ofd-to-svg.md", "pdf-to-ofd.md")
            ]
            cpu_tables = 0
            present = 0
            for doc in DOCS:
                if run["docs"][doc] is None:
                    continue
                present += 1
                if extract_cpu_block(run["docs"][doc], DOCS[doc]) is not None:
                    cpu_tables += 1
            cpu_mark = f"{cpu_tables}/{present}" if present else "—"
            lines.append(
                f"| {run['date']} | `{run['short']}` | "
                + " | ".join(marks)
                + f" | {cpu_mark} |"
            )
        write(gdir / "index.md", "\n".join(lines) + "\n")

        # per-CPU CPU-time tables
        tables = [
            f"# CPU 总时间表：{cpu}",
            "",
            "来源：仅 GitHub Actions（`github-actions[bot]`）提交并保存的 "
            "`docs/benchmark-results.yaml` 对应版本；每次运行单独列出。",
            "",
        ]
        for run in group_runs:
            tables.append(f"## {run['date']} `{run['short']}`")
            tables.append("")
            tables.append(
                f"环境：{run['os']}；CPU：{run['cpu_raw']}；"
                f"逻辑核心：{run['cores']}；内存：{run['memory']}"
            )
            tables.append("")
            for doc in DOCS:
                text = run["docs"][doc]
                tables.append(f"### {DOC_TITLES[doc]}")
                tables.append("")
                if text is None:
                    tables.append(f"_该版本尚未包含 `docs/{doc}`。_")
                    tables.append("")
                    continue
                block = extract_cpu_block(text, DOCS[doc])
                if block is None:
                    tables.append(f"_`docs/{doc}` 中未找到 CPU 总时间表。_")
                    tables.append("")
                    continue
                tables.append("### CPU 总时间")
                tables.append("")
                tables.append(block)
                tables.append("")
        write(gdir / "cpu-tables.md", "\n".join(tables) + "\n")

        group_summaries.append(
            {
                "cpu": cpu,
                "slug": slug,
                "count": len(group_runs),
                "first": group_runs[0]["date"],
                "last": group_runs[-1]["date"],
                "last_sha": group_runs[-1]["short"],
                "latest_docs": group_runs[-1]["docs"],
                "latest_yaml": group_runs[-1]["yaml"],
                "cores": cores,
                "memories": memories,
                "svg": sum(1 for r in group_runs if r["docs"]["ofd-to-svg.md"]),
                "png": sum(1 for r in group_runs if r["docs"]["ofd-to-png.md"]),
            }
        )

    # summary.csv
    csv_path = OUT / "summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    # root README
    no_cpu_count = sum(
        1
        for run in runs
        if not any(
            extract_cpu_block(run["docs"][doc], DOCS[doc])
            for doc in DOCS
            if run["docs"][doc] is not None
        )
    )
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# OFD Benchmark 结果按 CPU 分类",
        "",
        f"生成时间：{now}",
        "",
        "## 筛选规则",
        "",
        "- 仅统计作者为 `github-actions[bot]` 且修改了 `docs/benchmark-results.yaml` 的提交。",
        "- 每个提交视为一次 GitHub Actions 运行，按其 `benchmark_environment.cpu_model` 分组。",
        "- 同一 CPU 的多次运行全部保留，便于观察同一硬件上的波动；`latest/` 为最近一次运行。",
        "- 早期提交尚未包含 `docs/ofd-to-svg.md` 或 `docs/ofd-to-png.md`，按实际存在的文件复制。",
        "- CPU 型号按去掉 `(R)`、`CPU @ ...` 等后缀后的名称归并，仅合并同一型号的写法差异。",
        "",
        "## CPU 分组",
        "",
        "| CPU | 运行次数 | 首次 | 最近 | 逻辑核心 | 内存 |",
        "|---|---:|---|---|---:|---|",
    ]
    for g in group_summaries:
        lines.append(
            f"| [{g['cpu']}](cpu/{g['slug']}/index.md) | {g['count']} | "
            f"{g['first']} | {g['last']} | {' / '.join(g['cores'])} | "
            f"{' / '.join(g['memories'])} |"
        )
    lines += [
        "",
        f"合计：{len(runs)} 次 GitHub Actions 运行，{len(group_summaries)} 个 CPU 型号。",
        "",
        "### 厂商汇总",
        "",
        "| 厂商 | CPU 型号数 | 运行次数 |",
        "|---|---:|---:|",
    ]
    for vendor in ("AMD", "Intel"):
        vendor_groups = [
            g for g in group_summaries if g["cpu"].upper().startswith(vendor.upper())
        ]
        lines.append(
            f"| {vendor} | {len(vendor_groups)} | "
            f"{sum(g['count'] for g in vendor_groups)} |"
        )

    current = max(group_summaries, key=lambda g: (g["last"], g["last_sha"]))
    current_matches = all(
        text is None or (REPO / "docs" / doc).read_text(encoding="utf-8") == text
        for doc, text in current["latest_docs"].items()
    ) and (
        (REPO / "docs" / "benchmark-results.yaml").read_text(encoding="utf-8")
        == current["latest_yaml"]
    )
    if current_matches:
        lines += [
            "",
            f"当前工作区 `docs/` 与最新运行 {current['last']} "
            f"(`{current['last_sha']}`，{current['cpu']}) 一致。",
        ]

    lines += [
        "",
        "## 目录结构",
        "",
        "```text",
        f"{OUT.name}/",
        "├── README.md",
        "├── summary.csv",
        "├── classify_benchmark_cpu.py",
        "└── cpu/",
        "    └── <cpu-slug>/",
        "        ├── index.md          # 该 CPU 的运行列表",
        "        ├── cpu-tables.md     # 该 CPU 每次运行的 CPU 总时间表",
        "        ├── latest/           # 最近一次运行的完整报告",
        "        └── runs/<date>-<sha>/",
        "            ├── benchmark-results.yaml",
        "            ├── ofd-to-pdf.md",
        "            ├── ofd-to-png.md",
        "            ├── ofd-to-svg.md",
        "            ├── pdf-to-ofd.md",
        "            └── charts/",
        "```",
        "",
        "## 说明",
        "",
        "- `cpu-tables.md` 直接抽取各文档中的 `CPU 总时间` 表，便于按 CPU 横向比较。",
        "- 完整报告保留在 `latest/` 与 `runs/`，图表一并复制。",
        f"- 共 {no_cpu_count} 次早期运行（`CPU 总时间` 表引入前）只有转换速度，没有 CPU 表；`cpu-tables.md` 会明确标注缺失。",
        "- 使用 `git log --full-history` 统计，包含合并侧分支上的 bot 提交；同一日期可能有多次运行。",
        "- 未使用 GitHub Actions 上传的 PNG/SVG/Release artifact（不在仓库历史中）；这里使用 CI 提交回仓库的报告版本。",
        "- 未对结果做任何重新计算或改写，仅按 CPU 归类。",
        "",
        "## 重新生成",
        "",
        "```bash",
        f"python3 {REPO / 'tools' / 'classify_benchmark_cpu.py'}",
        "```",
        "",
        f"仓库 HEAD：`{git('rev-parse', '--short', 'HEAD').strip()}`",
        "",
    ]
    write(OUT / "README.md", "\n".join(lines) + "\n")

    print(f"Wrote {OUT}")
    print(f"runs={len(runs)} groups={len(group_summaries)}")
    for g in group_summaries:
        print(f"  {g['cpu']}: {g['count']} runs ({g['first']} .. {g['last']})")


if __name__ == "__main__":
    main()
