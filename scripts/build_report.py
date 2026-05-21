#!/usr/bin/env python3
"""
build_report.py
===============

把 ADD Agent 在 `output/` 目录下的产物组装成作业 PDF Appendix 模板要求的
报告 Markdown：

    一、 Output results of ADD
        1) Iteration 1: Establishing an Overall System Structure
            ADD Step 1: ...
            ADD Step 2: ...
            ...
        2) Iteration 2: Identifying Structures to Support Primary Functionality
            ADD Step 2: ...
            ...
        3) Iteration 3: Addressing Reliability and Availability Quality Attributes
        4) Iteration 4: Addressing Development and Operations
    二、 Interaction cost analysis
        | The way of completing the assignment | Single-agent ... |
        | The LLM used                         | Qwen3-Max        |
        | Number of Human Interactions (turns) | ...              |
        | Token Consumption (K tokens)         | ...              |
        | Time Cost (min)                      | ...              |
    三、 Individual Reflection
        1) The problems encountered and the solutions adopted
        2) A detailed account of your personal contributions to the group work
            | Name (Chinese) | Contributions |

零依赖，纯标准库。

Usage:
    python3 scripts/build_report.py \\
        --output-dir output \\
        --report    output/report.md \\
        --paradigm  "Single-agent (Sequential reasoning + self-reflection) — Spring AI Alibaba" \\
        --llm       "Qwen3-Max (DashScope)"
"""

import argparse
import re
from pathlib import Path
from typing import Dict, List


_MERMAID_BLOCK_RE = re.compile(r"(```mermaid\s*\n)(.*?)(\n```)", re.DOTALL)
_NODE_LABEL_RE = re.compile(r"(\[)([^\[\]\n]*?\\n[^\[\]\n]*?)(\])")
_EDGE_LABEL_RE = re.compile(r"(\|)([^|\n]*?)(\|)")


def _fix_node_label(m: re.Match) -> str:
    inner = m.group(2).replace(r"\n", "<br/>")
    if not (inner.startswith('"') and inner.endswith('"')):
        inner = '"' + inner.replace('"', "'") + '"'
    return f"{m.group(1)}{inner}{m.group(3)}"


def _fix_edge_label(m: re.Match) -> str:
    inner = m.group(2)
    if not inner.strip():
        return m.group(0)
    needs_quote = any(ch in inner for ch in "()[]{}") or r"\n" in inner
    if not needs_quote:
        return m.group(0)
    inner = inner.replace(r"\n", "<br/>")
    if not (inner.startswith('"') and inner.endswith('"')):
        inner = '"' + inner.replace('"', "'") + '"'
    return f"{m.group(1)}{inner}{m.group(3)}"


def sanitize_mermaid(text: str) -> str:
    """修正 Agent 产出的 Mermaid 代码块（节点 \\n 字面量、边标签括号）。"""

    def repl(block: re.Match) -> str:
        head, body, tail = block.group(1), block.group(2), block.group(3)
        body = _NODE_LABEL_RE.sub(_fix_node_label, body)
        body = _EDGE_LABEL_RE.sub(_fix_edge_label, body)
        return f"{head}{body}{tail}"

    return _MERMAID_BLOCK_RE.sub(repl, text)


ITER_TITLES = {
    1: "Establishing an Overall System Structure",
    2: "Identifying Structures to Support Primary Functionality",
    3: "Addressing Reliability and Availability Quality Attributes",
    4: "Addressing Development and Operations",
}

# 每个 iteration 跑哪些 step（PDF Iteration 1 含 Step 1，其余从 Step 2 开始）
ITER_STEPS = {
    1: [1, 2, 3, 4, 5, 6, 7],
    2: [2, 3, 4, 5, 6, 7],
    3: [2, 3, 4, 5, 6, 7],
    4: [2, 3, 4, 5, 6, 7],
}


def parse_iteration_md(path: Path) -> Dict[int, str]:
    """
    解析 iteration-N.md，返回 {step_no: step_body}
    依赖文件里的 `## ADD Step N` 二级标题分割。
    """
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    text = sanitize_mermaid(text)
    pattern = re.compile(r"^##\s+ADD\s+Step\s+(\d+)\s*$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    out: Dict[int, str] = {}
    for i, m in enumerate(matches):
        step_no = int(m.group(1))
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[step_no] = text[start:end].strip()
    return out


def render_step_section(step_no: int, body: str, level: int) -> str:
    header = "#" * level
    placeholder = "_(no content — agent did not run this step)_"
    body = body if body.strip() else placeholder
    return f"{header} ADD Step {step_no}\n\n{body}\n"


def render_iteration_section(iter_no: int, output_dir: Path, level: int) -> str:
    title = ITER_TITLES[iter_no]
    md = parse_iteration_md(output_dir / f"iteration-{iter_no}.md")
    parts = [f"{'#' * level} {iter_no}) Iteration {iter_no}: {title}\n"]
    for step in ITER_STEPS[iter_no]:
        parts.append(render_step_section(step, md.get(step, ""), level + 1))
    return "\n".join(parts)


def parse_cost_summary(path: Path) -> Dict[str, str]:
    """
    解析 interaction-cost-summary.md 生成的指标行。
    返回如：{"Number of Human Interactions (turns)": "50", ...}
    """
    if not path.exists():
        return {}
    out: Dict[str, str] = {}
    pattern = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pattern.match(line)
        if not m:
            continue
        key, val = m.group(1).strip(), m.group(2).strip()
        if key.lower() in ("metric", "---", ""):
            continue
        if set(key) <= set("- "):
            continue
        out[key] = val
    return out


def render_cost_table(
    paradigm: str, llm: str, metrics: Dict[str, str]
) -> str:
    turns = metrics.get("Number of Human Interactions (turns)", "")
    tokens_total = metrics.get("Token Consumption — total (K tokens)", "")
    if not tokens_total:
        # 兼容旧 key
        tokens_total = metrics.get("Token Consumption (K tokens)", "")
    time_cost = metrics.get("Time Cost (min)", "")

    rows: List[List[str]] = [
        ["The way of completing the assignment", paradigm],
        ["The LLM used", llm],
        ["Number of Human Interactions (turns)", turns],
        ["Token Consumption (K tokens)", tokens_total],
        ["Time Cost (min)", time_cost],
    ]
    lines = ["| Item | Value |", "| --- | --- |"]
    for k, v in rows:
        lines.append(f"| {k} | {v or '_(fill in)_'} |")
    return "\n".join(lines)


def render_reflection_section() -> str:
    return (
        "## 1) The problems encountered and the solutions adopted\n\n"
        "_(Fill in: list each concrete problem you ran into during the four "
        "ADD iterations with the AI paradigm — e.g. ambiguous drivers, "
        "view/Mermaid syntax issues, model token limits, prompt compliance — "
        "and explain how you solved each.)_\n\n"
        "## 2) A detailed account of your personal contributions to the group work\n\n"
        "| Name (Chinese) | Contributions |\n"
        "| --- | --- |\n"
        "| _姓名1_ | _e.g. designed system instructions, ran iterations 1–2 ..._ |\n"
        "| _姓名2_ | _e.g. implemented self-reflection workflow, ran iterations 3–4 ..._ |\n"
        "| _姓名3_ | _e.g. wrote the report, did the cost analysis ..._ |\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--report", default="output/report.md")
    parser.add_argument(
        "--paradigm",
        default="Single-agent (Sequential reasoning + self-reflection) — "
        "Spring AI Alibaba",
    )
    parser.add_argument("--llm", default="Qwen3-Max (DashScope)")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)

    parts: List[str] = []
    parts.append("# Software Architecture (2026) — Assignment 2 Report\n")
    parts.append(
        "> Generated by `scripts/build_report.py` from the ADD Agent outputs "
        "under `output/`.\n"
    )

    # 一、Output results of ADD
    parts.append("# 一、Output results of ADD\n")
    for iter_no in (1, 2, 3, 4):
        parts.append(render_iteration_section(iter_no, output_dir, level=2))

    # 二、Interaction cost analysis
    parts.append("\n# 二、Interaction cost analysis\n")
    metrics = parse_cost_summary(output_dir / "interaction-cost-summary.md")
    parts.append(render_cost_table(args.paradigm, args.llm, metrics))
    parts.append("")

    # 三、Individual Reflection
    parts.append("\n# 三、Individual Reflection\n")
    parts.append(render_reflection_section())

    final = "\n".join(parts).rstrip() + "\n"

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(final, encoding="utf-8")
    print(f"[ok] wrote {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
