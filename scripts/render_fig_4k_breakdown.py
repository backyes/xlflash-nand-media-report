import math
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_fig_4k_breakdown.html")
OUT_PNG = os.path.join(SCRATCH, "fig_4k_breakdown.png")

# ================= Panel A: 4KB Random Read Base Latency Breakdown (QD1, Clean, SPDK Poll Mode) =================
# Linear scale 0 to 155 us so proportions are visually faithful!
A_LEFT = 148
A_RIGHT = 524
A_W = A_RIGHT - A_LEFT
MAX_A = 155.0

def ax(us):
    return A_LEFT + (us / MAX_A) * A_W

# (name, sub, host_us, ctrl_ecc_us, tdma_us, media_tr_us, irq_extra_txt, tag_col)
rows_a = [
    ("HBM3E / DDR5·DDR4", "内存直连参照 (无块栈)", 0.05, 0.03, 0.05, 0.08, "~0.08–0.25 µs (ns 级)", "#37474f"),
    ("Optane P5800X", "3D XPoint (停产标杆)", 3.5, 3.0, 0.5, 1.5, "~8.5 µs (中断 ~18 µs)", "#455a64"),
    ("XL-FLASH Gen 3", "CBA SLC · 4KB / 4.8GT/s", 3.5, 5.5, 0.85, 3.0, "~13 µs (中断 ~23 µs)", "#d93025"),
    ("XL-FLASH Gen 2", "MLC 256Gb · 4KB 页", 3.5, 6.5, 1.2, 9.0, "~20 µs (中断 ~30 µs)", "#00897b"),
    ("TLC 降维 pSLC", "复用 16KB 页 / 4–6 Plane", 4.0, 10.0, 1.3, 20.0, "~35 µs (中断 ~47 µs)", "#e37400"),
    ("传统独立 SLC", "工控宽温 · 低速接口", 5.0, 10.0, 4.5, 20.0, "~40 µs (中断 ~52 µs)", "#7b1fa2"),
    ("主流 3D TLC", "Gen5 旗舰 · BiCS8/G9", 4.0, 14.0, 1.3, 42.0, "~61 µs (中断 ~75 µs)", "#1a73e8"),
    ("高密 3D QLC", "2Tb Die · 16–32KB 页", 4.0, 20.0, 1.5, 95.0, "~121 µs (中断 ~136 µs)", "#5f6368"),
]

A_TOP = 26
ROW_H = 44
A_BOT = A_TOP + len(rows_a) * ROW_H

svg_a = []
for t in [0, 25, 50, 75, 100, 125, 150]:
    x = ax(t)
    svg_a.append(f'<line x1="{x:.1f}" y1="{A_TOP-4}" x2="{x:.1f}" y2="{A_BOT+2}" stroke="#e8eaed" stroke-width="1" stroke-dasharray="3,3"/>')
    svg_a.append(f'<text x="{x:.1f}" y="{A_BOT+16}" text-anchor="middle" font-size="9.5" fill="#5f6368">{t}</text>')

svg_a.append(f'<line x1="{A_LEFT}" y1="{A_BOT+2}" x2="{A_RIGHT}" y2="{A_BOT+2}" stroke="#bdc1c6" stroke-width="1"/>')
svg_a.append(f'<text x="{(A_LEFT+A_RIGHT)/2:.1f}" y="{A_BOT+32}" text-anchor="middle" font-size="10" font-weight="700" fill="#3c4043">QD1 4KB 随机读端到端基础时延拆解（µs，SPDK 轮询基准，线性刻度）</text>')

COLS = {
    "host": "#5f6368",
    "ctrl": "#1a73e8",
    "tdma": "#00acc1",
    "media": "#ea4335",
}

for i, (name, sub, h_us, c_us, d_us, m_us, label_txt, tcol) in enumerate(rows_a):
    y0 = A_TOP + i * ROW_H
    bar_y = y0 + 9
    bar_h = 18
    if "Gen 3" in name:
        svg_a.append(f'<rect x="2" y="{y0+1}" width="{A_RIGHT-2}" height="{ROW_H-4}" rx="5" fill="#fce8e6" opacity="0.55"/>')
    elif i % 2 == 1:
        svg_a.append(f'<rect x="2" y="{y0+1}" width="{A_RIGHT-2}" height="{ROW_H-4}" rx="4" fill="#fafbfc"/>')

    fw = "700" if ("Gen 3" in name or "TLC" == name[-3:]) else "600"
    svg_a.append(f'<text x="{A_LEFT-8}" y="{y0+15}" text-anchor="end" font-size="10.5" font-weight="{fw}" fill="{tcol if "Gen 3" in name else "#202124"}">{name}</text>')
    svg_a.append(f'<text x="{A_LEFT-8}" y="{y0+28}" text-anchor="end" font-size="8.5" fill="#5f6368">{sub}</text>')

    tot = h_us + c_us + d_us + m_us
    if i == 0:
        # Memory reference hairline
        svg_a.append(f'<rect x="{A_LEFT}" y="{bar_y}" width="3" height="{bar_h}" rx="1" fill="#37474f"/>')
        svg_a.append(f'<text x="{A_LEFT+10}" y="{bar_y+12.5}" font-size="9.2" font-weight="700" fill="#37474f">{label_txt}</text>')
    else:
        segs = [(h_us, COLS["host"]), (c_us, COLS["ctrl"]), (d_us, COLS["tdma"]), (m_us, COLS["media"])]
        cum = 0.0
        for idx, (val, col) in enumerate(segs):
            x0 = ax(cum)
            cum += val
            x1 = ax(cum)
            w = max(1.8, x1 - x0)
            rx = "3" if idx == 3 else "0"
            svg_a.append(f'<rect x="{x0:.1f}" y="{bar_y}" width="{w:.1f}" height="{bar_h}" rx="{rx}" fill="{col}" opacity="0.92"/>')
            # Print media tR value inside media bar if wide enough
            if idx == 3 and w >= 32:
                svg_a.append(f'<text x="{(x0+x1)/2:.1f}" y="{bar_y+12.5}" text-anchor="middle" font-size="8.3" font-weight="700" fill="#ffffff">tR {m_us:g}µs</text>')
        x_end = ax(cum)
        if x_end < A_RIGHT - 118:
            svg_a.append(f'<text x="{x_end+6:.1f}" y="{bar_y+12.5}" font-size="9" font-weight="700" fill="{tcol}">{label_txt}</text>')
        else:
            svg_a.append(f'<text x="{A_RIGHT-2:.1f}" y="{bar_y+30}" text-anchor="end" font-size="8.5" font-weight="700" fill="{tcol}">{label_txt}</text>')

legend_a = f'''
<g transform="translate({A_LEFT-18}, {A_BOT+42})">
  <rect x="0" y="1" width="10" height="8" rx="1.5" fill="{COLS['host']}"/>
  <text x="13" y="8.5" font-size="8.8" fill="#3c4043">主机栈/PCIe</text>
  <rect x="78" y="1" width="10" height="8" rx="1.5" fill="{COLS['ctrl']}"/>
  <text x="91" y="8.5" font-size="8.8" fill="#3c4043">主控/FTL/ECC</text>
  <rect x="166" y="1" width="10" height="8" rx="1.5" fill="{COLS['tdma']}"/>
  <text x="179" y="8.5" font-size="8.8" fill="#3c4043">NAND总线 tDMA</text>
  <rect x="260" y="1" width="10" height="8" rx="1.5" fill="{COLS['media']}"/>
  <text x="273" y="8.5" font-size="8.8" fill="#3c4043">介质感应 tR</text>
</g>
'''

# ================= Panel B: 4KB Write Latency — Frontend PLP ACK vs True Media Commit (Log Scale 0.05 - 5000 us) =================
B_LEFT = 148
B_RIGHT = 524
B_W = B_RIGHT - B_LEFT
LOG_B_MIN = math.log10(0.05)
LOG_B_MAX = math.log10(5000.0)

def bx(us):
    return B_LEFT + (math.log10(us) - LOG_B_MIN) / (LOG_B_MAX - LOG_B_MIN) * B_W

# (name, sub, ack_us, media_lo, media_hi, col, note)
rows_b = [
    ("HBM3E / DDR5·DDR4", "无缓冲直写内存", 0.09, 0.07, 0.25, "#37474f", "原地字节覆写 ~0.1 µs"),
    ("Optane P5800X", "3D XPoint 原地覆写", 7.0, 6.0, 10.0, "#455a64", "无写缓存假象 / 读写对称"),
    ("XL-FLASH Gen 3", "4KB 原生页编程", 7.0, 30.0, 75.0, "#d93025", "tPROG 30–75 µs (无写合并)"),
    ("XL-FLASH Gen 2", "MLC 4KB 页编程", 8.0, 80.0, 150.0, "#00897b", "tPROG ~100 µs (轻载低反压)"),
    ("TLC 降维 pSLC", "16KB 页单态写", 8.0, 100.0, 250.0, "#e37400", "tPROG 100–250 µs"),
    ("传统独立 SLC", "4–16KB 页宽温写", 12.0, 100.0, 250.0, "#7b1fa2", "多无 PLP，直写落盘"),
    ("主流 3D TLC", "One-Shot 48–288KB", 8.0, 350.0, 1200.0, "#1a73e8", "ACK 6–10µs vs 落盘 0.4–1.2ms"),
    ("高密 3D QLC", "16KB IU + 大页合写", 12.0, 1500.0, 4000.0, "#5f6368", "落盘 1.5–4ms (未对齐触发RMW)"),
]

B_TOP = A_TOP
B_BOT = A_BOT

svg_b = []
for t, lbl in [(0.1, "0.1"), (1, "1"), (10, "10"), (100, "100"), (1000, "1ms"), (3000, "3ms")]:
    x = bx(t)
    svg_b.append(f'<line x1="{x:.1f}" y1="{B_TOP-4}" x2="{x:.1f}" y2="{B_BOT+2}" stroke="#e8eaed" stroke-width="1" stroke-dasharray="3,3"/>')
    svg_b.append(f'<text x="{x:.1f}" y="{B_BOT+16}" text-anchor="middle" font-size="9.5" fill="#5f6368">{lbl}</text>')

svg_b.append(f'<line x1="{B_LEFT}" y1="{B_BOT+2}" x2="{B_RIGHT}" y2="{B_BOT+2}" stroke="#bdc1c6" stroke-width="1"/>')
svg_b.append(f'<text x="{(B_LEFT+B_RIGHT)/2:.1f}" y="{B_BOT+32}" text-anchor="middle" font-size="10" font-weight="700" fill="#3c4043">4KB 写时延双口径：PLP 缓存 ACK vs. 真实介质落盘（µs，对数刻度）</text>')

for i, (name, sub, ack_us, m_lo, m_hi, col, note) in enumerate(rows_b):
    y0 = B_TOP + i * ROW_H
    yc = y0 + 17
    if "Gen 3" in name:
        svg_b.append(f'<rect x="2" y="{y0+1}" width="{B_RIGHT-2}" height="{ROW_H-4}" rx="5" fill="#fce8e6" opacity="0.55"/>')
    elif i % 2 == 1:
        svg_b.append(f'<rect x="2" y="{y0+1}" width="{B_RIGHT-2}" height="{ROW_H-4}" rx="4" fill="#fafbfc"/>')

    fw = "700" if ("Gen 3" in name or "TLC" == name[-3:]) else "600"
    svg_b.append(f'<text x="{B_LEFT-8}" y="{y0+15}" text-anchor="end" font-size="10.5" font-weight="{fw}" fill="{col if "Gen 3" in name else "#202124"}">{name}</text>')
    svg_b.append(f'<text x="{B_LEFT-8}" y="{y0+28}" text-anchor="end" font-size="8.5" fill="#5f6368">{sub}</text>')

    x_ack = bx(ack_us)
    x_lo = bx(m_lo)
    x_hi = bx(m_hi)

    if i >= 2:
        # Dashed connector showing the gap between PLP cache ACK and true media tPROG
        svg_b.append(f'<line x1="{x_ack:.1f}" y1="{yc}" x2="{x_lo:.1f}" y2="{yc}" stroke="{col}" stroke-width="1.6" stroke-dasharray="3,2" opacity="0.65"/>')

    # True media tPROG bar
    svg_b.append(f'<rect x="{x_lo:.1f}" y="{yc-7}" width="{max(6, x_hi-x_lo):.1f}" height="14" rx="3" fill="{col}" opacity="0.88"/>')
    # Frontend ACK circle
    svg_b.append(f'<circle cx="{x_ack:.1f}" cy="{yc}" r="4.8" fill="#ffffff" stroke="{col}" stroke-width="2.2"/>')

    if x_hi < B_RIGHT - 140:
        svg_b.append(f'<text x="{x_hi+7:.1f}" y="{yc+3.5}" font-size="8.6" font-weight="600" fill="{col}">{note}</text>')
    else:
        svg_b.append(f'<text x="{B_RIGHT-3:.1f}" y="{y0+36}" text-anchor="end" font-size="8.2" font-weight="600" fill="{col}">{note}</text>')

legend_b = f'''
<g transform="translate({B_LEFT-12}, {B_BOT+42})">
  <circle cx="5" cy="5" r="4.5" fill="#ffffff" stroke="#1a73e8" stroke-width="2.2"/>
  <text x="14" y="8.5" font-size="8.8" fill="#3c4043">前台 QD1 写 ACK（PLP DRAM 缓存）</text>
  <rect x="195" y="1" width="14" height="8" rx="2" fill="#1a73e8" opacity="0.88"/>
  <text x="214" y="8.5" font-size="8.8" fill="#3c4043">后端真实介质编程耗时（tPROG）</text>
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
    font-size: 16.5px;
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
    grid-template-columns: 536px 536px;
    gap: 12px;
  }}
  .card {{
    border: 1px solid #e0e3e7;
    border-radius: 8px;
    padding: 10px 6px 8px 6px;
    background: #ffffff;
  }}
  .card-title {{
    font-size: 12px;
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
    <div class="title">图 5：各介质形态单次 4KB 请求基础时延拆解（端到端读组成 vs. 写双口径）</div>
    <div class="subtitle">基准：QD1 无冲突理想路径（SPDK 轮询 vs. 内核中断参照）</div>
  </div>
  <div class="grid">
    <div class="card">
      <div class="card-title">A. 单次 4KB 随机读端到端耗时拆解（主导瓶颈迁移）</div>
      <svg width="530" height="440" viewBox="0 0 530 440">
        {"".join(svg_a)}
        {legend_a}
      </svg>
    </div>
    <div class="card">
      <div class="card-title">B. 单次 4KB 随机写：前台 PLP 缓存假象 vs. 真实介质落盘</div>
      <svg width="530" height="440" viewBox="0 0 530 440">
        {"".join(svg_b)}
        {legend_b}
      </svg>
    </div>
  </div>
  <div class="footer">
    注：Panel A 按 SPDK 用户态轮询模式（主机+PCIe ~3.5–4 µs）绘制，括号内标注 Linux 默认中断模式（额外 +10–15 µs）总耗时；可见当介质 tR 从 QLC（95 µs）→ TLC（42 µs）压低至 XL-FLASH Gen 3（3 µs）后，时延主导瓶颈从“介质感应（占 70–79%）”彻底迁移至“主控与主机协议栈（占 70%+）”。Panel B 揭示企业盘 QD1 写 6–12 µs 源于 PLP 电容保护 DRAM 缓存，真实 tPROG 跨度达 30 µs（XL-FLASH）至 4 ms（QLC），决定持续写入与混合负载下的真实反压上限。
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
