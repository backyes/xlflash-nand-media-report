import math
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_fig5_tail_latency.html")
OUT_PNG = os.path.join(SCRATCH, "fig5_tail_latency.png")

# ================= Panel A: Commercial SSD P99.9 Tail Latency Landscape (Log Scale 10 - 12000 us) =================
A_LEFT = 152
A_RIGHT = 528
A_W = A_RIGHT - A_LEFT
LOG_A_MIN = math.log10(10.0)
LOG_A_MAX = math.log10(12000.0)

def ax(us):
    return A_LEFT + (math.log10(us) - LOG_A_MIN) / (LOG_A_MAX - LOG_A_MIN) * A_W

rows_a = [
    # (name, sub, read_p999, mix_p999, write_p999, color, note)
    ("Optane P5800X", "3D XPoint (停产参照)", 24, 48, 55, "#37474f", "70/30 P99.999<66µs"),
    ("Z-SSD SZ985 / GP2*", "Z-NAND / XL-FLASH Gen3", 32, 82, 130, "#d93025", "SZ985 70/30<90µs"),
    ("FL6 / X2900P·X5900P", "XL-FLASH Gen1 / FAST NAND", 55, 145, 190, "#00897b", "混合可守 100–200µs"),
    ("CM9-R / D7-PS1010", "旗舰 Gen5 TLC (15TB)", 115, 1150, 2360, "#1a73e8", "纯读110µs / 70-30跳至1.1–1.4ms"),
    ("CD9P-R / X201P", "主流 Gen5 TLC (7–15TB)", 125, 950, 2100, "#4285f4", "Checkpoint干扰读P99×4.8"),
    ("XD8 (1.92TB 小容)", "小容量 Gen5 TLC (少Die)", 210, 1827, 5603, "#e37400", "少Die冲突加剧 写5.6ms"),
    ("Gen4 TLC 企业盘", "PM9A3 / 7450 / R5100", 240, 1700, 3800, "#7b1fa2", "稳态混合1–3ms"),
    ("高密 3D QLC 企业盘", "D5-P5336 (61–122TB)", 850, 6500, 10500, "#5f6368", "GC/随机写抖动>5–15ms"),
]

A_TOP = 32
ROW_H = 44
A_BOT = A_TOP + len(rows_a) * ROW_H

svg_a = []
# Shaded SLA bands
x100 = ax(100)
x200 = ax(200)
svg_a.append(f'<rect x="{A_LEFT}" y="{A_TOP-8}" width="{x100-A_LEFT:.1f}" height="{A_BOT-A_TOP+12}" fill="#e6f4ea" opacity="0.65"/>')
svg_a.append(f'<rect x="{x100:.1f}" y="{A_TOP-8}" width="{x200-x100:.1f}" height="{A_BOT-A_TOP+12}" fill="#fef7e0" opacity="0.72"/>')
svg_a.append(f'<text x="{(A_LEFT+x100)/2:.1f}" y="{A_TOP-12}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#137333">≤100 µs 严苛区</text>')
svg_a.append(f'<text x="{(x100+x200)/2:.1f}" y="{A_TOP-12}" text-anchor="middle" font-size="8.3" font-weight="700" fill="#b06000">100–200</text>')
svg_a.append(f'<text x="{(x200+A_RIGHT)/2:.1f}" y="{A_TOP-12}" text-anchor="middle" font-size="8.8" font-weight="600" fill="#5f6368">主流 TLC/QLC 混合稳态区（>200 µs）</text>')

# Grid lines
for t, lbl in [(10, "10"), (30, "30"), (100, "100"), (200, "200"), (500, "500"), (1000, "1ms"), (3000, "3ms"), (10000, "10ms")]:
    x = ax(t)
    if t in (100, 200):
        col = "#d93025" if t == 100 else "#e37400"
        svg_a.append(f'<line x1="{x:.1f}" y1="{A_TOP-8}" x2="{x:.1f}" y2="{A_BOT+4}" stroke="{col}" stroke-width="1.4" stroke-dasharray="4,2"/>')
        svg_a.append(f'<text x="{x:.1f}" y="{A_BOT+18}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}">{lbl}µs</text>')
    else:
        svg_a.append(f'<line x1="{x:.1f}" y1="{A_TOP-6}" x2="{x:.1f}" y2="{A_BOT+4}" stroke="#e0e3e7" stroke-width="1" stroke-dasharray="2,3"/>')
        svg_a.append(f'<text x="{x:.1f}" y="{A_BOT+18}" text-anchor="middle" font-size="9.5" fill="#5f6368">{lbl}</text>')

svg_a.append(f'<line x1="{A_LEFT}" y1="{A_BOT+4}" x2="{A_RIGHT}" y2="{A_BOT+4}" stroke="#bdc1c6" stroke-width="1"/>')
svg_a.append(f'<text x="{(A_LEFT+A_RIGHT)/2:.1f}" y="{A_BOT+34}" text-anchor="middle" font-size="10" font-weight="700" fill="#3c4043">4KB 随机 I/O P99.9 完成时延（µs / ms，对数刻度）</text>')

for i, (name, sub, r_val, m_val, w_val, col, note) in enumerate(rows_a):
    y0 = A_TOP + i * ROW_H
    yc = y0 + 17
    if i % 2 == 1:
        svg_a.append(f'<rect x="2" y="{y0}" width="{A_LEFT-4}" height="{ROW_H-4}" rx="3" fill="#f8f9fa"/>')
    # Labels
    fw = "700" if i in (1, 2, 3) else "600"
    svg_a.append(f'<text x="{A_LEFT-8}" y="{y0+15}" text-anchor="end" font-size="10.5" font-weight="{fw}" fill="#202124">{name}</text>')
    svg_a.append(f'<text x="{A_LEFT-8}" y="{y0+28}" text-anchor="end" font-size="8.5" fill="#5f6368">{sub}</text>')

    xr = ax(r_val)
    xm = ax(m_val)
    xw = ax(w_val)

    # Connecting bar from pure read to mixed read, and dashed to heavy write
    svg_a.append(f'<line x1="{xr:.1f}" y1="{yc}" x2="{xm:.1f}" y2="{yc}" stroke="{col}" stroke-width="4" stroke-linecap="round" opacity="0.45"/>')
    svg_a.append(f'<line x1="{xm:.1f}" y1="{yc}" x2="{xw:.1f}" y2="{yc}" stroke="{col}" stroke-width="1.8" stroke-dasharray="3,2" opacity="0.65"/>')

    # Markers: circle = pure read (QD32-64), diamond = 70/30 mix read, square = heavy write (QD256-512)
    svg_a.append(f'<circle cx="{xr:.1f}" cy="{yc}" r="5" fill="{col}" stroke="#fff" stroke-width="1.4"/>')
    svg_a.append(f'<polygon points="{xm:.1f},{yc-5.5} {xm+5.5:.1f},{yc} {xm:.1f},{yc+5.5} {xm-5.5:.1f},{yc}" fill="#fff" stroke="{col}" stroke-width="2.2"/>')
    svg_a.append(f'<rect x="{xw-4:.1f}" y="{yc-4:.1f}" width="8" height="8" rx="1.5" fill="{col}" opacity="0.88"/>')

    # Note text placed cleanly below or to the right with white halo
    if xw < A_RIGHT - 130:
        svg_a.append(f'<text x="{xw+8:.1f}" y="{yc+3.5}" font-size="8.8" font-weight="600" fill="{col}" paint-order="stroke" stroke="#ffffff" stroke-width="3.5" stroke-linejoin="round">{note}</text>')
    else:
        svg_a.append(f'<text x="{A_RIGHT-4:.1f}" y="{y0+36}" text-anchor="end" font-size="8.3" font-weight="600" fill="{col}" paint-order="stroke" stroke="#ffffff" stroke-width="3.5" stroke-linejoin="round">{note}</text>')

legend_a = f'''
<g transform="translate({A_LEFT-12}, {A_BOT+44})">
  <circle cx="5" cy="5" r="4.5" fill="#1a73e8" stroke="#fff" stroke-width="1"/>
  <text x="14" y="8.5" font-size="9" fill="#3c4043">纯随机读 (低-中 QD)</text>
  <polygon points="124,0 129,5 124,10 119,5" fill="#fff" stroke="#1a73e8" stroke-width="2"/>
  <text x="134" y="8.5" font-size="9" fill="#3c4043">70/30 混合读 (稳态)</text>
  <rect x="236" y="1" width="8" height="8" rx="1.5" fill="#1a73e8"/>
  <text x="249" y="8.5" font-size="9" fill="#3c4043">稳态随机写 (高 QD 反压)</text>
</g>
'''

# ================= Panel B: Latency Budget & Tail-Escalation Waterfall (Linear 0 - 360 us + Break to 3000 us) =================
# Use piecewise scale: 0 to 320 us linear (captures 100 us & 200 us SLA cleanly!), plus overflow zone >320 us
B_LEFT = 148
B_BREAK = 445  # corresponds to 340 us
B_RIGHT = 528
B_TOP = 32
B_ROW_H = 54
B_BOT = B_TOP + 6 * B_ROW_H  # 356, matches A_BOT=384 closely

def bx(us):
    if us <= 340:
        return B_LEFT + (us / 340.0) * (B_BREAK - B_LEFT)
    # compressed log tail from 340 to 3500
    frac = (math.log10(us) - math.log10(340.0)) / (math.log10(3500.0) - math.log10(340.0))
    return B_BREAK + 12 + frac * (B_RIGHT - B_BREAK - 16)

paths_b = [
    # (title, sub, segments=[(dur, col, lbl)], total_txt, badge, badge_col)
    ("XL-FLASH Gen3 正常读", "SPDK 轮询 · 3 µs 介质",
     [(4, "#5f6368", ""), (10, "#1a73e8", ""), (3, "#00897b", "")],
     "~17 µs", "余量 83 µs", "#137333"),
    ("主流 TLC 正常读 (L0)", "硬译码命中 · 中断栈",
     [(15, "#5f6368", ""), (18, "#1a73e8", ""), (45, "#4285f4", "tR 45")],
     "~78 µs", "距100µs仅剩22µs", "#b06000"),
    ("TLC + L2P 映射未命中", "DRAM 不足 / 双次读",
     [(15, "#5f6368", ""), (18, "#1a73e8", ""), (45, "#4285f4", ""), (60, "#fbbc04", "二次读 +60")],
     "~138 µs", "击穿 100 µs", "#e37400"),
    ("TLC + P/E 挂起抢占读", "写/擦挂起泄放开销",
     [(15, "#5f6368", ""), (18, "#1a73e8", ""), (45, "#4285f4", ""), (52, "#e37400", "挂起 +45")],
     "~130–150 µs", "击穿 100 µs", "#e37400"),
    ("TLC + Read Retry / 软译码", "老化磨损 · 多阈值重读",
     [(15, "#5f6368", ""), (18, "#1a73e8", ""), (45, "#4285f4", ""), (215, "#ea4335", "2–5次重读/软LDPC +150–300")],
     "~290–500 µs", "击穿 200 µs", "#c5221f"),
    ("TLC 撞写/擦/GC 或 RAIN", "超挂起上限 / 后台阻塞",
     [(15, "#5f6368", ""), (18, "#1a73e8", ""), (45, "#4285f4", ""), (2400, "#a50e0e", "等待 tPROG/tBERS/RAIN (+0.5–5 ms)")],
     "0.7–5+ ms", "数量级失控", "#a50e0e"),
]

svg_b = []
bx100 = bx(100)
bx200 = bx(200)
svg_b.append(f'<rect x="{B_LEFT}" y="{B_TOP-8}" width="{bx100-B_LEFT:.1f}" height="{B_BOT-B_TOP+12}" fill="#e6f4ea" opacity="0.55"/>')
svg_b.append(f'<rect x="{bx100:.1f}" y="{B_TOP-8}" width="{bx200-bx100:.1f}" height="{B_BOT-B_TOP+12}" fill="#fef7e0" opacity="0.65"/>')

# Axis ticks
for t, lbl in [(0, "0"), (50, "50"), (100, "100µs"), (150, "150"), (200, "200µs"), (250, "250"), (300, "300")]:
    x = bx(t)
    if t in (100, 200):
        col = "#d93025" if t == 100 else "#e37400"
        svg_b.append(f'<line x1="{x:.1f}" y1="{B_TOP-8}" x2="{x:.1f}" y2="{B_BOT+4}" stroke="{col}" stroke-width="1.4" stroke-dasharray="4,2"/>')
        svg_b.append(f'<text x="{x:.1f}" y="{B_BOT+18}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}">{lbl}</text>')
    else:
        svg_b.append(f'<line x1="{x:.1f}" y1="{B_TOP-6}" x2="{x:.1f}" y2="{B_BOT+4}" stroke="#e0e3e7" stroke-width="1" stroke-dasharray="2,3"/>')
        svg_b.append(f'<text x="{x:.1f}" y="{B_BOT+18}" text-anchor="middle" font-size="9.5" fill="#5f6368">{lbl}</text>')

# Scale break indicator
svg_b.append(f'<line x1="{B_BREAK+4}" y1="{B_TOP-6}" x2="{B_BREAK+4}" y2="{B_BOT+4}" stroke="#bdc1c6" stroke-width="1" stroke-dasharray="3,2"/>')
svg_b.append(f'<line x1="{B_BREAK+8}" y1="{B_TOP-6}" x2="{B_BREAK+8}" y2="{B_BOT+4}" stroke="#bdc1c6" stroke-width="1" stroke-dasharray="3,2"/>')
svg_b.append(f'<text x="{(B_BREAK+10+B_RIGHT)/2:.1f}" y="{B_BOT+18}" text-anchor="middle" font-size="9" font-weight="600" fill="#a50e0e">0.5–5 ms (截断)</text>')

svg_b.append(f'<line x1="{B_LEFT}" y1="{B_BOT+4}" x2="{B_RIGHT}" y2="{B_BOT+4}" stroke="#bdc1c6" stroke-width="1"/>')
svg_b.append(f'<text x="{(B_LEFT+B_RIGHT)/2:.1f}" y="{B_BOT+34}" text-anchor="middle" font-size="10" font-weight="700" fill="#3c4043">单次 4KB 读请求端到端耗时拆解（µs，0–340 µs 线性刻度）</text>')

svg_b.append(f'<text x="{bx100:.1f}" y="{B_TOP-12}" text-anchor="middle" font-size="9" font-weight="700" fill="#d93025">100 µs SLA 红线</text>')
svg_b.append(f'<text x="{bx200:.1f}" y="{B_TOP-12}" text-anchor="middle" font-size="9" font-weight="700" fill="#e37400">200 µs 红线</text>')

for i, (title, sub, segs, tot_txt, badge, bcol) in enumerate(paths_b):
    y0 = B_TOP + i * B_ROW_H
    bar_y = y0 + 10
    bar_h = 20

    svg_b.append(f'<text x="{B_LEFT-8}" y="{y0+19}" text-anchor="end" font-size="10.2" font-weight="700" fill="#202124">{title}</text>')
    svg_b.append(f'<text x="{B_LEFT-8}" y="{y0+32}" text-anchor="end" font-size="8.5" fill="#5f6368">{sub}</text>')

    cum = 0.0
    for idx, (dur, scol, slbl) in enumerate(segs):
        x0 = bx(cum)
        cum += dur
        x1 = bx(cum)
        w = max(2.5, x1 - x0)
        rx = "3" if idx == len(segs) - 1 else "0"
        svg_b.append(f'<rect x="{x0:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" rx="{rx}" fill="{scol}" opacity="0.9"/>')
        if slbl and w > 38:
            tcol = "#202124" if scol == "#fbbc04" else "#ffffff"
            svg_b.append(f'<text x="{(x0+x1)/2:.1f}" y="{bar_y+13.5}" text-anchor="middle" font-size="8.2" font-weight="700" fill="{tcol}">{slbl}</text>')

    # Total + status pill with white halo
    x_end = bx(cum)
    if x_end < B_RIGHT - 135:
        svg_b.append(f'<text x="{x_end+6:.1f}" y="{bar_y+13.5}" font-size="9.5" font-weight="700" fill="{bcol}" paint-order="stroke" stroke="#ffffff" stroke-width="3.5" stroke-linejoin="round">{tot_txt} · {badge}</text>')
    else:
        svg_b.append(f'<text x="{B_RIGHT-2:.1f}" y="{bar_y+33}" text-anchor="end" font-size="8.8" font-weight="700" fill="{bcol}" paint-order="stroke" stroke="#ffffff" stroke-width="3.5" stroke-linejoin="round">{tot_txt}（{badge}）</text>')

legend_b = f'''
<g transform="translate({B_LEFT-20}, {B_BOT+44})">
  <rect x="0" y="1" width="10" height="8" rx="1.5" fill="#5f6368"/>
  <text x="13" y="8.5" font-size="8.8" fill="#3c4043">主机栈</text>
  <rect x="52" y="1" width="10" height="8" rx="1.5" fill="#1a73e8"/>
  <text x="65" y="8.5" font-size="8.8" fill="#3c4043">主控/ECC</text>
  <rect x="118" y="1" width="10" height="8" rx="1.5" fill="#4285f4"/>
  <text x="131" y="8.5" font-size="8.8" fill="#3c4043">NAND tR</text>
  <rect x="184" y="1" width="10" height="8" rx="1.5" fill="#e37400"/>
  <text x="197" y="8.5" font-size="8.8" fill="#3c4043">双读/挂起开销</text>
  <rect x="270" y="1" width="10" height="8" rx="1.5" fill="#ea4335"/>
  <text x="283" y="8.5" font-size="8.8" fill="#3c4043">重读/软译码/写擦阻塞</text>
</g>
'''

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1120px;
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Roboto", -apple-system, sans-serif;
    color: #202124;
    padding: 18px 20px 14px 20px;
  }}
  .header {{
    border-bottom: 2px solid #1a73e8;
    padding-bottom: 8px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .title {{
    font-size: 17px;
    font-weight: 700;
    color: #1a73e8;
    white-space: nowrap;
  }}
  .subtitle {{
    font-size: 10.5px;
    color: #5f6368;
    white-space: nowrap;
  }}
  .grid {{
    display: grid;
    grid-template-columns: 540px 540px;
    gap: 12px;
  }}
  .card {{
    border: 1px solid #e0e3e7;
    border-radius: 8px;
    padding: 10px 6px 8px 6px;
    background: #ffffff;
  }}
  .card-title {{
    font-size: 12.2px;
    font-weight: 700;
    color: #065A82;
    padding-left: 8px;
    margin-bottom: 4px;
  }}
  .footer {{
    margin-top: 8px;
    font-size: 9.2px;
    color: #5f6368;
    line-height: 1.45;
  }}
</style>
</head>
<body>
  <div class="header">
    <div class="title">图 10：商业企业级 SSD 长尾时延行业水位与 P99.9 ≤ 100–200 µs 时延预算拆解</div>
    <div class="subtitle">基准：2025–2026 公开实测（STH / Tom's Hardware / 厂商白皮书）</div>
  </div>
  <div class="grid">
    <div class="card">
      <div class="card-title">A. 各梯队商业 SSD 4KB 随机 I/O P99.9 时延分布（纯读 vs. 混合/写）</div>
      <svg width="534" height="445" viewBox="0 0 534 445">
        {"".join(svg_a)}
        {legend_a}
      </svg>
    </div>
    <div class="card">
      <div class="card-title">B. 单次 4KB 读请求的时延预算与长尾阶梯（为何 TLC 难守 100/200 µs）</div>
      <svg width="534" height="445" viewBox="0 0 534 445">
        {"".join(svg_b)}
        {legend_b}
      </svg>
    </div>
  </div>
  <div class="footer">
    注：Panel A 汇总 ServeTheHome（2026-10/12 CM9-R、D7-PS1010、XD8、X201P）、Tom's Hardware（2026-12 CD9P-R）、Samsung SZ985 规格书、Intel Optane P5800X 规格及 DapuStor/Micron 公开测试；GP2* 为基于 XL-FLASH Gen3（tR 3 µs）的 2027 预期值。稳态高 QD 写时延反映 PLP 写缓存饱和后的真实刷盘反压。Panel B 展示不同异常路径对 100 µs / 200 µs SLA 红线的击穿机理。
  </div>
</body>
</html>
'''

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1120, "height": 580}, device_scale_factor=2)
    page.goto("file://" + HTML_PATH, wait_until="networkidle")
    h = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1120, "height": h})
    page.screenshot(path=OUT_PNG, full_page=True)
    browser.close()

print(f"Rendered {OUT_PNG} (height={h}px @ 2x)")
