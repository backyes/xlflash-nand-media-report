import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

HTML = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1120px;
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "Roboto", sans-serif;
    color: #202124;
    padding: 18px 20px 16px 20px;
  }
  .hdr {
    display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
    border-bottom: 2.5px solid #065A82; padding-bottom: 7px; margin-bottom: 12px;
  }
  .hdr-title { font-size: 14.8px; font-weight: 700; color: #065A82; white-space: nowrap; }
  .hdr-sub { font-size: 9.8px; color: #5f6368; white-space: nowrap; }

  .top-row {
    display: grid; grid-template-columns: 1.05fr 1fr; gap: 12px; margin-bottom: 11px;
  }
  .box {
    border: 1.2px solid #dadce0; border-radius: 7px; overflow: hidden; background: #fafbfc;
  }
  .box-h {
    padding: 6.5px 11px; color: #fff; font-size: 11px; font-weight: 700;
    display: flex; justify-content: space-between; align-items: center;
  }
  .box-h.b1 { background: linear-gradient(90deg, #065A82, #1a73e8); }
  .box-h.b2 { background: linear-gradient(90deg, #00695c, #00897b); }
  .box-h span { font-size: 9px; opacity: 0.92; font-weight: 500; }
  .box-c { padding: 9px 11px; }

  /* Vth threshold diagram */
  .vth-row {
    display: grid; grid-template-columns: 82px 1fr 125px; gap: 8px; align-items: center;
    background: #fff; border: 1px solid #e2e6ea; border-radius: 5px; padding: 5px 8px; margin-bottom: 6px;
  }
  .vth-lbl { font-size: 10px; font-weight: 700; color: #065A82; }
  .vth-lbl small { display: block; font-size: 8.5px; color: #5f6368; font-weight: 400; }
  .vth-note { font-size: 8.8px; color: #3c4043; line-height: 1.3; }
  .formula {
    background: #e8f0fe; border-left: 3px solid #1a73e8; border-radius: 4px;
    padding: 6px 9px; font-size: 9.5px; color: #174ea6; line-height: 1.45; margin-top: 4px;
  }

  /* Granularity comparison */
  .gran-card {
    background: #fff; border: 1px solid #e2e6ea; border-radius: 5px; padding: 7px 9px; margin-bottom: 7px;
  }
  .gran-t { font-size: 10px; font-weight: 700; margin-bottom: 4px; display: flex; justify-content: space-between; }
  .gran-t.old { color: #b31412; }
  .gran-t.new { color: #00695c; }
  .wl-bar {
    display: flex; gap: 3px; height: 22px; margin-bottom: 4px;
  }
  .seg-all {
    flex: 1; background: #fce8e6; border: 1.2px solid #d93025; border-radius: 3px;
    display: flex; align-items: center; justify-content: center; font-size: 8.8px; font-weight: 700; color: #b31412;
  }
  .seg-hit {
    width: 18%; background: #00897b; border: 1.2px solid #004d40; border-radius: 3px;
    display: flex; align-items: center; justify-content: center; font-size: 8.5px; font-weight: 700; color: #fff;
  }
  .seg-off {
    flex: 1; background: #f1f3f4; border: 1px dashed #bdc1c6; border-radius: 3px;
    display: flex; align-items: center; justify-content: center; font-size: 8.3px; color: #80868b;
  }
  .gran-desc { font-size: 9px; color: #3c4043; line-height: 1.35; }

  /* Bottom 4-media progression */
  .bot-h {
    font-size: 11.2px; font-weight: 700; color: #065A82; margin-bottom: 7px;
    display: flex; justify-content: space-between; align-items: center;
  }
  .bot-h span { font-size: 9.2px; font-weight: 500; color: #5f6368; }
  .m4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }
  .mc {
    border: 1.2px solid #dadce0; border-radius: 7px; overflow: hidden; background: #fff;
    display: flex; flex-direction: column;
  }
  .mc.q { border-top: 4px solid #8e24aa; }
  .mc.t { border-top: 4px solid #e37400; }
  .mc.s { border-top: 4px solid #00897b; }
  .mc.x { border-top: 4px solid #1a73e8; }
  .mc-top { padding: 6.5px 9px; background: #f8f9fa; border-bottom: 1px solid #e8eaed; }
  .mc-badge { font-size: 8.6px; font-weight: 700; }
  .q .mc-badge { color: #7b1fa2; }
  .t .mc-badge { color: #b06000; }
  .s .mc-badge { color: #00695c; }
  .x .mc-badge { color: #174ea6; }
  .mc-title { font-size: 11.5px; font-weight: 700; color: #202124; margin-top: 1px; }
  .mc-body { padding: 7px 9px; flex: 1; font-size: 9.1px; color: #3c4043; line-height: 1.4; }
  .mc-body div { margin-bottom: 3.5px; }
  .mc-body strong { color: #202124; }
  .mc-kpi {
    padding: 5.5px 9px; font-size: 8.8px; font-weight: 700; border-top: 1px solid #e8eaed; line-height: 1.35;
  }
  .q .mc-kpi { background: #f3e5f5; color: #4a148c; }
  .t .mc-kpi { background: #fef7e0; color: #8c4a00; }
  .s .mc-kpi { background: #e0f2f1; color: #004d40; }
  .x .mc-kpi { background: #e8f0fe; color: #174ea6; }

  .foot {
    margin-top: 9px; font-size: 9.2px; color: #5f6368; border-top: 1px solid #e0e0e0;
    padding-top: 5px; display: flex; justify-content: space-between;
  }
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 4：入门图解——闪存读时延（Vth 水位 + RC 延迟）与访存颗粒度（分段子页感测）原理及四类介质改进阶梯</div>
    <div class="hdr-sub">面向初学者的物理直觉与微架构改造总览</div>
  </div>

  <div class="top-row">
    <!-- Left: Vth & Latency Physics -->
    <div class="box">
      <div class="box-h b1">原理 A：为什么 QLC → TLC → SLC → XL-FLASH 时延逐级暴降？<span>水位比对次数 × RC 延迟</span></div>
      <div class="box-c">
        <div class="vth-row">
          <div class="vth-lbl">QLC (4-bit)<small>16 档水位</small></div>
          <svg width="260" height="32" viewBox="0 0 260 32">
            <line x1="4" y1="28" x2="256" y2="28" stroke="#9aa0a6" stroke-width="1"/>
            <!-- 16 narrow peaks -->
            <g fill="#e1bee7" stroke="#8e24aa" stroke-width="1">
              <path d="M8,28 Q14,4 20,28"/><path d="M23,28 Q29,4 35,28"/><path d="M38,28 Q44,4 50,28"/><path d="M53,28 Q59,4 65,28"/>
              <path d="M68,28 Q74,4 80,28"/><path d="M83,28 Q89,4 95,28"/><path d="M98,28 Q104,4 110,28"/><path d="M113,28 Q119,4 125,28"/>
              <path d="M128,28 Q134,4 140,28"/><path d="M143,28 Q149,4 155,28"/><path d="M158,28 Q164,4 170,28"/><path d="M173,28 Q179,4 185,28"/>
              <path d="M188,28 Q194,4 200,28"/><path d="M203,28 Q209,4 215,28"/><path d="M218,28 Q224,4 230,28"/><path d="M233,28 Q239,4 245,28"/>
            </g>
          </svg>
          <div class="vth-note">最多 <strong>15 个</strong>参考电压<br>余量极窄，易触发 Retry</div>
        </div>

        <div class="vth-row">
          <div class="vth-lbl">TLC (3-bit)<small>8 档水位</small></div>
          <svg width="260" height="32" viewBox="0 0 260 32">
            <line x1="4" y1="28" x2="256" y2="28" stroke="#9aa0a6" stroke-width="1"/>
            <g fill="#ffe0b2" stroke="#e37400" stroke-width="1.2">
              <path d="M10,28 Q22,3 34,28"/><path d="M40,28 Q52,3 64,28"/><path d="M70,28 Q82,3 94,28"/><path d="M100,28 Q112,3 124,28"/>
              <path d="M130,28 Q142,3 154,28"/><path d="M160,28 Q172,3 184,28"/><path d="M190,28 Q202,3 214,28"/><path d="M220,28 Q232,3 244,28"/>
            </g>
          </svg>
          <div class="vth-note">最多 <strong>7 个</strong>参考电压<br>1-3-3 分页感测 45–65 µs</div>
        </div>

        <div class="vth-row">
          <div class="vth-lbl">SLC / XL-FLASH<small>2 档水位 (1-bit)</small></div>
          <svg width="260" height="32" viewBox="0 0 260 32">
            <line x1="4" y1="28" x2="256" y2="28" stroke="#9aa0a6" stroke-width="1"/>
            <path d="M20,28 Q58,2 96,28" fill="#d2e3fc" stroke="#1a73e8" stroke-width="1.6"/>
            <line x1="130" y1="3" x2="130" y2="28" stroke="#d93025" stroke-width="1.5" stroke-dasharray="3,2"/>
            <text x="134" y="13" font-size="9" fill="#d93025" font-weight="700">仅 1 次 Vref</text>
            <path d="M164,28 Q202,2 240,28" fill="#d2e3fc" stroke="#1a73e8" stroke-width="1.6"/>
          </svg>
          <div class="vth-note">仅 <strong>1 次</strong>比对 + 超短位线<br>XL-FLASH 降至 <strong>1.5–3 µs</strong></div>
        </div>

        <div class="formula">
          <strong>核心读时延公式：</strong> tR = t_WL斜坡(∝ R·C ∝ L²) + t_BL预充 + N_ref × t_感测 + t_泄放传输<br>
          降延抓手：① 减比特降 N_ref；② 短字/位线 + 双边驱动按 L² 砍 RC；③ 硬件 P/E 挂起保读不阻塞。
        </div>
      </div>
    </div>

    <!-- Right: Granularity Physics -->
    <div class="box">
      <div class="box-h b2">原理 B：如何打破“16 KB 物理页 + 4 KB ECC”锁死，细化至 512B–2KB？<span>三层颗粒度解耦</span></div>
      <div class="box-c">
        <div class="gran-card">
          <div class="gran-t old"><span>❌ 传统架构：整条 16 KB 字线同时加压 + 大码字纠错</span><span>RAF = 8×–32×</span></div>
          <div class="wl-bar"><div class="seg-all">16 KB 整条字线同步充电 &amp; 131,072 位感测放大器全开（仅需 512B–1KB 也必须整页读！）</div></div>
          <div class="gran-desc">三大锁死：① 整条字线无法局部开关；② 2–4 KB 长码字 LDPC 必须凑齐整块才可译码；③ 传统 NVMe 协议缺变长行读命令。</div>
        </div>

        <div class="gran-card">
          <div class="gran-t new"><span>✅ 下一代改进：分段字线局部感测 + 分层短码 ECC + 读写颗粒度解耦</span><span>RAF ≤ 1.2×–1.5×</span></div>
          <div class="wl-bar">
            <div class="seg-hit">目标子页<br>512B–2KB</div>
            <div class="seg-off">子段 2（休眠关断）</div>
            <div class="seg-off">子段 3（休眠关断）</div>
            <div class="seg-off">子段 4..N（省电 60%+）</div>
          </div>
          <div class="gran-desc">四大破局：① 局部开关仅激活目标子阵列；② SLC/XL 配 512B–1KB 短码 ECC，TLC/QLC 配 2KB 分层硬/软判决 ECC；③ 写侧大块聚合（GroupWrite）保寿命，读侧细粒度精准抽读；④ CBA 底座集成 64B 缓存行与多哈希行聚包。</div>
        </div>

        <div class="formula" style="background:#e0f2f1; border-left-color:#00897b; color:#004d40;">
          <strong>初学者口诀：</strong>“<strong>大块顺序写</strong>（省擦除、低 WAF），<strong>子页精准读</strong>（省带宽、省功耗），<strong>短码独立纠</strong>（不拖尾延）”——彻底解耦读写颗粒度！
        </div>
      </div>
    </div>
  </div>

  <!-- Bottom: 4-Media Differentiation -->
  <div class="bot-h">
    <span>四类介质形态（QLC → TLC → SLC → XL-FLASH）差异化降延与细粒度技术改进阶梯</span>
    <span>越向右：时延越逼近 DRAM 边界、颗粒度越细，但单位面积与 $/GB 成本相应升高</span>
  </div>
  <div class="m4">
    <div class="mc q">
      <div class="mc-top"><div class="mc-badge">LEVEL 1 · 极致密度大容量</div><div class="mc-title">QLC（4-bit/cell）</div></div>
      <div class="mc-body">
        <div><strong>物理约束：</strong>16 档水位极窄，强依赖长码 LDPC，无法强压微秒级裸 tR。</div>
        <div><strong>降延设计：</strong>快页（Lower）分级放置热索引 + 读取电压动态校准防 Retry + 硬件 P/E 挂起。</div>
        <div><strong>细粒度设计：</strong>2–4 KB 分层子块硬判决 ECC + 通道近存 Top-K 过滤等效减放大。</div>
      </div>
      <div class="mc-kpi">tR: 100–160µs → 65–90µs<br>有效粒度: 16KB → 2–4KB</div>
    </div>

    <div class="mc t">
      <div class="mc-top"><div class="mc-badge">LEVEL 2 · 确定性均衡主力</div><div class="mc-title">TLC（3-bit/cell）</div></div>
      <div class="mc-body">
        <div><strong>物理约束：</strong>8 档水位（1-3-3 映射），写脉冲长，冷热混写易爆长尾。</div>
        <div><strong>降延设计：</strong>CBA 16–32 Plane 双边驱动 + 弹性短保持期降 tPROG 35% + PLP 写日志 + 亚微秒挂起。</div>
        <div><strong>细粒度设计：</strong>2 KB 分段位线局部感测 + 2 KB 独立硬判决 LDPC 子码字（告别 512B 读改写）。</div>
      </div>
      <div class="mc-kpi">tR: 45–65µs → 25–35µs<br>混载 P99.9 ≤ 100–200µs · 2KB</div>
    </div>

    <div class="mc s">
      <div class="mc-top"><div class="mc-badge">LEVEL 3 · 高耐久高并发基座</div><div class="mc-title">标准 SLC（1-bit/cell）</div></div>
      <div class="mc-body">
        <div><strong>物理约束：</strong>仅 2 档水位 1 次比对，但传统 pSLC 借用 TLC 长位线，RC 延迟偏高。</div>
        <div><strong>降延设计：</strong>摆脱 pSLC 改用独立短位线 SLC 阵列 + 16–32 Plane + 10⁹ 抗读干扰偏压。</div>
        <div><strong>细粒度设计：</strong>低误码率天然适配 1 KB 短码 BCH/LDPC + 1 KB 子页局部感测；作 HBF/写日志基底。</div>
      </div>
      <div class="mc-kpi">tR: 15–25µs → 6–10µs<br>有效粒度: 4KB → 1KB 子页</div>
    </div>

    <div class="mc x">
      <div class="mc-top"><div class="mc-badge">LEVEL 4 · 内存级超低延极限</div><div class="mc-title">XL-FLASH（专用低延）</div></div>
      <div class="mc-body">
        <div><strong>物理约束：</strong>Gen3 已破 3 µs，瓶颈转向字线建立斜坡、感测判决与 ECC 译码耗时。</div>
        <div><strong>降延设计：</strong>超短子区块位线 + CBA 32–64 Plane 双边驱动 + 单周期短码硬件译码 + CXL 64B 缓存。</div>
        <div><strong>细粒度设计：</strong>512B–1KB 原生 Sub-Page 感应与短码 ECC 一一对应 + 片上多哈希行聚包。</div>
      </div>
      <div class="mc-kpi">tR: 3–5µs → 1.5–2.0µs<br>混载 P99.9 ≤ 20–35µs · 512B</div>
    </div>
  </div>

  <div class="foot">
    <span>核心启示：降低时延靠“减 Vref 比对 + 短导线砍 RC + 挂起不阻塞”，细化颗粒度靠“分段子页感测 + 短码分级 ECC + 读写颗粒解耦”。</span>
    <span>AI-Native SSD Whitepaper v2.1 · Fig. 4</span>
  </div>
</body></html>
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1120, "height": 900}, device_scale_factor=2)
    html_path = os.path.join(SCRATCH, "nextgen_fig_media_physics.html")
    out_path = os.path.join(SCRATCH, "nextgen_fig_media_physics.png")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    page.goto("file://" + html_path, wait_until="networkidle")
    h = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1120, "height": h})
    page.screenshot(path=out_path, full_page=True)
    print(f"Rendered nextgen_fig_media_physics.png: 1120x{h} (@2x)")
    browser.close()
