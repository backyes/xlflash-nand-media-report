import math
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_fig4_cost.html")
OUT_PNG = os.path.join(SCRATCH, "fig4_cost_latency.png")

# ---------------- Panel A: Log-scale Horizontal Bar Chart ($/GB, Dec 2026) ----------------
# Log domain: $0.08/GB to $55/GB
LOG_A_MIN = math.log10(0.08)
LOG_A_MAX = math.log10(55.0)
A_LEFT = 152
A_RIGHT = 528
A_W = A_RIGHT - A_LEFT

def ax(val):
    return A_LEFT + (math.log10(val) - LOG_A_MIN) / (LOG_A_MAX - LOG_A_MIN) * A_W

rows_a = [
    # (label, sublabel, raw_mid, drv_lo, drv_hi, color, badge_text)
    ("3D QLC", "2Tb Die / 30TB+ eSSD", 0.12, 0.14, 0.16, "#5f6368", "~$0.15/GB ($151/TB)"),
    ("主流 3D TLC", "1Tb Die (1.0× 基准)", 0.14, 0.22, 0.32, "#1a73e8", "$0.22–$0.32/GB"),
    ("TLC 降维 pSLC", "3.0× TLC 裸片等效", 0.43, 0.60, 0.95, "#e37400", "$0.60–$0.95/GB"),
    ("XL-FLASH Gen 2", "MLC 256Gb (~2.2× TLC)", 0.33, 0.70, 1.10, "#00897b", "$0.70–$1.10/GB"),
    ("XL-FLASH Gen 3 / Z-NAND", "SLC 128Gb (3–4× TLC)", 0.55, 1.00, 1.80, "#d93025", "$1.00–$1.80/GB"),
    ("传统工控 SLC", "成熟制程 / 宽温长供", 1.40, 1.50, 4.00, "#7b1fa2", "$1.50–$4.00+/GB"),
    ("服务器 DDR4 RDIMM", "EOL 停产 · 翻新/库存为主", 31.0, 7.0, 12.0, "#8d6e63", "$7–$12/GB（裸片反贵于模组）"),
    ("服务器 DDR5 RDIMM", "2026 年底合约基准*", 26.0, 15.0, 25.0, "#37474f", "$15–$25/GB (现货更高)"),
    ("HBM3E / HBM4", "2026–2027 合约指引", None, 13.0, 36.0, "#202124", "$13–$36/GB"),
]

svg_a_parts = []
A_TOP = 26
ROW_H = 42
A_BOT = A_TOP + len(rows_a) * ROW_H

# Vertical log grid lines
ticks_a = [0.1, 0.3, 1.0, 3.0, 10.0, 30.0]
for t in ticks_a:
    x = ax(t)
    lbl = f"${t:g}"
    svg_a_parts.append(f'<line x1="{x:.1f}" y1="{A_TOP-6}" x2="{x:.1f}" y2="{A_BOT+2}" stroke="#e8eaed" stroke-width="1" stroke-dasharray="3,3"/>')
    svg_a_parts.append(f'<text x="{x:.1f}" y="{A_BOT+17}" text-anchor="middle" font-size="10" fill="#5f6368" font-family="Roboto, sans-serif">{lbl}</text>')

svg_a_parts.append(f'<line x1="{A_LEFT}" y1="{A_BOT+2}" x2="{A_RIGHT}" y2="{A_BOT+2}" stroke="#bdc1c6" stroke-width="1"/>')
svg_a_parts.append(f'<text x="{(A_LEFT+A_RIGHT)/2:.1f}" y="{A_BOT+33}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#3c4043">单位容量成本（美元 / GB，对数刻度，2026 年 12 月基准）</text>')

for i, (name, sub, raw_mid, d_lo, d_hi, col, txt) in enumerate(rows_a):
    y0 = A_TOP + i * ROW_H
    yc = y0 + 18
    # Row highlight for XL-FLASH Gen 3
    if "Gen 3" in name:
        svg_a_parts.append(f'<rect x="2" y="{y0+1}" width="{A_RIGHT-2}" height="{ROW_H-4}" rx="5" fill="#fce8e6" opacity="0.55"/>')
    elif i % 2 == 1:
        svg_a_parts.append(f'<rect x="2" y="{y0+1}" width="{A_RIGHT-2}" height="{ROW_H-4}" rx="4" fill="#fafbfc"/>')

    # Label
    weight = "700" if ("Gen 3" in name or "TLC" == name[-3:]) else "600"
    name_col = "#c5221f" if "Gen 3" in name else "#202124"
    svg_a_parts.append(f'<text x="{A_LEFT-8}" y="{y0+15}" text-anchor="end" font-size="11" font-weight="{weight}" fill="{name_col}">{name}</text>')
    svg_a_parts.append(f'<text x="{A_LEFT-8}" y="{y0+28}" text-anchor="end" font-size="9" fill="#5f6368">{sub}</text>')

    # Drive/Module bar from left axis to midpoint, plus range whisker [d_lo, d_hi]
    d_mid = math.sqrt(d_lo * d_hi)
    x_lo = ax(d_lo)
    x_hi = ax(d_hi)
    x_mid = ax(d_mid)

    # Bar up to d_lo (solid soft), range [d_lo, d_hi] solid vivid
    svg_a_parts.append(f'<rect x="{A_LEFT}" y="{y0+9}" width="{max(2, x_lo - A_LEFT):.1f}" height="14" rx="2" fill="{col}" opacity="0.28"/>')
    svg_a_parts.append(f'<rect x="{x_lo:.1f}" y="{y0+8}" width="{max(6, x_hi - x_lo):.1f}" height="16" rx="3" fill="{col}" opacity="0.92"/>')

    # Raw die marker (diamond) if applicable
    if raw_mid is not None:
        xr = ax(raw_mid)
        cy = y0 + 16
        svg_a_parts.append(
            f'<polygon points="{xr:.1f},{cy-5} {xr+5:.1f},{cy} {xr:.1f},{cy+5} {xr-5:.1f},{cy}" '
            f'fill="#ffffff" stroke="{col}" stroke-width="2"/>'
        )

    # Value text: place right of bar unless near right edge, then place left of d_lo
    if x_hi < A_RIGHT - 115:
        svg_a_parts.append(f'<text x="{x_hi+6:.1f}" y="{y0+20}" font-size="9.5" font-weight="700" fill="{col}" font-family="Roboto, Noto Sans CJK SC, sans-serif">{txt}</text>')
    else:
        svg_a_parts.append(f'<text x="{x_lo-6:.1f}" y="{y0+20}" text-anchor="end" font-size="9.5" font-weight="700" fill="{col}" font-family="Roboto, Noto Sans CJK SC, sans-serif">{txt}</text>')

# Legend inside Panel A top
svg_a_legend = f'''
  <g transform="translate({A_LEFT}, 6)">
    <rect x="0" y="0" width="12" height="10" rx="2" fill="#1a73e8" opacity="0.9"/>
    <text x="16" y="9" font-size="9.5" fill="#3c4043">企业级整盘 / 模组价格区间</text>
    <polygon points="164,0 169,5 164,10 159,5" fill="#ffffff" stroke="#1a73e8" stroke-width="2"/>
    <text x="174" y="9" font-size="9.5" fill="#3c4043">裸片 / Die 合约中位成本</text>
  </g>
'''

# ---------------- Panel B: Cost vs End-to-End Read Latency Pareto Scatter ----------------
# X: log10(latency_us) from 0.04 us to 300 us
# Y: log10(cost_per_GB) from $0.08/GB to $55/GB
B_LEFT = 52
B_RIGHT = 500
B_TOP = 26
B_BOT = A_BOT + 2
B_W = B_RIGHT - B_LEFT
B_H = B_BOT - B_TOP

LOG_BX_MIN = math.log10(0.035)
LOG_BX_MAX = math.log10(380.0)
LOG_BY_MIN = math.log10(0.085)
LOG_BY_MAX = math.log10(60.0)

def bx(lat):
    return B_LEFT + (math.log10(lat) - LOG_BX_MIN) / (LOG_BX_MAX - LOG_BX_MIN) * B_W

def by(cost):
    return B_BOT - (math.log10(cost) - LOG_BY_MIN) / (LOG_BY_MAX - LOG_BY_MIN) * B_H

svg_b_parts = []

# Grid lines
for t in [0.1, 1, 10, 100]:
    x = bx(t)
    lbl = f"{t:g} µs"
    svg_b_parts.append(f'<line x1="{x:.1f}" y1="{B_TOP}" x2="{x:.1f}" y2="{B_BOT}" stroke="#e8eaed" stroke-width="1" stroke-dasharray="3,3"/>')
    svg_b_parts.append(f'<text x="{x:.1f}" y="{B_BOT+16}" text-anchor="middle" font-size="10" fill="#5f6368" font-family="Roboto, sans-serif">{lbl}</text>')

for c in [0.1, 0.3, 1, 3, 10, 30]:
    y = by(c)
    lbl = f"${c:g}"
    svg_b_parts.append(f'<line x1="{B_LEFT}" y1="{y:.1f}" x2="{B_RIGHT}" y2="{y:.1f}" stroke="#e8eaed" stroke-width="1" stroke-dasharray="3,3"/>')
    svg_b_parts.append(f'<text x="{B_LEFT-6}" y="{y+3.5:.1f}" text-anchor="end" font-size="10" fill="#5f6368" font-family="Roboto, sans-serif">{lbl}</text>')

# Axes box
svg_b_parts.append(f'<rect x="{B_LEFT}" y="{B_TOP}" width="{B_W}" height="{B_H}" fill="none" stroke="#bdc1c6" stroke-width="1"/>')
svg_b_parts.append(f'<text x="{(B_LEFT+B_RIGHT)/2:.1f}" y="{B_BOT+32}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#3c4043">系统端到端随机读时延（µs，对数刻度，越靠左越快）</text>')
svg_b_parts.append(f'<text x="14" y="{(B_TOP+B_BOT)/2:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#3c4043" transform="rotate(-90 14 {(B_TOP+B_BOT)/2:.1f})">整盘 / 模组成本（$/GB，对数）</text>')

# Shaded "SCM Gap Bridge" zone around XL-FLASH
zx1, zx2 = bx(5.5), bx(29)
zy1, zy2 = by(2.4), by(0.56)
svg_b_parts.append(f'<rect x="{zx1:.1f}" y="{zy1:.1f}" width="{zx2-zx1:.1f}" height="{zy2-zy1:.1f}" rx="8" fill="#fce8e6" opacity="0.45" stroke="#ea4335" stroke-width="1" stroke-dasharray="4,3"/>')
svg_b_parts.append(f'<text x="{(zx1+zx2)/2:.1f}" y="{zy1+12:.1f}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#c5221f">SCM 甜点区</text>')

# Pareto frontier dashed curve
pareto_pts = [
    (0.06, 25.0),
    (0.10, 19.0),
    (12.0, 1.35),
    (21.0, 0.88),
    (58.0, 0.26),
    (135.0, 0.15),
]
path_d = "M " + " L ".join(f"{bx(x):.1f},{by(y):.1f}" for x, y in pareto_pts)
svg_b_parts.append(f'<path d="{path_d}" fill="none" stroke="#1a73e8" stroke-width="2" stroke-dasharray="5,4" opacity="0.72"/>')
svg_b_parts.append(f'<text x="{bx(1.0):.1f}" y="{by(7.8):.1f}" font-size="9.5" font-weight="700" fill="#1a73e8" transform="rotate(26 {bx(1.0):.1f} {by(7.8):.1f})">存储层级帕累托边界</text>')

# Highlight gap callout box placed cleanly left-below the curve with leader line
box_x = bx(0.065)
box_y = by(2.2)
svg_b_parts.append(f'<line x1="{box_x+124:.1f}" y1="{box_y+16:.1f}" x2="{bx(9.2):.1f}" y2="{by(1.42):.1f}" stroke="#137333" stroke-width="1.2" stroke-dasharray="2,2"/>')
svg_b_parts.append(f'<rect x="{box_x:.1f}" y="{box_y:.1f}" width="124" height="33" rx="5" fill="#e6f4ea" stroke="#137333" stroke-width="1"/>')
svg_b_parts.append(f'<text x="{box_x+62:.1f}" y="{box_y+13.5:.1f}" text-anchor="middle" font-size="9.3" font-weight="700" fill="#137333">比 DDR4/DDR5/HBM 便宜</text>')
svg_b_parts.append(f'<text x="{box_x+62:.1f}" y="{box_y+26.5:.1f}" text-anchor="middle" font-size="9.3" font-weight="700" fill="#137333">5–25×（AI 卸载动因）</text>')

# Data points
points_b = [
    (0.06, 25.0, "#202124", 6.5, "HBM3E / HBM4", "$13–$36/GB · ~60 ns"),
    (0.10, 19.0, "#37474f", 6.0, "服务器 DDR5", "$15–$25/GB · ~100 ns"),
    (0.09, 9.5, "#8d6e63", 5.5, "DDR4 RDIMM（EOL）", "$7–$12/GB · ~90 ns"),
    (12.0, 1.35, "#d93025", 8.0, "XL-FLASH Gen 3 / zNAND-O", "~12 µs (Die 3 µs) · $1.0–$1.8/GB"),
    (21.0, 0.88, "#00897b", 5.5, "XL-FLASH Gen 2 (MLC)", "~20 µs · $0.7–$1.1/GB"),
    (36.0, 0.76, "#e37400", 5.5, "TLC 降维 pSLC", "~35 µs · $0.6–$0.95/GB"),
    (58.0, 0.26, "#1a73e8", 6.5, "主流 3D TLC eSSD", "~55 µs · $0.22–$0.32/GB"),
    (135.0, 0.15, "#5f6368", 6.0, "3D QLC eSSD", "~130 µs · ~$0.15/GB"),
    (45.0, 2.50, "#7b1fa2", 5.5, "传统工控 SLC（偏离边界）", "为宽温/长供/成熟节点付溢价"),
]

# Carefully non-overlapping coordinates (lx, ly, anchor, draw_leader)
label_overrides = {
    "HBM3E / HBM4": (bx(0.06)+14, by(39.0), "start", True),
    "服务器 DDR5": (bx(0.24), by(19.0), "start", True),
    "DDR4 RDIMM（EOL）": (bx(0.09)-6, by(9.5)+19, "start", False),
    "XL-FLASH Gen 3 / zNAND-O": (bx(12.0)+12, by(1.35)-3, "start", False),
    "XL-FLASH Gen 2 (MLC)": (bx(10.0), by(0.52), "end", True),
    "TLC 降维 pSLC": (bx(36.0)+9, by(0.76)+2, "start", False),
    "主流 3D TLC eSSD": (bx(58.0)-11, by(0.26)-7, "end", False),
    "3D QLC eSSD": (bx(135.0)-11, by(0.15)-1, "end", False),
    "传统工控 SLC（偏离边界）": (bx(45.0), by(2.50)-18, "middle", False),
}

for lat, cost, col, r, l1, l2 in points_b:
    px, py = bx(lat), by(cost)
    if "Gen 3" in l1:
        svg_b_parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r+5}" fill="#d93025" opacity="0.18"/>')
    svg_b_parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}" stroke="#ffffff" stroke-width="2"/>')
    lx, ly, anc, leader = label_overrides[l1]
    if leader:
        tx = lx - 3 if anc == "start" else lx + 3
        ty = ly + 2
        svg_b_parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{col}" stroke-width="0.9" opacity="0.65"/>')
    svg_b_parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anc}" font-size="9.5" font-weight="700" fill="{col}">{l1}</text>')
    svg_b_parts.append(f'<text x="{lx:.1f}" y="{ly+11.2:.1f}" text-anchor="{anc}" font-size="8.4" fill="#5f6368">{l2}</text>')

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Roboto", sans-serif;
    color: #202124;
    padding: 20px;
  }}
  .figure-card {{
    width: 1120px;
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 10px;
    padding: 18px 20px 14px 20px;
  }}
  .fig-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1px solid #e8eaed;
    padding-bottom: 8px;
    margin-bottom: 12px;
  }}
  .fig-title {{
    font-size: 15.5px;
    font-weight: 700;
    color: #1a73e8;
    white-space: nowrap;
  }}
  .fig-sub {{
    font-size: 11px;
    color: #5f6368;
    white-space: nowrap;
  }}
  .grid {{
    display: grid;
    grid-template-columns: 540px 516px;
    gap: 20px;
    align-items: start;
  }}
  .panel-title {{
    font-size: 13px;
    font-weight: 700;
    color: #202124;
    margin-bottom: 6px;
  }}
  .fig-footer {{
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed #dadce0;
    font-size: 10.8px;
    color: #5f6368;
    line-height: 1.45;
  }}
</style>
</head>
<body>
<div id="fig" class="figure-card">
  <div class="fig-header">
    <div class="fig-title">图 11：各形态单位成本预估与“成本–时延”帕累托边界（2026 年 12 月基准）</div>
    <div class="fig-sub">综合 TrendForce、MemoryIndex、Silicon Analysts 2026 Q4 数据与产业链 BOM 估算</div>
  </div>
  <div class="grid">
    <div>
      <div class="panel-title">A. 裸片与企业级整盘 / 模组单位成本对比（$/GB，对数坐标）</div>
      <svg width="540" height="{A_BOT+42}" viewBox="0 0 540 {A_BOT+42}" xmlns="http://www.w3.org/2000/svg">
        {svg_a_legend}
        {''.join(svg_a_parts)}
      </svg>
    </div>
    <div>
      <div class="panel-title">B. 端到端读时延 vs. 单位容量成本帕累托边界</div>
      <svg width="516" height="{A_BOT+42}" viewBox="0 0 516 {A_BOT+42}" xmlns="http://www.w3.org/2000/svg">
        {''.join(svg_b_parts)}
      </svg>
    </div>
  </div>
  <div class="fig-footer">
    <b>口径说明：</b>2025 H2–2026 Q3 因 AI 数据中心需求爆发与原厂产能向 HBM 倾斜，NAND 裸片与 DRAM 价格均经历超 2–4 倍周期性上涨，2026 年 12 月现货已开始高位回调。*服务器 DDR5 RDIMM 合约长协价约 $15–$25/GB（12 月现货回落 38% 后仍高达 ~$42/GB）；DDR4 已进入 EOL，裸片现货（16Gb ≈ $68.5）反而高于翻新/库存模组价格。尽管 XL-FLASH Gen 3 / Z-NAND 裸片成本约为 TLC 的 3–4 倍，但整盘 $1.0–$1.8/GB 仍仅为 DDR4 的 1/5–1/10、DDR5/HBM 的 1/10–1/25。
  </div>
</div>
</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    page = browser.new_page(viewport={"width": 1240, "height": 900}, device_scale_factor=2)
    page.goto(f"file://{HTML_PATH}", wait_until="networkidle")
    page.locator("#fig").screenshot(path=OUT_PNG)
    browser.close()

print(f"Rendered {OUT_PNG} successfully!")
