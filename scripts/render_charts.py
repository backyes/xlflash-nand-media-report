import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_charts.html")

html = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Roboto", sans-serif;
    color: #202124;
    padding: 20px;
  }
  .figure-card {
    width: 1120px;
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 10px;
    padding: 18px 20px 14px 20px;
    margin-bottom: 32px;
  }
  .fig-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1px solid #e8eaed;
    padding-bottom: 8px;
    margin-bottom: 12px;
  }
  .fig-title {
    font-size: 16px;
    font-weight: 700;
    color: #1a73e8;
  }
  .fig-sub {
    font-size: 11.5px;
    color: #5f6368;
  }
  .panels {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }
  .panel {
    display: flex;
    flex-direction: column;
  }
  .panel-title {
    font-size: 13.5px;
    font-weight: 700;
    color: #202124;
    margin-bottom: 6px;
  }
  canvas {
    width: 530px;
    height: 310px;
    display: block;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 14px;
    margin-top: 6px;
    font-size: 11px;
    color: #3c4043;
  }
  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .swatch {
    width: 16px;
    height: 0;
    display: inline-block;
  }
  .fig-footer {
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px dashed #dadce0;
    font-size: 11px;
    color: #5f6368;
    line-height: 1.45;
  }
</style>
</head>
<body>

<div id="fig1" class="figure-card">
  <div class="fig-header">
    <div class="fig-title">图 2：SSD 与 Flash 带宽“剪刀差”与读时延“双轨分叉”演进曲线（2008–2027）</div>
    <div class="fig-sub">对数纵坐标（Log Scale）  •  基于公开原厂数据与 ISSCC / FMS 披露整理</div>
  </div>
  <div class="panels">
    <div class="panel">
      <div class="panel-title">A. 带宽演进：主机/接口狂飙 vs. 阵列写吞吐（MB/s 或 MT/s）</div>
      <canvas id="c1"></canvas>
      <div id="l1" class="legend"></div>
    </div>
    <div class="panel">
      <div class="panel-title">B. 读时延分叉：主流容量线平台期 vs. SCM 下探 3 µs（µs）</div>
      <canvas id="c2"></canvas>
      <div id="l2" class="legend"></div>
    </div>
  </div>
  <div class="fig-footer">
    <b>关键解读：</b>（左）主机顺序读带宽增长 112×、NAND Die I/O 增长 96×，而主流单 Die 持续写吞吐仅增长约 25×，形成显著“剪刀差”；（右）NVMe 取代 AHCI 压缩协议时延后，主流 TLC/QLC 受多态电压限制停滞在 35–90 µs，而 Z-NAND / XL-FLASH Gen 3 借 16-Plane 与 CBA 键合下探至 3 µs。
  </div>
</div>

<div id="fig2" class="figure-card">
  <div class="fig-header">
    <div class="fig-title">图 3：单盘 IOPS 拐点跃迁、3D 堆叠与“寿命企稳 vs. 擦除块膨胀”曲线（2008–2027）</div>
    <div class="fig-sub">对数纵坐标（Log Scale）  •  展现 512B AI 细粒度拐点与 3D 堆叠隐性代价</div>
  </div>
  <div class="panels">
    <div class="panel">
      <div class="panel-title">A. 随机读 IOPS（K IOPS）与 3D NAND 堆叠层数（Layers）</div>
      <canvas id="c3"></canvas>
      <div id="l3" class="legend"></div>
    </div>
    <div class="panel">
      <div class="panel-title">B. 原生擦写寿命（P/E）与单物理 Block 体积膨胀（MB）</div>
      <canvas id="c4"></canvas>
      <div id="l4" class="legend"></div>
    </div>
  </div>
  <div class="fig-footer">
    <b>关键解读：</b>（左）2026–2027 年受 AI GPU 直连与 512B 细粒度读取驱动，单盘 IOPS 从百万级跃升至 1,800 万（GP2）；（右）3D CTF 成功将 2D 微缩末期跌破 1K P/E 的寿命稳回 3K–5K P/E，但高堆叠令单物理 Block 从 0.5 MB 膨胀至 64–128 MB，倒逼 FDP/ZNS 与小块 XL-FLASH 兴起。
  </div>
</div>

<script>
const ERAS = [
  { start: 2008, end: 2013.5, label: '2D+SATA', bg: 'rgba(26,115,232,0.03)' },
  { start: 2013.5, end: 2022.5, label: '3D+NVMe', bg: 'rgba(19,115,51,0.045)' },
  { start: 2022.5, end: 2027, label: '键合+AI', bg: 'rgba(234,134,0,0.05)' }
];

function fmt(v) {
  if (v >= 10000) return (v/1000).toFixed(0) + 'K';
  if (v >= 1000) return (v/1000).toFixed(v%1000===0?0:1) + 'K';
  if (v < 10 && v % 1 !== 0) return v.toFixed(1);
  return String(v);
}

function drawPanel(canvasId, legendId, cfg) {
  const canvas = document.getElementById(canvasId);
  const dpr = 2;
  const W = 530, H = 310;
  canvas.width = W * dpr;
  canvas.height = H * dpr;
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  const pad = { top: 24, right: 16, bottom: 28, left: 48 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;
  const xMin = 2008, xMax = 2027;
  const lmin = Math.log10(cfg.minY);
  const lmax = Math.log10(cfg.maxY);

  const xPx = x => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
  const yPx = y => pad.top + plotH - ((Math.log10(y) - lmin) / (lmax - lmin)) * plotH;

  // Era shading
  ctx.font = '600 10.5px "Noto Sans CJK SC", sans-serif';
  ERAS.forEach((era, i) => {
    const x1 = xPx(era.start), x2 = xPx(era.end);
    ctx.fillStyle = era.bg;
    ctx.fillRect(x1, pad.top, x2 - x1, plotH);
    if (i > 0) {
      ctx.save();
      ctx.strokeStyle = '#dadce0';
      ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(x1, pad.top); ctx.lineTo(x1, pad.top + plotH); ctx.stroke();
      ctx.restore();
    }
    ctx.fillStyle = '#5f6368';
    ctx.textAlign = 'center';
    ctx.fillText(era.label, (x1 + x2) / 2, pad.top - 7);
  });

  // Grid & Y ticks
  ctx.font = '10.5px "Roboto", monospace';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'middle';
  cfg.yTicks.forEach(v => {
    const py = yPx(v);
    ctx.strokeStyle = '#e8eaed';
    ctx.lineWidth = 0.8;
    ctx.beginPath(); ctx.moveTo(pad.left, py); ctx.lineTo(pad.left + plotW, py); ctx.stroke();
    ctx.fillStyle = '#5f6368';
    ctx.fillText(fmt(v), pad.left - 6, py);
  });

  // Axes border
  ctx.strokeStyle = '#bdc1c6';
  ctx.lineWidth = 1;
  ctx.strokeRect(pad.left, pad.top, plotW, plotH);

  // X ticks
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';
  [2008, 2011, 2014, 2017, 2020, 2023, 2025, 2027].forEach(yr => {
    const px = xPx(yr);
    ctx.fillStyle = '#5f6368';
    ctx.fillText(String(yr), px, pad.top + plotH + 6);
  });

  // Series
  cfg.series.forEach(s => {
    ctx.save();
    ctx.strokeStyle = s.color;
    ctx.lineWidth = 2.4;
    if (s.dashed) ctx.setLineDash([5, 4]);
    ctx.beginPath();
    s.points.forEach((pt, idx) => {
      const px = xPx(pt[0]), py = yPx(pt[1]);
      if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.restore();

    s.points.forEach(pt => {
      const px = xPx(pt[0]), py = yPx(pt[1]);
      ctx.beginPath();
      ctx.arc(px, py, 3.2, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = s.color;
      ctx.stroke();
    });
  });

  // Callout annotations
  (cfg.annotations || []).forEach(a => {
    const px = xPx(a.x), py = yPx(a.y);
    ctx.save();
    ctx.font = '600 10px "Noto Sans CJK SC", sans-serif';
    const tw = ctx.measureText(a.text).width;
    const bx = px + (a.dx || 0);
    const by = py + (a.dy || 0);
    // Leader line
    ctx.strokeStyle = a.color;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(px, py);
    ctx.lineTo(bx + (a.align === 'right' ? -4 : 4), by);
    ctx.stroke();

    // Pill box
    const padX = 5, boxH = 17;
    const rx = a.align === 'right' ? bx - tw - padX*2 : bx;
    const ry = by - boxH/2;
    ctx.fillStyle = a.bg || '#ffffff';
    ctx.strokeStyle = a.color;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(rx, ry, tw + padX*2, boxH, 4);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = a.color;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(a.text, rx + padX, by + 0.5);
    ctx.restore();
  });

  // Legend
  const leg = document.getElementById(legendId);
  leg.innerHTML = cfg.series.map(s => {
    const style = s.dashed ? `border-top:2px dashed ${s.color};` : `border-top:2.5px solid ${s.color};`;
    return `<span class="legend-item"><span class="swatch" style="${style}"></span><span>${s.name}</span></span>`;
  }).join('');
}

// Panel 1: Bandwidth
drawPanel('c1', 'l1', {
  minY: 10, maxY: 60000,
  yTicks: [10, 50, 200, 1000, 5000, 20000, 50000],
  series: [
    { name: 'SSD 整盘顺序读 (MB/s)', color: '#1a73e8', dashed: false,
      points: [[2008,250],[2010,520],[2012,550],[2014,2200],[2016,3500],[2019,6900],[2022,14000],[2025,14800],[2026,28000],[2027,28000]] },
    { name: 'NAND Die I/O (MT/s)', color: '#137333', dashed: false,
      points: [[2008,50],[2010,200],[2012,400],[2014,533],[2016,800],[2019,1200],[2021,1600],[2022,2400],[2024,3200],[2025,3600],[2026,4800],[2027,4800]] },
    { name: '单 Die 持续写吞吐 (MB/s)', color: '#e37400', dashed: true,
      points: [[2008,15],[2010,25],[2014,50],[2016,80],[2019,130],[2022,200],[2025,280],[2026,350],[2027,400]] }
  ],
  annotations: [
    { x: 2014, y: 2200, dx: -10, dy: -26, align: 'right', text: 'NVMe PCIe 3.0 破局', color: '#1a73e8', bg: '#e8f0fe' },
    { x: 2026, y: 28000, dx: -14, dy: 20, align: 'right', text: 'PCIe 6.0 (28 GB/s, 112×)', color: '#1a73e8', bg: '#e8f0fe' },
    { x: 2026, y: 4800, dx: -14, dy: 18, align: 'right', text: 'BiCS10 / Gen3 (4.8 GT/s)', color: '#137333', bg: '#e6f4ea' },
    { x: 2025, y: 280, dx: -12, dy: 24, align: 'right', text: '阵列写吞吐剪刀差 (~25×)', color: '#b06000', bg: '#fef7e0' }
  ]
});

// Panel 2: Latency
drawPanel('c2', 'l2', {
  minY: 2, maxY: 240,
  yTicks: [3, 5, 10, 20, 40, 80, 150],
  series: [
    { name: '主流 SSD QD1 读 (µs)', color: '#1a73e8', dashed: false,
      points: [[2008,150],[2010,120],[2014,85],[2016,75],[2019,68],[2022,58],[2025,52],[2026,48],[2027,45]] },
    { name: '主流 MLC/TLC tR (µs)', color: '#e37400', dashed: true,
      points: [[2008,45],[2010,55],[2014,70],[2016,60],[2019,50],[2022,45],[2025,40],[2026,38],[2027,35]] },
    { name: '高密 QLC tR (µs)', color: '#d93025', dashed: true,
      points: [[2018,140],[2022,110],[2025,90],[2026,85],[2027,80]] },
    { name: 'ULL SSD QD1 读 (µs)', color: '#7b1fa2', dashed: false,
      points: [[2017,10],[2018,15],[2021,15],[2025,13],[2026,10],[2027,9]] },
    { name: 'SLC / SCM 介质 tR (µs)', color: '#137333', dashed: false,
      points: [[2008,22],[2014,20],[2018,3.0],[2019,4.0],[2022,4.0],[2026,3.0],[2027,3.0]] }
  ],
  annotations: [
    { x: 2018, y: 140, dx: 8, dy: -16, align: 'left', text: 'QLC 16态 tR 80–140 µs', color: '#d93025', bg: '#fce8e6' },
    { x: 2025, y: 40, dx: -14, dy: 22, align: 'right', text: '主流 TLC tR ~40 µs', color: '#b06000', bg: '#fef7e0' },
    { x: 2026, y: 10, dx: -14, dy: -18, align: 'right', text: 'GP2/ULL 整盘 ~10 µs', color: '#7b1fa2', bg: '#f3e8fd' },
    { x: 2026, y: 3.0, dx: -14, dy: -2, align: 'right', text: 'XL-FLASH Gen3: 3 µs', color: '#137333', bg: '#e6f4ea' }
  ]
});

// Panel 3: IOPS & 3D Layers
drawPanel('c3', 'l3', {
  minY: 18, maxY: 35000,
  yTicks: [20, 50, 200, 1000, 5000, 20000],
  series: [
    { name: 'AI 超高 IOPS 盘 (K IOPS)', color: '#137333', dashed: false,
      points: [[2018,750],[2021,1500],[2025,3500],[2026,10000],[2027,18000]] },
    { name: '主流企业级 4K IOPS (K)', color: '#1a73e8', dashed: false,
      points: [[2008,35],[2010,90],[2014,450],[2016,700],[2019,1400],[2022,2500],[2025,3400],[2026,4500],[2027,5500]] },
    { name: '3D NAND 堆叠层数 (Layers)', color: '#e37400', dashed: true,
      points: [[2014,24],[2016,48],[2018,64],[2019,96],[2021,176],[2022,232],[2024,286],[2025,321],[2026,332],[2027,430]] }
  ],
  annotations: [
    { x: 2026, y: 10000, dx: -14, dy: -16, align: 'right', text: 'GP1 10M → GP2 18M (512B)', color: '#137333', bg: '#e6f4ea' },
    { x: 2025, y: 3400, dx: -14, dy: 30, align: 'right', text: '主流 TLC ~3.4–5.5M (4KB)', color: '#1a73e8', bg: '#e8f0fe' },
    { x: 2025, y: 321, dx: -14, dy: -20, align: 'right', text: '321L → 430L+ 堆叠', color: '#b06000', bg: '#fef7e0' }
  ]
});

// Panel 4: Endurance & Block Size
drawPanel('c4', 'l4', {
  minY: 0.3, maxY: 450000,
  yTicks: [0.5, 5, 50, 500, 3000, 30000, 200000],
  series: [
    { name: 'SLC / XL-FLASH 寿命 (P/E)', color: '#137333', dashed: false,
      points: [[2008,100000],[2014,60000],[2018,80000],[2019,100000],[2026,200000],[2027,200000]] },
    { name: '主流容量介质寿命 (P/E)', color: '#1a73e8', dashed: false,
      points: [[2008,10000],[2010,5000],[2012,3000],[2014,1000],[2016,3000],[2019,3000],[2022,3000],[2025,3500],[2027,3500]] },
    { name: '主流 TLC 单 Block 体积 (MB)', color: '#d93025', dashed: true,
      points: [[2008,0.5],[2010,2],[2014,4],[2016,8],[2019,16],[2022,32],[2025,48],[2026,64],[2027,72]] }
  ],
  annotations: [
    { x: 2026, y: 200000, dx: -14, dy: 16, align: 'right', text: 'XL-FLASH Gen3: 150K–250K', color: '#137333', bg: '#e6f4ea' },
    { x: 2014, y: 1000, dx: -10, dy: 24, align: 'right', text: '2D 15nm 寿命危机 (~1K)', color: '#1a73e8', bg: '#e8f0fe' },
    { x: 2019, y: 3000, dx: 8, dy: -20, align: 'left', text: '3D CTF 稳回 3K–5K P/E', color: '#1a73e8', bg: '#e8f0fe' },
    { x: 2026, y: 64, dx: -14, dy: 18, align: 'right', text: 'Block 膨胀 128× (64–128MB)', color: '#d93025', bg: '#fce8e6' }
  ]
});
</script>
</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    page = browser.new_page(viewport={"width": 1240, "height": 1400}, device_scale_factor=2)
    page.goto(f"file://{HTML_PATH}", wait_until="networkidle")
    page.locator("#fig1").screenshot(path=os.path.join(SCRATCH, "fig1_bandwidth_latency.png"))
    page.locator("#fig2").screenshot(path=os.path.join(SCRATCH, "fig2_iops_endurance.png"))
    browser.close()

print("Rendered fig1_bandwidth_latency.png and fig2_iops_endurance.png successfully!")
