import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
HTML_PATH = os.path.join(SCRATCH, "render_fig7_llm_nand.html")
OUT_PNG = os.path.join(SCRATCH, "fig7_llm_nand_landscape.png")

html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1120px;
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "Roboto", sans-serif;
    color: #202124;
    padding: 16px 18px 14px 18px;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 2px solid #1a73e8;
    padding-bottom: 6px;
    margin-bottom: 12px;
  }
  .title {
    font-size: 15.5px;
    font-weight: 700;
    color: #1a73e8;
  }
  .subtitle {
    font-size: 10.5px;
    color: #5f6368;
  }
  .grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
  .quad {
    border: 1px solid #dadce0;
    border-radius: 8px;
    padding: 10px 12px;
    background: #ffffff;
    position: relative;
  }
  .quad.q1 { border-top: 4px solid #1a73e8; }
  .quad.q2 { border-top: 4px solid #00897b; }
  .quad.q3 { border-top: 4px solid #e37400; }
  .quad.q4 { border-top: 4px solid #d93025; }

  .q-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
  }
  .q-title {
    font-size: 12.5px;
    font-weight: 700;
  }
  .q1 .q-title { color: #1a73e8; }
  .q2 .q-title { color: #00695c; }
  .q3 .q-title { color: #b06000; }
  .q4 .q-title { color: #c5221f; }

  .q-chap {
    font-size: 9.5px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 10px;
  }
  .q1 .q-chap { background: #e8f0fe; color: #1a73e8; }
  .q2 .q-chap { background: #e0f2f1; color: #00695c; }
  .q3 .q-chap { background: #fef7e0; color: #b06000; }
  .q4 .q-chap { background: #fce8e6; color: #c5221f; }

  .root-box {
    font-size: 9.8px;
    line-height: 1.42;
    padding: 5px 8px;
    border-radius: 5px;
    margin-bottom: 8px;
    background: #f8f9fa;
    border-left: 3px solid #9aa0a6;
    color: #3c4043;
  }
  .q1 .root-box { border-left-color: #1a73e8; background: #f4f8ff; }
  .q2 .root-box { border-left-color: #00897b; background: #f2fbfa; }
  .q3 .root-box { border-left-color: #e37400; background: #fffaf0; }
  .q4 .root-box { border-left-color: #d93025; background: #fff5f5; }

  .paper-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .paper {
    display: grid;
    grid-template-columns: 126px 1fr 86px;
    align-items: center;
    gap: 8px;
    padding: 5px 7px;
    border: 1px solid #eceff1;
    border-radius: 5px;
    background: #ffffff;
  }
  .p-name {
    font-size: 10px;
    font-weight: 700;
    color: #202124;
    line-height: 1.25;
  }
  .p-venue {
    display: block;
    font-size: 8.4px;
    font-weight: 600;
    color: #5f6368;
    margin-top: 1px;
  }
  .p-mech {
    font-size: 9.3px;
    color: #3c4043;
    line-height: 1.32;
  }
  .p-metric {
    font-size: 9px;
    font-weight: 700;
    text-align: center;
    padding: 3px 4px;
    border-radius: 4px;
    line-height: 1.2;
  }
  .q1 .p-metric { background: #e8f0fe; color: #174ea6; }
  .q2 .p-metric { background: #e0f2f1; color: #004d40; }
  .q3 .p-metric { background: #fef7e0; color: #a55200; }
  .q4 .p-metric { background: #fce8e6; color: #a50e0e; }

  .layer-bar {
    margin-top: 10px;
    display: grid;
    grid-template-columns: 120px repeat(4, 1fr);
    gap: 8px;
    align-items: center;
    background: #f1f3f4;
    border-radius: 6px;
    padding: 7px 10px;
  }
  .layer-lbl {
    font-size: 10px;
    font-weight: 700;
    color: #065A82;
  }
  .layer-pill {
    background: #ffffff;
    border: 1px solid #dadce0;
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 9.2px;
    line-height: 1.3;
  }
  .layer-pill strong { color: #202124; display: block; font-size: 9.5px; }
  .layer-pill span { color: #5f6368; }

  .footer {
    margin-top: 8px;
    font-size: 9.2px;
    color: #5f6368;
    line-height: 1.42;
  }
</style>
</head>
<body>
  <div class="header">
    <div class="title">图 11：大模型（LLM）负载映射到 NAND 闪存的四维学术研究全景与代表论文矩阵</div>
    <div class="subtitle">覆盖 FAST / SOSP / OSDI / MICRO / HPCA / ACL / IEEE CAL / arXiv（2024–2026）</div>
  </div>

  <div class="grid">
    <!-- Quadrant 1: Tail Latency -->
    <div class="quad q1">
      <div class="q-head">
        <div class="q-title">维度一：长尾时延与推理 SLO 治理</div>
        <div class="q-chap">第 7 节 · 表 10</div>
      </div>
      <div class="root-box">
        <strong>核心病灶：</strong>稀疏 KV 细粒度随机读与块设备粒度失配；Agentic 多轮并发写压垮读带宽（−60%）；RAG 图遍历与正文二次随机读串行叠加。
      </div>
      <div class="paper-list">
        <div class="paper">
          <div class="p-name">SolidAttention<span class="p-venue">USENIX FAST '26</span></div>
          <div class="p-mech">Token 级 K/V 交错合并 + 跨步块预取 + 微任务 DAG 重叠计算与 SSD I/O</div>
          <div class="p-metric">128K 提速 3.1×<br>内存省 98%</div>
        </div>
        <div class="paper">
          <div class="p-name">Janus<span class="p-venue">arXiv 2026</span></div>
          <div class="p-mech">面向 Agentic 稀疏 KV：预测驱动预取 + 读写干扰隔离缓解 60% 读降速</div>
          <div class="p-metric">压低 Append<br>Prefill 尾时延</div>
        </div>
        <div class="paper">
          <div class="p-name">Mooncake<span class="p-venue">USENIX FAST '25</span></div>
          <div class="p-mech">KVCache 中心 PD 分离 + DRAM/SSD 池化 + 过载早期拒绝守 TTFT/TBT SLO</div>
          <div class="p-metric">高载稳定<br>SLO 吞吐</div>
        </div>
        <div class="paper">
          <div class="p-name">PipeANN / ConStore<span class="p-venue">OSDI '25 / arXiv '26</span></div>
          <div class="p-mech">RAG 图遍历流水线化 + 投机内联正文预取（SICP）+ 共检索聚合布局</div>
          <div class="p-metric">检索时延降<br>25%–48%</div>
        </div>
      </div>
    </div>

    <!-- Quadrant 2: Bandwidth & Amplification -->
    <div class="quad q2">
      <div class="q-head">
        <div class="q-title">维度二：读写带宽瓶颈与 I/O 放大治理</div>
        <div class="q-chap">第 8 节 · 表 11</div>
      </div>
      <div class="root-box">
        <strong>核心病灶：</strong>单盘 PCIe 带宽较 HBM 低 2–3 个数量级；16KB NAND 页与神经元/注意力头访问失配导致严重读放大；Checkpoint 与 KV 带来巨额写流量。
      </div>
      <div class="paper-list">
        <div class="paper">
          <div class="p-name">LLM in a Flash<span class="p-venue">Apple · ACL '24</span></div>
          <div class="p-mech">Windowing 滑窗复用 + Row-Column Bundling 合并连续读块消除随机读放大</div>
          <div class="p-metric">GPU 提速 20–25×<br>CPU 4–5×</div>
        </div>
        <div class="paper">
          <div class="p-name">PowerInfer-2<span class="p-venue">SOSP '24 / arXiv</span></div>
          <div class="p-mech">神经元簇级 UFS/NAND I/O 流水线 + 冷热分层缓存消除端侧小包读放大</div>
          <div class="p-metric">手机端流畅<br>运行 47B</div>
        </div>
        <div class="paper">
          <div class="p-name">InstInfer / Cambricon<span class="p-venue">HPCA / MICRO '24</span></div>
          <div class="p-mech">CSD 盘内 Attention 计算 / NPU+NAND Chiplet 绕开 PCIe 外部总线墙</div>
          <div class="p-metric">释放盘内<br>高聚合带宽</div>
        </div>
        <div class="paper">
          <div class="p-name">HBF / LoomKV / AITurbo<span class="p-venue">FAST '26 / arXiv '26</span></div>
          <div class="p-mech">16-Die TSV 高带宽闪存 + GPU 无损块压缩 + 分组 Checkpoint I/O 消减放大</div>
          <div class="p-metric">单栈 TB/s 级<br>降读写放大</div>
        </div>
      </div>
    </div>

    <!-- Quadrant 3: Write Endurance -->
    <div class="quad q3">
      <div class="q-head">
        <div class="q-title">维度三：写寿命耗竭与磨损治理</div>
        <div class="q-chap">第 9 节 · 表 12</div>
      </div>
      <div class="root-box">
        <strong>核心病灶：</strong>生产级 Agentic 长上下文日写 81–240 TB KV 状态，叠加 16KB 页与 24–64 MB 大 Block 写放大（WAF），导致 5 年质保 TLC SSD 不足 1 年即耗尽寿命。
      </div>
      <div class="paper-list">
        <div class="paper">
          <div class="p-name">Gandalf (Flash Shall Not Die)<span class="p-venue">arXiv Oct 2026</span></div>
          <div class="p-mech">注意力语义分级：短命 Linear 状态留 DRAM，高复用 Full-Attention KV 进 SSD</div>
          <div class="p-metric">SSD 寿命<br>延长 7.3×</div>
        </div>
        <div class="paper">
          <div class="p-name">HiFC / KiF<span class="p-venue">2025 / IEEE CAL '26</span></div>
          <div class="p-mech">GDS 绕开 DRAM 将 1.98 TiB/天 KV 写入隔离至高耐久 pSLC 区（6,000 TiB TBW）</div>
          <div class="p-metric">3年 TCO 降 4.5×<br>吞吐 4.1×</div>
        </div>
        <div class="paper">
          <div class="p-name">KVNAND / Dict-KV<span class="p-venue">arXiv '25 / '26</span></div>
          <div class="p-mech">量化 65B 5 年 143 TB 写耗；稀疏字典编码将动态 KV 写转为静态闪存查表</div>
          <div class="p-metric">大幅削减写耗<br>能效 6.8×</div>
        </div>
        <div class="paper">
          <div class="p-name">FDP + Relaxed Retention<span class="p-venue">Samsung/PSU '26</span></div>
          <div class="p-mech">NVMe FDP 冷热流隔离（90% 利用率 WAF≈1）+ 短保持期弱编程释放 P/E</div>
          <div class="p-metric">WAF→~1.0<br>寿命潜力 10–50×</div>
        </div>
      </div>
    </div>

    <!-- Quadrant 4: Reliability & Fault Tolerance -->
    <div class="quad q4">
      <div class="q-head">
        <div class="q-title">维度四：介质可靠性、读干扰与容错协同</div>
        <div class="q-chap">第 10 节 · 表 13</div>
      </div>
      <div class="root-box">
        <strong>核心病灶：</strong>热权重/RAG 索引高频循环读引爆 3D NAND 读干扰与 Read Reclaim 雪崩；存内推理受 CMOS 面积限制难以部署重型 LDPC，高位比特翻转致困惑度暴涨。
      </div>
      <div class="paper-list">
        <div class="paper">
          <div class="p-name">Read Disturb 实证研究<span class="p-venue">arXiv Aug 2026</span></div>
          <div class="p-mech">实测现代 SSD 读干扰触发读回收，揭示带宽周期跌至 ~1 MB/s 与秒级尾时延</div>
          <div class="p-metric">均值带宽掉 22%<br>最差掉 83.8%</div>
        </div>
        <div class="paper">
          <div class="p-name">NVLLM (OoO-ECDP)<span class="p-venue">arXiv 2026</span></div>
          <div class="p-mech">W2W 3D NAND 存内 FFN：检错/纠错解耦 + 乱序容错点积旁路，零精度损失</div>
          <div class="p-metric">仅 2.7% 面积<br>加速 16.7–37.9×</div>
        </div>
        <div class="paper">
          <div class="p-name">WISER / ECC-DNN / MCFlash<span class="p-venue">DATE / arXiv '26</span></div>
          <div class="p-mech">权重位翻转编码避高错态 + 实数域线性约束纠错 + 动态 VREF 片内低错运算</div>
          <div class="p-metric">10K P/E 误码<br>&lt; 0.015%</div>
        </div>
        <div class="paper">
          <div class="p-name">分级校验与快速重算<span class="p-venue">工业界/CMX 实践</span></div>
          <div class="p-mech">静态权重强校验防 SDC；派生 KV 轻量检错后直接丢弃重算，规避重型重试</div>
          <div class="p-metric">零静默腐败<br>守尾时延确定性</div>
        </div>
      </div>
    </div>
  </div>

  <div class="layer-bar">
    <div class="layer-lbl">跨层协同演进主线</div>
    <div class="layer-pill"><strong>算法/语义层</strong><span>稀疏注意分级、字典编码、重算代纠错</span></div>
    <div class="layer-pill"><strong>系统/协议层</strong><span>预取合并、GDS 直连、NVMe FDP 隔离</span></div>
    <div class="layer-pill"><strong>器件/封装层</strong><span>XL-FLASH 512B/16-Plane、pSLC、HBF TSV</span></div>
    <div class="layer-pill"><strong>算存融合层</strong><span>W2W 键合存内 FFN、CSD 盘内 Attention</span></div>
  </div>

  <div class="footer">
    注：本图汇总了 2024–2026 年计算机体系结构与存储系统顶会及预印本中面向“大模型（LLM）+ NAND/SSD”的四大核心研究方向；四个维度高度耦合——例如读干扰引发的 Read Reclaim 同时恶化长尾时延与写放大，而注意力语义分级与细粒度介质重构（XL-FLASH / HBF）则是跨维度破局的共同支点。
  </div>
</body>
</html>
'''

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1120, "height": 760}, device_scale_factor=2)
    page.goto("file://" + HTML_PATH, wait_until="networkidle")
    h = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1120, "height": h})
    page.screenshot(path=OUT_PNG, full_page=True)
    browser.close()

print(f"Rendered {OUT_PNG} (height={h}px @ 2x)")
