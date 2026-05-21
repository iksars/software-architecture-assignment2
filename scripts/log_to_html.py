#!/usr/bin/env python3
"""
log_to_html.py
==============

把 ADD Agent 产出的 `output/conversation-log.jsonl` 渲染成
ChatGPT 风格的静态 HTML：
- 每条消息一个气泡，左 = user / 右 = assistant
- 顶部 meta 行显示 iter / step / phase / turn / ts / token 用量
- 内容用浏览器端 marked.js 渲染 Markdown
- ```mermaid 代码块用浏览器端 mermaid.js 渲染成图

零依赖，纯标准库。

Usage:
    python3 scripts/log_to_html.py \\
        --input  output/conversation-log.jsonl \\
        --output output/conversation-log.html
"""

import argparse
import json
import os
import re
from html import escape
from pathlib import Path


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
    """
    修正 Agent 产出的 Mermaid 代码块的两个常见兼容性问题：
      1. 节点标签里的 \\n 字面量 -> <br/>，并把整个标签用双引号括起
      2. 边标签 |...| 里出现 () [] {} 时用双引号括起
    只处理 ```mermaid ... ``` 代码块内部，其余原样返回。
    """

    def repl(block: re.Match) -> str:
        head, body, tail = block.group(1), block.group(2), block.group(3)
        body = _NODE_LABEL_RE.sub(_fix_node_label, body)
        body = _EDGE_LABEL_RE.sub(_fix_edge_label, body)
        return f"{head}{body}{tail}"

    return _MERMAID_BLOCK_RE.sub(repl, text)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<title>{title}</title>
<style>
  :root {{
    --bg: #f7f7f8;
    --user-bg: #ffffff;
    --assistant-bg: #f0f4f9;
    --border: #e5e5e8;
    --text: #1f2328;
    --muted: #6e7681;
    --code-bg: #f6f8fa;
    --link: #0969da;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
      "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    line-height: 1.6;
  }}
  .toolbar {{
    position: sticky;
    top: 0;
    z-index: 10;
    background: #ffffffd9;
    backdrop-filter: blur(6px);
    border-bottom: 1px solid var(--border);
    padding: 12px 24px;
    display: flex;
    gap: 12px;
    align-items: center;
    flex-wrap: wrap;
    font-size: 14px;
  }}
  .toolbar h1 {{
    margin: 0;
    font-size: 16px;
    font-weight: 600;
  }}
  .toolbar .stat {{
    color: var(--muted);
  }}
  .toolbar select, .toolbar input {{
    padding: 4px 8px;
    border: 1px solid var(--border);
    border-radius: 6px;
    font-size: 13px;
  }}
  .container {{
    max-width: 880px;
    margin: 0 auto;
    padding: 24px 16px 96px;
  }}
  .msg {{
    border: 1px solid var(--border);
    border-radius: 12px;
    margin: 16px 0;
    padding: 16px 18px;
    background: var(--user-bg);
  }}
  .msg.assistant {{
    background: var(--assistant-bg);
  }}
  .msg .meta {{
    font-size: 12px;
    color: var(--muted);
    margin-bottom: 8px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }}
  .msg .meta .role {{
    font-weight: 600;
    color: var(--text);
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  .msg .meta .tag {{
    background: #eef1f5;
    border-radius: 4px;
    padding: 1px 6px;
  }}
  .msg .meta .phase-draft     {{ background: #e6f4ea; color: #1a7f37; }}
  .msg .meta .phase-critique  {{ background: #fff8c5; color: #9a6700; }}
  .msg .meta .phase-revise    {{ background: #ddf4ff; color: #0969da; }}
  .msg .body {{
    font-size: 15px;
  }}
  .msg .body pre {{
    background: var(--code-bg);
    padding: 12px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 13px;
  }}
  .msg .body code {{
    background: var(--code-bg);
    padding: 1px 4px;
    border-radius: 4px;
    font-size: 13px;
  }}
  .msg .body pre code {{
    background: transparent;
    padding: 0;
  }}
  .msg .body table {{
    border-collapse: collapse;
    margin: 8px 0;
  }}
  .msg .body th, .msg .body td {{
    border: 1px solid var(--border);
    padding: 6px 10px;
    font-size: 13px;
  }}
  .msg .body th {{
    background: #f0f3f6;
  }}
  .msg .body a {{ color: var(--link); }}
  .msg.hidden {{ display: none; }}
  .iter-divider {{
    margin: 32px 0 8px;
    padding: 8px 12px;
    background: #1f2328;
    color: #fff;
    border-radius: 8px;
    font-weight: 600;
    font-size: 14px;
  }}
</style>
</head>
<body>
<div class="toolbar">
  <h1>ADD 3.0 Agent — Conversation Log</h1>
  <span class="stat">Total turns: {turn_count}</span>
  <span class="stat">Total messages: {msg_count}</span>
  <span class="stat">Tokens (prompt+completion): {total_tokens}</span>
  <label>Filter iter:
    <select id="filter-iter">
      <option value="">All</option>
      {iter_options}
    </select>
  </label>
  <label>Filter phase:
    <select id="filter-phase">
      <option value="">All</option>
      <option value="draft">draft</option>
      <option value="critique">critique</option>
      <option value="revise">revise</option>
    </select>
  </label>
</div>

<div class="container" id="conv">
{messages_html}
</div>

<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
<script>
  // 把每个 .body 的原始 markdown 渲染掉
  document.querySelectorAll('.msg .body').forEach(el => {{
    const raw = el.getAttribute('data-md');
    if (raw === null) return;
    el.innerHTML = marked.parse(raw, {{ breaks: false, gfm: true }});
  }});
  // 把 ```mermaid 代码块替换成 .mermaid 容器
  document.querySelectorAll('.msg .body pre > code.language-mermaid').forEach(code => {{
    const div = document.createElement('div');
    div.className = 'mermaid';
    div.textContent = code.textContent;
    code.parentElement.replaceWith(div);
  }});
  mermaid.initialize({{ startOnLoad: true, securityLevel: 'loose' }});

  // 过滤
  const iterSel = document.getElementById('filter-iter');
  const phaseSel = document.getElementById('filter-phase');
  function applyFilter() {{
    const it = iterSel.value;
    const ph = phaseSel.value;
    document.querySelectorAll('.msg').forEach(el => {{
      const okIt = !it || el.dataset.iter === it;
      const okPh = !ph || el.dataset.phase === ph;
      el.classList.toggle('hidden', !(okIt && okPh));
    }});
  }}
  iterSel.addEventListener('change', applyFilter);
  phaseSel.addEventListener('change', applyFilter);
</script>
</body>
</html>
"""


def render_message(rec: dict) -> str:
    role = rec.get("role", "")
    phase = rec.get("phase", "")
    iter_n = rec.get("iter", "")
    step = rec.get("step", "")
    turn = rec.get("turn", "")
    ts = rec.get("ts", "")
    usage = rec.get("usage") or {}
    content = rec.get("content", "") or ""
    content = sanitize_mermaid(content)

    usage_html = ""
    if usage:
        usage_html = (
            f'<span class="tag">tokens p={usage.get("prompt", 0)} '
            f'c={usage.get("completion", 0)}</span>'
        )

    meta = (
        f'<div class="meta">'
        f'<span class="role">{escape(role)}</span>'
        f'<span class="tag">turn {turn}</span>'
        f'<span class="tag">iter {iter_n}</span>'
        f'<span class="tag">step {step}</span>'
        f'<span class="tag phase-{escape(phase)}">{escape(phase)}</span>'
        f'<span class="tag">{escape(ts)}</span>'
        f"{usage_html}"
        f"</div>"
    )

    body = f'<div class="body" data-md="{escape(content)}"></div>'

    return (
        f'<div class="msg {escape(role)}" data-iter="{iter_n}" '
        f'data-step="{step}" data-phase="{escape(phase)}">'
        f"{meta}{body}</div>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        default="output/conversation-log.jsonl",
        help="Path to conversation-log.jsonl",
    )
    parser.add_argument(
        "--output",
        default="output/conversation-log.html",
        help="Path to write HTML file",
    )
    args = parser.parse_args()

    src = Path(args.input)
    if not src.exists():
        raise SystemExit(f"[error] input not found: {src}")

    records = []
    with src.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"[warn] skip invalid line: {e}")

    iters = sorted({str(r.get("iter")) for r in records if r.get("iter") is not None})
    iter_options = "\n".join(
        f'<option value="{i}">iter {i}</option>' for i in iters
    )

    parts = []
    last_iter = None
    for rec in records:
        cur_iter = rec.get("iter")
        if cur_iter != last_iter:
            parts.append(
                f'<div class="iter-divider">Iteration {cur_iter}</div>'
            )
            last_iter = cur_iter
        parts.append(render_message(rec))

    total_tokens = sum(
        (r.get("usage") or {}).get("prompt", 0)
        + (r.get("usage") or {}).get("completion", 0)
        for r in records
    )
    turn_count = len({r.get("turn") for r in records if r.get("turn") is not None})

    html = HTML_TEMPLATE.format(
        title="ADD Agent Conversation Log",
        turn_count=turn_count,
        msg_count=len(records),
        total_tokens=total_tokens,
        iter_options=iter_options,
        messages_html="\n".join(parts),
    )

    dst = Path(args.output)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(html, encoding="utf-8")
    print(f"[ok] wrote {dst} ({dst.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
