"""
Render crisp, publication-grade A4 PDF (`report_v17_survey.pdf`) directly from
`nand_survey_batch.json` + all 10 high-DPI PNG figures using Playwright Chromium.
"""
import base64
import html
import json
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
BATCH_JSON = os.path.join(SCRATCH, "nand_survey_batch.json")
OUT_HTML = os.path.join(SCRATCH, "report_v17_survey.html")
OUT_PDF = os.path.join(SCRATCH, "report_v17_survey.pdf")

FIG_ANCHORS = [
    ("介质/整盘读时延的“双轨分叉”演进曲线：", "fig1_bandwidth_latency.png"),
    ("物理擦除块“128 倍膨胀”的隐性代价：", "fig2_iops_endurance.png"),
    ("之间的包含关系与最小操作粒度：", "survey_fig3_nand_hierarchy.png"),
    ("“读写擦千倍不对称”的根源：", "survey_fig4_nand_rwe_ops.png"),
    ("与小数据稀疏读取壁垒五大工程难点：", "survey_fig3_nand_first_principles.png"),
    ("四阶段的耗时压缩以及六大硬件降延杠杆：", "fig1_tr_mechanism.png"),
    ("与“后端真实介质落盘”的巨大落差：", "fig_4k_breakdown.png"),
    ("实测水位与单次读请求的时延预算阶梯：", "fig5_tail_latency.png"),
    ("单位成本区间以及“成本–时延”帕累托边界：", "fig4_cost_latency.png"),
    ("的四维学术研究全景与代表论文矩阵：", "fig7_llm_nand_landscape.png"),
    ("四级介质的差异化改造阶梯。", "survey_fig8_media_physics.png"),
    ("端侧 3D 堆叠 zNAND-O 双轨架构：", "survey_fig8_samsung_znand.png"),
    ("通用 SSD 四大代际及标志性研究节点：", "survey_fig10_ssd_arch_history.png"),
]

def img_tag(filename):
    path = os.path.join(SCRATCH, filename)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f'<div class="fig-wrap"><img src="data:image/png;base64,{b64}" /></div>'

def esc(s):
    return html.escape(s).replace("\n", "<br/>")

ops = json.load(open(BATCH_JSON, encoding="utf-8"))
inserted_figs = set()
parts = []
in_ul = False

def close_ul():
    global in_ul
    if in_ul:
        parts.append("</ul>")
        in_ul = False

for op in ops:
    kind = op.get("op")
    if kind == "document-style":
        continue

    is_bullet = bool(op.get("bullet_preset"))
    if not is_bullet:
        close_ul()

    if kind == "heading":
        lvl = int(op.get("level", "2"))
        tag = f"h{min(max(lvl, 1), 4)}"
        parts.append(f"<{tag}>{esc(op['text'])}</{tag}>")
    elif kind == "horizontal-rule":
        parts.append("<hr/>")
    elif kind == "append":
        txt = op.get("text", "")
        styles = []
        if op.get("bold"):
            styles.append("font-weight:700")
        if op.get("italic"):
            styles.append("font-style:italic")
        if op.get("text_color"):
            styles.append(f"color:{op['text_color']}")
        if op.get("font_size"):
            styles.append(f"font-size:{op['font_size']}pt")
        if op.get("alignment") == "CENTER":
            styles.append("text-align:center")
        st = f' style="{";".join(styles)}"' if styles else ""
        parts.append(f"<p{st}>{esc(txt)}</p>")
        for anchor, fn in FIG_ANCHORS:
            if anchor in txt and fn not in inserted_figs:
                parts.append(img_tag(fn))
                inserted_figs.add(fn)
    elif kind == "rich-text":
        runs_html = []
        plain = ""
        for r in op.get("runs", []):
            rt = r.get("text", "")
            plain += rt
            rs = []
            if r.get("bold"):
                rs.append("font-weight:700")
            if r.get("italic"):
                rs.append("font-style:italic")
            if r.get("text_color"):
                rs.append(f"color:{r['text_color']}")
            if rs:
                runs_html.append(f'<span style="{";".join(rs)}">{esc(rt)}</span>')
            else:
                runs_html.append(esc(rt))
        inner = "".join(runs_html)
        if is_bullet:
            if not in_ul:
                parts.append("<ul>")
                in_ul = True
            parts.append(f"<li>{inner}</li>")
        elif op.get("paragraph_bg_color"):
            bg = op["paragraph_bg_color"]
            fs = op.get("font_size", 9.6)
            parts.append(f'<div class="callout" style="background:{bg};font-size:{fs}pt">{inner}</div>')
        else:
            fs = op.get("font_size")
            st = f' style="font-size:{fs}pt"' if fs else ""
            parts.append(f"<p{st}>{inner}</p>")
        for anchor, fn in FIG_ANCHORS:
            if anchor in plain and fn not in inserted_figs:
                close_ul()
                parts.append(img_tag(fn))
                inserted_figs.add(fn)
    elif kind == "insert-table":
        rows = op["table_data"]
        fs = op.get("table_font_size", 7.8)
        t = [f'<table style="font-size:{fs}pt">']
        if rows:
            t.append("<thead><tr>" + "".join(f"<th>{esc(c)}</th>" for c in rows[0]) + "</tr></thead>")
            t.append("<tbody>")
            for row in rows[1:]:
                t.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
            t.append("</tbody>")
        t.append("</table>")
        parts.append("".join(t))

close_ul()
assert len(inserted_figs) == 13, f"Expected 10 figures inserted, got {len(inserted_figs)}: {inserted_figs}"

doc_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>超低时延与主流 3D NAND 闪存介质技术综述（Survey v17）</title>
<style>
  @page {{
    size: A4;
    margin: 15mm 14mm 16mm 14mm;
    @bottom-center {{
      content: "Page " counter(page) " / " counter(pages);
      font-size: 8pt;
      color: #6b7280;
    }}
  }}
  body {{
    font-family: "Noto Sans CJK SC", "WenQuanYi Micro Hei", "PingFang SC", "Roboto", sans-serif;
    font-size: 9.6pt;
    line-height: 1.52;
    color: #202124;
    margin: 0;
  }}
  h1 {{ font-size: 18pt; color: #1a73e8; margin: 0 0 6pt 0; line-height: 1.28; }}
  h2 {{ font-size: 13.5pt; color: #1a73e8; margin: 14pt 0 5pt 0; border-bottom: 1px solid #d2e3fc; padding-bottom: 2pt; page-break-after: avoid; }}
  h3 {{ font-size: 11pt; color: #065A82; margin: 10pt 0 4pt 0; page-break-after: avoid; }}
  h4 {{ font-size: 9.8pt; color: #174ea6; margin: 8pt 0 3pt 0; page-break-after: avoid; }}
  p {{ margin: 0 0 5pt 0; text-align: justify; }}
  ul {{ margin: 2pt 0 6pt 16pt; padding: 0; }}
  li {{ margin: 0 0 3pt 0; text-align: justify; }}
  hr {{ border: none; border-top: 1px solid #dadce0; margin: 8pt 0; }}
  .callout {{
    padding: 7pt 10pt;
    border-radius: 5px;
    border-left: 3.5px solid #1a73e8;
    margin: 6pt 0 8pt 0;
    line-height: 1.48;
    page-break-inside: avoid;
  }}
  .fig-wrap {{
    text-align: center;
    margin: 7pt 0 9pt 0;
    page-break-inside: avoid;
  }}
  .fig-wrap img {{
    max-width: 100%;
    height: auto;
    border: 0.5px solid #e0e0e0;
    border-radius: 4px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 5pt 0 9pt 0;
    line-height: 1.35;
  }}
  th, td {{
    border: 0.5pt solid #dadce0;
    padding: 3.5pt 4.5pt;
    vertical-align: top;
    word-break: break-word;
  }}
  thead th {{
    background: #e8f0fe;
    color: #1a73e8;
    font-weight: 700;
    text-align: left;
  }}
  tr {{ page-break-inside: avoid; }}
</style>
</head>
<body>
{"".join(parts)}
</body>
</html>"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(doc_html)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file://{OUT_HTML}", wait_until="networkidle")
    page.pdf(
        path=OUT_PDF,
        format="A4",
        print_background=True,
        margin={"top": "15mm", "right": "14mm", "bottom": "16mm", "left": "14mm"},
    )
    browser.close()

sz = os.path.getsize(OUT_PDF) / (1024 * 1024)
print(f"RENDERED PDF SUCCESS: {OUT_PDF} ({sz:.2f} MB, 13 figures embedded)")
