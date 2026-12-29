"""Self-contained interactive obsidian-slate glass Mind Map viewer (no external CDNs)."""

from __future__ import annotations

import html
import json
from typing import Any

BRANCH_PALETTE: dict[str, dict[str, str]] = {
    "orange": {"stroke": "#f07845", "bg": "rgba(240, 120, 69, 0.14)", "border": "rgba(240, 120, 69, 0.48)", "dot": "#fb923c"},
    "cyan": {"stroke": "#38bdf8", "bg": "rgba(56, 189, 248, 0.13)", "border": "rgba(56, 189, 248, 0.45)", "dot": "#7dd3fc"},
    "emerald": {"stroke": "#34d399", "bg": "rgba(52, 211, 153, 0.13)", "border": "rgba(52, 211, 153, 0.44)", "dot": "#6ee7b7"},
    "amber": {"stroke": "#f59e0b", "bg": "rgba(245, 158, 11, 0.13)", "border": "rgba(245, 158, 11, 0.46)", "dot": "#fcd34d"},
    "violet": {"stroke": "#a78bfa", "bg": "rgba(167, 139, 250, 0.14)", "border": "rgba(167, 139, 250, 0.46)", "dot": "#c4b5fd"},
    "rose": {"stroke": "#fb7185", "bg": "rgba(251, 113, 133, 0.13)", "border": "rgba(251, 113, 133, 0.45)", "dot": "#fda4af"},
}
PALETTE_ORDER = list(BRANCH_PALETTE.keys())


def _safe_text(val: Any, fallback: str = "") -> str:
    txt = str(val if val is not None else fallback).strip()
    return txt or fallback


def _normalize_data(data: dict[str, Any]) -> dict[str, Any]:
    raw_root = data.get("root") if isinstance(data, dict) else {}
    if isinstance(raw_root, dict):
        root = {
            "label": _safe_text(raw_root.get("label"), "Study Topic"),
            "note": _safe_text(raw_root.get("note"), ""),
        }
    else:
        root = {"label": _safe_text(raw_root, "Study Topic"), "note": ""}

    branches: list[dict[str, Any]] = []
    raw_branches = data.get("branches") if isinstance(data, dict) else []
    if isinstance(raw_branches, list):
        for idx, b in enumerate(raw_branches[:6]):
            if not isinstance(b, dict):
                continue
            color_key = _safe_text(b.get("color"), "").lower()
            if color_key not in BRANCH_PALETTE:
                color_key = PALETTE_ORDER[idx % len(PALETTE_ORDER)]
            children: list[dict[str, str]] = []
            raw_children = b.get("children", [])
            if isinstance(raw_children, list):
                for ch in raw_children[:4]:
                    if isinstance(ch, dict):
                        lbl = _safe_text(ch.get("label"))
                        if lbl:
                            children.append({"label": lbl, "note": _safe_text(ch.get("note"))})
                    elif isinstance(ch, str) and ch.strip():
                        children.append({"label": ch.strip(), "note": ""})
            branches.append(
                {
                    "label": _safe_text(b.get("label"), f"Branch {idx + 1}"),
                    "note": _safe_text(b.get("note")),
                    "color": color_key,
                    "children": children,
                }
            )
    if not branches:
        branches = [{"label": "Core Concept", "note": root["note"], "color": "orange", "children": []}]
    return {"root": root, "branches": branches}


def mindmap_to_markdown(data: dict[str, Any]) -> str:
    """Converts a mind-map hierarchy into clean, copy-friendly Markdown outline text."""
    norm = _normalize_data(data)
    lines = [f"# {norm['root']['label']}"]
    if norm["root"]["note"]:
        lines.append(f"> {norm['root']['note']}")
    lines.append("")
    for branch in norm["branches"]:
        note_part = f" — {branch['note']}" if branch["note"] else ""
        lines.append(f"- **{branch['label']}**{note_part}")
        for child in branch["children"]:
            c_note = f" — {child['note']}" if child["note"] else ""
            lines.append(f"  - {child['label']}{c_note}")
    return "\n".join(lines) + "\n"


def _wrap_svg_label(text: str, max_chars: int = 20, max_lines: int = 2) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    cur = ""
    for w in words:
        nxt = f"{cur} {w}".strip()
        if len(nxt) <= max_chars or not cur:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines - 1:
                break
    consumed = sum(len(ln.split()) for ln in lines)
    rest = " ".join(words[consumed:])
    if rest:
        if len(rest) > max_chars + 2:
            rest = rest[: max_chars - 1].rstrip() + "…"
        lines.append(rest)
    return lines[:max_lines]


def mindmap_to_svg(data: dict[str, Any]) -> str:
    """Exports a clean, self-contained dark-slate SVG mind map with escaped Unicode labels."""
    norm = _normalize_data(data)
    branches = norm["branches"]
    mid = (len(branches) + 1) // 2
    left_branches = branches[:mid]
    right_branches = branches[mid:]

    row_gap = 46
    branch_pad = 24
    root_w, root_h = 196, 68
    b_w, b_h = 172, 46
    c_w, c_h = 166, 36
    font_family = (
        "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, "
        "Noto Sans Telugu, Noto Sans Devanagari, Noto Sans Tamil, "
        "Noto Sans Kannada, Noto Sans Malayalam, Noto Sans Bengali, "
        "Noto Sans Gujarati, Noto Sans Gurmukhi, Noto Sans Oriya, sans-serif"
    )

    def side_height(side: list[dict[str, Any]]) -> int:
        total = 0
        for b in side:
            n = max(1, len(b["children"]))
            total += n * row_gap + branch_pad
        return max(total, 140)

    canvas_h = max(440, max(side_height(left_branches), side_height(right_branches)) + 80)
    canvas_w = 1160
    root_x = (canvas_w - root_w) / 2
    root_y = (canvas_h - root_h) / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas_w} {canvas_h}" width="{canvas_w}" height="{canvas_h}">',
        '<defs>',
        '<linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">',
        '<stop offset="0%" stop-color="#11151d"/>',
        '<stop offset="100%" stop-color="#0b0d12"/>',
        '</linearGradient>',
        '</defs>',
        f'<rect width="{canvas_w}" height="{canvas_h}" rx="18" fill="url(#bgGrad)"/>',
    ]

    def draw_text(x: float, y: float, lines: list[str], fill: str, size: int, weight: int) -> None:
        line_h = size * 1.25
        start_y = y - ((len(lines) - 1) * line_h) / 2
        for i, ln in enumerate(lines):
            parts.append(
                f'<text x="{x:.1f}" y="{(start_y + i * line_h):.1f}" text-anchor="middle" '
                f'dominant-baseline="middle" fill="{fill}" font-family="{html.escape(font_family)}" '
                f'font-size="{size}" font-weight="{weight}">{html.escape(ln)}</text>'
            )

    def render_side(side: list[dict[str, Any]], direction: int) -> None:
        total_h = side_height(side)
        cur_y = (canvas_h - total_h) / 2 + 12
        for b in side:
            pal = BRANCH_PALETTE[b["color"]]
            children = b["children"]
            group_h = max(1, len(children)) * row_gap
            by = cur_y + (group_h - b_h) / 2
            bx = root_x - 224 if direction < 0 else root_x + root_w + 52

            # Curve root -> branch
            rx1 = root_x if direction < 0 else root_x + root_w
            ry1 = root_y + root_h / 2
            bx1 = bx + b_w if direction < 0 else bx
            by1 = by + b_h / 2
            cx = (rx1 + bx1) / 2
            parts.append(
                f'<path d="M {rx1:.1f} {ry1:.1f} C {cx:.1f} {ry1:.1f}, {cx:.1f} {by1:.1f}, {bx1:.1f} {by1:.1f}" '
                f'fill="none" stroke="{pal["stroke"]}" stroke-width="2" stroke-opacity="0.72"/>'
            )

            # Branch node
            parts.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{b_w}" height="{b_h}" rx="10" '
                f'fill="#161b24" stroke="{pal["stroke"]}" stroke-width="1.35" stroke-opacity="0.8"/>'
            )
            draw_text(bx + b_w / 2, by + b_h / 2, _wrap_svg_label(b["label"], 18, 2), "#f8fafc", 12, 600)

            # Children
            for ci, ch in enumerate(children):
                cy_top = cur_y + ci * row_gap + (row_gap - c_h) / 2
                cx_box = bx - 196 if direction < 0 else bx + b_w + 30
                p1x = bx if direction < 0 else bx + b_w
                p2x = cx_box + c_w if direction < 0 else cx_box
                p2y = cy_top + c_h / 2
                mid_x = (p1x + p2x) / 2
                parts.append(
                    f'<path d="M {p1x:.1f} {by1:.1f} C {mid_x:.1f} {by1:.1f}, {mid_x:.1f} {p2y:.1f}, {p2x:.1f} {p2y:.1f}" '
                    f'fill="none" stroke="{pal["stroke"]}" stroke-width="1.25" stroke-opacity="0.45"/>'
                )
                parts.append(
                    f'<rect x="{cx_box:.1f}" y="{cy_top:.1f}" width="{c_w}" height="{c_h}" rx="8" '
                    f'fill="#11151d" stroke="{pal["stroke"]}" stroke-width="1" stroke-opacity="0.38"/>'
                )
                draw_text(cx_box + c_w / 2, p2y, _wrap_svg_label(ch["label"], 20, 1), "#cbd5e1", 11, 500)

            cur_y += group_h + branch_pad

    render_side(left_branches, -1)
    render_side(right_branches, 1)

    # Root node drawn last on top
    parts.append(
        f'<rect x="{root_x:.1f}" y="{root_y:.1f}" width="{root_w}" height="{root_h}" rx="14" '
        f'fill="#1b2130" stroke="#f07845" stroke-width="1.8"/>'
    )
    draw_text(root_x + root_w / 2, root_y + root_h / 2, _wrap_svg_label(norm["root"]["label"], 18, 2), "#ffffff", 14, 700)
    parts.append("</svg>")
    return "\n".join(parts)


def render_mindmap_html(data: dict[str, Any]) -> str:
    """Builds the standalone interactive HTML/CSS/SVG Mind Map document for st.components.v1.html."""
    norm = _normalize_data(data)
    # Escape closing script tag sequence so JSON embedded in <script> cannot break out
    payload_json = json.dumps(norm, ensure_ascii=False).replace("</", "<\\/")
    palette_json = json.dumps(BRANCH_PALETTE)
    root_title = html.escape(norm["root"]["label"])
    root_note = html.escape(norm["root"]["note"] or "Click any branch to expand/collapse or inspect details.")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    background: #0d1017;
    color: #f1f5f9;
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI",
      "Noto Sans Telugu", "Noto Sans Devanagari", "Noto Sans Tamil",
      "Noto Sans Kannada", "Noto Sans Malayalam", "Noto Sans Bengali",
      "Noto Sans Gujarati", "Noto Sans Gurmukhi", "Noto Sans Oriya", system-ui, sans-serif;
    overflow: hidden;
  }}
  .mm-shell {{
    display: flex;
    flex-direction: column;
    width: 100%;
    height: 100%;
    background:
      radial-gradient(60% 50% at 50% 45%, rgba(240, 120, 69, 0.06), transparent 70%),
      linear-gradient(180deg, #11151d 0%, #0b0d12 100%);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 14px;
    overflow: hidden;
  }}
  .mm-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 12px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(255, 255, 255, 0.025);
    flex-shrink: 0;
  }}
  .mm-title {{
    font-size: 12px;
    font-weight: 600;
    color: #e2e8f0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .mm-tools {{
    display: flex;
    align-items: center;
    gap: 4px;
    flex-shrink: 0;
  }}
  .mm-btn {{
    background: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.13);
    color: #e2e8f0;
    border-radius: 7px;
    padding: 4px 9px;
    font-size: 11px;
    font-weight: 500;
    cursor: pointer;
    min-height: 28px;
    transition: background 140ms ease, border-color 140ms ease;
  }}
  .mm-btn:hover {{ background: rgba(255, 255, 255, 0.12); border-color: rgba(255, 255, 255, 0.24); }}
  .mm-btn:focus-visible {{ outline: 2px solid #f07845; outline-offset: 1px; }}

  /* Desktop interactive canvas */
  .mm-canvas {{
    position: relative;
    flex: 1 1 auto;
    overflow: auto;
    padding: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .mm-stage {{
    position: relative;
    transform-origin: center center;
    transition: transform 160ms ease;
  }}
  .mm-svg {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }}
  .mm-node {{
    position: absolute;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    border-radius: 10px;
    padding: 6px 10px;
    font-size: 12px;
    line-height: 1.25;
    cursor: pointer;
    user-select: none;
    transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
    border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(22, 27, 36, 0.92);
    color: #e2e8f0;
  }}
  .mm-node:hover {{ transform: translateY(-1px); box-shadow: 0 8px 20px rgba(0,0,0,0.4); }}
  .mm-node:focus-visible {{ outline: 2px solid #f07845; outline-offset: 2px; }}
  .mm-node.selected {{ box-shadow: 0 0 0 2px rgba(240, 120, 69, 0.65), 0 8px 24px rgba(0,0,0,0.5); }}
  .mm-root {{
    background: linear-gradient(180deg, rgba(31, 38, 52, 0.98) 0%, rgba(20, 24, 34, 0.98) 100%);
    border: 1.5px solid #f07845;
    font-size: 13.5px;
    font-weight: 700;
    color: #ffffff;
    border-radius: 14px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 12px 30px rgba(0,0,0,0.5);
  }}
  .mm-branch {{ font-weight: 600; font-size: 12px; }}
  .mm-child {{ font-weight: 500; font-size: 11px; color: #cbd5e1; border-radius: 8px; padding: 5px 8px; }}
  .mm-count {{
    display: inline-block;
    margin-left: 5px;
    font-size: 9.5px;
    padding: 1px 5px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.12);
    color: #f8fafc;
    vertical-align: middle;
  }}

  /* Mobile collapsible vertical tree */
  .mm-tree {{
    display: none;
    flex: 1 1 auto;
    overflow-y: auto;
    overflow-x: hidden;
    padding: 12px;
    gap: 8px;
    flex-direction: column;
  }}
  .mt-root {{
    padding: 10px 12px;
    border-radius: 12px;
    background: rgba(240, 120, 69, 0.14);
    border: 1px solid rgba(240, 120, 69, 0.55);
    font-weight: 700;
    font-size: 14px;
    color: #fff;
    cursor: pointer;
  }}
  .mt-branch {{
    border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    background: rgba(22, 27, 36, 0.85);
    overflow: hidden;
  }}
  .mt-branch-btn {{
    width: 100%;
    text-align: left;
    background: transparent;
    border: none;
    color: #f8fafc;
    padding: 11px 12px;
    font-size: 13px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    cursor: pointer;
    min-height: 44px;
  }}
  .mt-dot {{ width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-right: 7px; display: inline-block; }}
  .mt-children {{
    padding: 0 10px 10px 16px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
  }}
  .mt-child {{
    margin-top: 6px;
    width: 100%;
    text-align: left;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 8px;
    padding: 8px 10px;
    color: #e2e8f0;
    font-size: 12.5px;
    cursor: pointer;
    min-height: 38px;
  }}
  .mt-child-note {{ font-size: 11px; color: #94a3b8; margin-top: 2px; line-height: 1.35; }}

  /* Bottom inspector bar */
  .mm-foot {{
    padding: 8px 12px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    background: rgba(10, 12, 18, 0.92);
    font-size: 11.5px;
    line-height: 1.4;
    color: #cbd5e1;
    display: flex;
    align-items: center;
    gap: 8px;
    flex-shrink: 0;
  }}
  .mm-foot-tag {{
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #f07845;
    padding: 2px 6px;
    border-radius: 5px;
    background: rgba(240, 120, 69, 0.14);
    border: 1px solid rgba(240, 120, 69, 0.35);
    flex-shrink: 0;
  }}

  @media (max-width: 640px) {{
    .mm-canvas {{ display: none; }}
    .mm-tree {{ display: flex; }}
    .mm-tools {{ display: none; }}
    .mm-btn {{ min-height: 36px; }}
  }}
</style>
</head>
<body>
<div class="mm-shell">
  <div class="mm-head">
    <div class="mm-title">{root_title}</div>
    <div class="mm-tools">
      <button class="mm-btn" id="zoomOut" type="button" aria-label="Zoom out">−</button>
      <button class="mm-btn" id="zoomFit" type="button" aria-label="Fit mind map">Fit</button>
      <button class="mm-btn" id="zoomIn" type="button" aria-label="Zoom in">+</button>
    </div>
  </div>

  <div class="mm-canvas" id="canvas">
    <div class="mm-stage" id="stage"></div>
  </div>
  <div class="mm-tree" id="tree"></div>

  <div class="mm-foot" id="inspector" role="status" aria-live="polite">
    <span class="mm-foot-tag" id="inspTag">Root</span>
    <span id="inspText">{root_note}</span>
  </div>
</div>

<script>
const DATA = {payload_json};
const PALETTE = {palette_json};
const collapsed = new Set();
let zoom = 1;
let selectedId = "root";

const stage = document.getElementById("stage");
const canvas = document.getElementById("canvas");
const tree = document.getElementById("tree");
const inspTag = document.getElementById("inspTag");
const inspText = document.getElementById("inspText");

function setInspector(tag, text, id) {{
  selectedId = id;
  inspTag.textContent = tag;
  inspText.textContent = text || "No extra note recorded for this node.";
  document.querySelectorAll(".mm-node.selected").forEach((n) => n.classList.remove("selected"));
  const target = document.querySelector(`[data-node-id="${{id}}"]`);
  if (target) target.classList.add("selected");
}}

function renderDesktop() {{
  stage.innerHTML = "";
  const branches = DATA.branches || [];
  const mid = Math.ceil(branches.length / 2);
  const left = branches.slice(0, mid);
  const right = branches.slice(mid);

  const rowGap = 44;
  const branchPad = 20;
  const rootW = 184, rootH = 62;
  const bW = 156, bH = 44;
  const cW = 152, cH = 34;

  function sideH(list) {{
    return Math.max(150, list.reduce((sum, b, idx) => {{
      const realIdx = list === left ? idx : mid + idx;
      const count = collapsed.has(realIdx) ? 1 : Math.max(1, (b.children || []).length);
      return sum + count * rowGap + branchPad;
    }}, 0));
  }}

  const totalW = 1040;
  const totalH = Math.max(380, Math.max(sideH(left), sideH(right)) + 56);
  const rootX = (totalW - rootW) / 2;
  const rootY = (totalH - rootH) / 2;

  stage.style.width = totalW + "px";
  stage.style.height = totalH + "px";

  const svgNS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(svgNS, "svg");
  svg.setAttribute("class", "mm-svg");
  svg.setAttribute("viewBox", `0 0 ${{totalW}} ${{totalH}}`);
  stage.appendChild(svg);

  function addCurve(x1, y1, x2, y2, stroke, width, opacity) {{
    const path = document.createElementNS(svgNS, "path");
    const mx = (x1 + x2) / 2;
    path.setAttribute("d", `M ${{x1}} ${{y1}} C ${{mx}} ${{y1}}, ${{mx}} ${{y2}}, ${{x2}} ${{y2}}`);
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", stroke);
    path.setAttribute("stroke-width", width);
    path.setAttribute("stroke-opacity", opacity);
    svg.appendChild(path);
  }}

  function placeNode(cls, id, x, y, w, h, label, pal, extraCount, onClick) {{
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "mm-node " + cls + (selectedId === id ? " selected" : "");
    btn.dataset.nodeId = id;
    btn.style.left = x + "px";
    btn.style.top = y + "px";
    btn.style.width = w + "px";
    btn.style.height = h + "px";
    if (pal) {{
      btn.style.borderColor = pal.border;
      btn.style.background = cls.includes("branch") ? pal.bg : "rgba(18, 22, 31, 0.90)";
    }}
    const txt = document.createElement("span");
    txt.textContent = label;
    btn.appendChild(txt);
    if (extraCount > 0) {{
      const badge = document.createElement("span");
      badge.className = "mm-count";
      badge.textContent = "+" + extraCount;
      btn.appendChild(badge);
    }}
    btn.addEventListener("click", onClick);
    stage.appendChild(btn);
  }}

  function renderSide(list, dir) {{
    const sh = sideH(list);
    let cy = (totalH - sh) / 2 + 10;
    list.forEach((b, localIdx) => {{
      const realIdx = list === left ? localIdx : mid + localIdx;
      const pal = PALETTE[b.color] || PALETTE.orange;
      const isCol = collapsed.has(realIdx);
      const kids = isCol ? [] : (b.children || []);
      const groupH = Math.max(1, kids.length) * rowGap;
      const bx = dir < 0 ? rootX - 200 : rootX + rootW + 44;
      const by = cy + (groupH - bH) / 2;

      const rx1 = dir < 0 ? rootX : rootX + rootW;
      const ry1 = rootY + rootH / 2;
      const bx1 = dir < 0 ? bx + bW : bx;
      const by1 = by + bH / 2;
      addCurve(rx1, ry1, bx1, by1, pal.stroke, "2", "0.75");

      placeNode(
        "mm-branch",
        "b-" + realIdx,
        bx, by, bW, bH,
        b.label, pal,
        isCol ? (b.children || []).length : 0,
        () => {{
          if ((b.children || []).length > 0) {{
            if (collapsed.has(realIdx)) collapsed.delete(realIdx);
            else collapsed.add(realIdx);
          }}
          setInspector(b.label, b.note || "Click again to expand or collapse sub-nodes.", "b-" + realIdx);
          renderDesktop();
        }}
      );

      kids.forEach((ch, ci) => {{
        const cTop = cy + ci * rowGap + (rowGap - cH) / 2;
        const cx = dir < 0 ? bx - 178 : bx + bW + 26;
        const p1x = dir < 0 ? bx : bx + bW;
        const p2x = dir < 0 ? cx + cW : cx;
        addCurve(p1x, by1, p2x, cTop + cH / 2, pal.stroke, "1.25", "0.45");
        placeNode(
          "mm-child",
          `c-${{realIdx}}-${{ci}}`,
          cx, cTop, cW, cH,
          ch.label, pal, 0,
          () => setInspector(ch.label, ch.note || b.note, `c-${{realIdx}}-${{ci}}`)
        );
      }});

      cy += groupH + branchPad;
    }});
  }}

  renderSide(left, -1);
  renderSide(right, 1);

  placeNode(
    "mm-root", "root", rootX, rootY, rootW, rootH, DATA.root.label, null, 0,
    () => setInspector("Root", DATA.root.note || "Click any branch to expand/collapse or inspect details.", "root")
  );

  fitZoomIfNeeded(totalW, totalH);
}}

function applyZoom() {{
  stage.style.transform = `scale(${{zoom.toFixed(2)}})`;
}}

function fitZoomIfNeeded(totalW, totalH) {{
  const rect = canvas.getBoundingClientRect();
  if (rect.width > 0 && rect.height > 0) {{
    const sx = (rect.width - 24) / totalW;
    const sy = (rect.height - 24) / totalH;
    zoom = Math.max(0.55, Math.min(1.0, Math.min(sx, sy)));
  }}
  applyZoom();
}}

function renderMobileTree() {{
  tree.innerHTML = "";
  const rootBtn = document.createElement("button");
  rootBtn.type = "button";
  rootBtn.className = "mt-root";
  rootBtn.textContent = DATA.root.label;
  rootBtn.addEventListener("click", () => setInspector("Root", DATA.root.note, "root"));
  tree.appendChild(rootBtn);

  (DATA.branches || []).forEach((b, idx) => {{
    const pal = PALETTE[b.color] || PALETTE.orange;
    const wrap = document.createElement("div");
    wrap.className = "mt-branch";
    wrap.style.borderColor = pal.border;

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "mt-branch-btn";
    const leftSpan = document.createElement("span");
    const dot = document.createElement("span");
    dot.className = "mt-dot";
    dot.style.background = pal.dot;
    leftSpan.appendChild(dot);
    leftSpan.appendChild(document.createTextNode(b.label));
    const chevron = document.createElement("span");
    chevron.textContent = collapsed.has(idx) ? "+" : "−";
    chevron.style.color = "#94a3b8";
    btn.appendChild(leftSpan);
    btn.appendChild(chevron);
    btn.addEventListener("click", () => {{
      if (collapsed.has(idx)) collapsed.delete(idx);
      else collapsed.add(idx);
      setInspector(b.label, b.note, "b-" + idx);
      renderMobileTree();
    }});
    wrap.appendChild(btn);

    if (!collapsed.has(idx) && (b.children || []).length > 0) {{
      const kidsWrap = document.createElement("div");
      kidsWrap.className = "mt-children";
      b.children.forEach((ch, ci) => {{
        const cBtn = document.createElement("button");
        cBtn.type = "button";
        cBtn.className = "mt-child";
        const cLbl = document.createElement("div");
        cLbl.textContent = ch.label;
        cLbl.style.fontWeight = "600";
        cBtn.appendChild(cLbl);
        if (ch.note) {{
          const cNote = document.createElement("div");
          cNote.className = "mt-child-note";
          cNote.textContent = ch.note;
          cBtn.appendChild(cNote);
        }}
        cBtn.addEventListener("click", () => setInspector(ch.label, ch.note || b.note, `c-${{idx}}-${{ci}}`));
        kidsWrap.appendChild(cBtn);
      }});
      wrap.appendChild(kidsWrap);
    }}
    tree.appendChild(wrap);
  }});
}}

document.getElementById("zoomOut").addEventListener("click", () => {{
  zoom = Math.max(0.45, zoom - 0.12);
  applyZoom();
}});
document.getElementById("zoomIn").addEventListener("click", () => {{
  zoom = Math.min(1.6, zoom + 0.12);
  applyZoom();
}});
document.getElementById("zoomFit").addEventListener("click", () => {{
  renderDesktop();
}});

renderDesktop();
renderMobileTree();
window.addEventListener("resize", () => {{
  if (window.innerWidth > 640) renderDesktop();
}});
</script>
</body>
</html>
"""
