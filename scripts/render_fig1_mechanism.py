import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_fig1_mechanism.html")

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
  }
  .fig-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1px solid #e8eaed;
    padding-bottom: 8px;
    margin-bottom: 14px;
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
  .grid {
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 20px;
    align-items: stretch;
  }
  .panel {
    display: flex;
    flex-direction: column;
  }
  .panel-title {
    font-size: 13.5px;
    font-weight: 700;
    color: #202124;
    margin-bottom: 10px;
  }
  /* Left panel: stacked breakdown bars */
  .bar-group {
    margin-bottom: 14px;
  }
  .bar-label-row {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    margin-bottom: 4px;
  }
  .bar-name { font-weight: 700; color: #202124; }
  .bar-total { font-weight: 700; font-family: "Roboto", monospace; }
  .bar-track {
    width: 100%;
    height: 28px;
    background: #f1f3f4;
    border-radius: 5px;
    overflow: hidden;
    display: flex;
    border: 1px solid #e0e0e0;
  }
  .seg {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10.5px;
    font-weight: 700;
    color: #ffffff;
    white-space: nowrap;
    overflow: hidden;
    border-right: 1px solid rgba(255,255,255,0.45);
  }
  .seg:last-child { border-right: none; }
  .c-pump { background: #1a73e8; }
  .c-rc { background: #e37400; }
  .c-sense { background: #d93025; }
  .c-rec { background: #5f6368; }
  .bar-note {
    font-size: 10.5px;
    color: #5f6368;
    margin-top: 3px;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 4px;
    padding-top: 8px;
    border-top: 1px solid #f1f3f4;
    font-size: 11px;
    color: #3c4043;
  }
  .leg-item { display: inline-flex; align-items: center; gap: 5px; }
  .dot { width: 11px; height: 11px; border-radius: 2px; display: inline-block; }

  /* Right panel: 6 hardware levers architecture box */
  .lever-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .lever {
    border: 1px solid #e0e0e0;
    border-left: 4px solid #1a73e8;
    border-radius: 6px;
    padding: 7px 10px;
    background: #fafbfc;
  }
  .lever.l-orange { border-left-color: #e37400; }
  .lever.l-blue { border-left-color: #1a73e8; }
  .lever.l-green { border-left-color: #137333; }
  .lever.l-purple { border-left-color: #7b1fa2; }
  .lever.l-red { border-left-color: #d93025; }
  .lever-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2px;
  }
  .lever-title {
    font-size: 12px;
    font-weight: 700;
    color: #202124;
  }
  .badge {
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 10px;
  }
  .b-orange { background: #fef7e0; color: #b06000; }
  .b-blue { background: #e8f0fe; color: #1a73e8; }
  .b-green { background: #e6f4ea; color: #137333; }
  .b-purple { background: #f3e8fd; color: #7b1fa2; }
  .b-red { background: #fce8e6; color: #d93025; }
  .lever-desc {
    font-size: 11px;
    color: #3c4043;
    line-height: 1.4;
  }
  .fig-footer {
    margin-top: 12px;
    padding-top: 8px;
    border-top: 1px dashed #dadce0;
    font-size: 11px;
    color: #5f6368;
    line-height: 1.45;
  }
</style>
</head>
<body>
<div id="fig" class="figure-card">
  <div class="fig-header">
    <div class="fig-title">图 4：一次 NAND 读操作（tR）的四阶段耗时拆解与 XL-FLASH 底层降延机制</div>
    <div class="fig-sub">参考 Kioxia ISSCC/JSSC 2020（Kouchi et al.）与 2026 Gen 3 CBA 公开披露示意</div>
  </div>
  <div class="grid">
    <!-- Left: Stacked horizontal comparison (proportional to 45us scale) -->
    <div class="panel">
      <div class="panel-title">A. 介质读时延 tR 四阶段典型耗时分解（按 45 µs 同比例尺）</div>

      <div class="bar-group">
        <div class="bar-label-row">
          <span class="bar-name">主流 3D TLC（16KB 页 / 4–6 Plane）</span>
          <span class="bar-total" style="color:#d93025;">~45 µs（老化 Read Retry 可飙至 >500 µs）</span>
        </div>
        <div class="bar-track">
          <div class="seg c-pump" style="width:15.5%;">升压 ~7µs</div>
          <div class="seg c-rc" style="width:31.1%;">WL/BL RC ~14µs</div>
          <div class="seg c-sense" style="width:42.2%;">2–4次多态感应 ~19µs</div>
          <div class="seg c-rec" style="width:11.2%;">恢复 ~5µs</div>
        </div>
        <div class="bar-note">8 个 Vth 态窄窗口 + 长 WL/BL 分布阻容 + 片内弱电荷泵，四阶段均受制于高密低成本版图。</div>
      </div>

      <div class="bar-group">
        <div class="bar-label-row">
          <span class="bar-name">TLC 降维 pSLC 模式（复用 16KB / 4–6 Plane）</span>
          <span class="bar-total" style="color:#b06000;">~20 µs（缩减 55%，但触及物理下限）</span>
        </div>
        <div class="bar-track">
          <div class="seg c-pump" style="width:13.3%;">~6µs</div>
          <div class="seg c-rc" style="width:20.0%;">WL/BL ~9µs</div>
          <div class="seg c-sense" style="width:6.7%;">~3µs</div>
          <div class="seg c-rec" style="width:4.4%;"></div>
          <div style="flex:1;background:#f8f9fa;display:flex;align-items:center;padding-left:8px;font-size:10.5px;color:#5f6368;">仅砍掉多态感应；长字线 RC 与弱电荷泵纹丝不动</div>
        </div>
        <div class="bar-note">固件改编码无法改变芯片物理长度与模拟供电架构，pSLC 读时延被锁死在 15–25 µs 区间。</div>
      </div>

      <div class="bar-group">
        <div class="bar-label-row">
          <span class="bar-name">XL-FLASH Gen 1/2 SLC（4KB 页 / 16 Plane / 12V VPP）</span>
          <span class="bar-total" style="color:#1a73e8;">~4.0 µs（较同代 TLC 快 11–12×）</span>
        </div>
        <div class="bar-track">
          <div class="seg c-pump" style="width:2.0%;"></div>
          <div class="seg c-rc" style="width:3.2%;"></div>
          <div class="seg c-sense" style="width:2.5%;"></div>
          <div class="seg c-rec" style="width:1.2%;"></div>
          <div style="flex:1;background:#e8f0fe;display:flex;align-items:center;padding-left:10px;font-size:11px;font-weight:700;color:#1a73e8;">4.0 µs（升压 ~0.8 + RC ~1.5 + 单次感应 ~1.2 + 恢复 ~0.5 µs）</div>
        </div>
        <div class="bar-note">16-Plane/4KB 利用 L² 平方律砍断 RC 延迟，外置 12V VPP 消除泵升爬坡，tPROG 压至 75 µs。</div>
      </div>

      <div class="bar-group" style="margin-bottom:6px;">
        <div class="bar-label-row">
          <span class="bar-name">XL-FLASH Gen 3（CBA 键合 + 先进高速 CMOS + 512B 优化）</span>
          <span class="bar-total" style="color:#137333;">3.0 µs（较 BiCS8 TLC 快 >13×）</span>
        </div>
        <div class="bar-track">
          <div class="seg c-pump" style="width:1.4%;"></div>
          <div class="seg c-rc" style="width:2.3%;"></div>
          <div class="seg c-sense" style="width:2.0%;"></div>
          <div class="seg c-rec" style="width:1.0%;"></div>
          <div style="flex:1;background:#e6f4ea;display:flex;align-items:center;padding-left:10px;font-size:11px;font-weight:700;color:#137333;">3.0 µs 均值（CBA 高速晶体管 + 垂直短互连 + 4.8 GT/s I/O，密度 +70%）</div>
        </div>
        <div class="bar-note">配合 512B 读取能效 +135% 与轻量硬判决 ECC，驱动 GP2 SSD 实现 1,800 万 IOPS 与 ~10 µs 整盘读。</div>
      </div>

      <div class="legend">
        <span class="leg-item"><span class="dot c-pump"></span>① 片内升压建压 (VPASS)</span>
        <span class="leg-item"><span class="dot c-rc"></span>② WL/BL 分布 RC 建立</span>
        <span class="leg-item"><span class="dot c-sense"></span>③ VREF 感应与积分判别</span>
        <span class="leg-item"><span class="dot c-rec"></span>④ 泄放恢复与锁存</span>
      </div>
    </div>

    <!-- Right: 6 Hardware Mechanisms -->
    <div class="panel">
      <div class="panel-title">B. XL-FLASH 全栈硬件降延六大核心杠杆</div>
      <div class="lever-list">
        <div class="lever l-orange">
          <div class="lever-head"><span class="lever-title">1. 16-Plane + 4KB 小页版图重构</span><span class="badge b-orange">削减 WL/BL RC 延迟</span></div>
          <div class="lever-desc">分布 RC 延迟满足 τ ≈ ½ r·c·L²（长度平方律）；缩短 WL/BL 长度将充放电时间压缩 4–10×。</div>
        </div>
        <div class="lever l-blue">
          <div class="lever-head"><span class="lever-title">2. 外置 12V VPP 高压直供</span><span class="badge b-blue">绕过片内弱电荷泵</span></div>
          <div class="lever-desc">外部强电源直接驱动未选中 WL 升至 VPASS，消除升压爬坡与压降，同时支撑 tPROG = 75 µs。</div>
        </div>
        <div class="lever l-purple">
          <div class="lever-head"><span class="lever-title">3. 电流模式基准 + 自动温度码刷新</span><span class="badge b-purple">压低模拟建立与温漂</span></div>
          <div class="lever-desc">抗 IR Drop 噪声快速分发基准；片内实时自动温补 VREF，把跨温漂移消灭在首次读取之前。</div>
        </div>
        <div class="lever l-red">
          <div class="lever-head"><span class="lever-title">4. SLC 单阈值 + 抗退化编程序列</span><span class="badge b-red">消灭多态扫描与 Read Retry</span></div>
          <div class="lever-desc">1 次 VREF 即可判别；收紧老化 Vth 分布下沿，全寿命期几乎不触发 Read Retry 尾时延飙升。</div>
        </div>
        <div class="lever l-green">
          <div class="lever-head"><span class="lever-title">5. Gen 3 CBA 晶圆键合 + 512B 优化</span><span class="badge b-green">4 µs → 3 µs 终极跨越</span></div>
          <div class="lever-desc">外围改用先进高速 CMOS 晶体管直贴阵列正下方，提密 70% 同时实现 3 µs tR 与 512B 能效 +135%。</div>
        </div>
        <div class="lever l-blue">
          <div class="lever-head"><span class="lever-title">6. 系统端协同（4.8 GT/s + 轻量 ECC）</span><span class="badge b-blue">锁死整盘 ~10 µs 端到端</span></div>
          <div class="lever-desc">512B 传输仅 ~0.11 µs（4KB 仅 ~0.85 µs），低 RBER 免去软判决 LDPC 迭代，释放 18M IOPS。</div>
        </div>
      </div>
    </div>
  </div>
  <div class="fig-footer">
    <b>本质洞察：</b>普通 pSLC 仅在编码层做“减法”，无法改变高密 TLC 芯片的长走线 RC 与弱电荷泵；XL-FLASH 则是用 3–4× 的每 GB 硅片面积与更复杂的供电/CBA 键合工艺，将 3D NAND 模拟读时延推进至电荷俘获物理的 3 µs 极限。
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
    page.locator("#fig").screenshot(path=os.path.join(SCRATCH, "fig1_tr_mechanism.png"))
    browser.close()

print("Rendered fig1_tr_mechanism.png successfully!")
