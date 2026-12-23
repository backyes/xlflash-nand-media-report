import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

# First render the brand-new Figure 1: Causal Deduction (5 Challenges x 6 AI Traits -> 4 Media Classes)
FIG_DEDUCTION_HTML = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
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
    border-bottom: 2.5px solid #065A82; padding-bottom: 7px; margin-bottom: 13px;
  }
  .hdr-title { font-size: 14.8px; font-weight: 700; color: #065A82; white-space: nowrap; }
  .hdr-sub { font-size: 9.8px; color: #5f6368; white-space: nowrap; }

  .top-grid {
    display: grid; grid-template-columns: 1fr 28px 1fr; gap: 6px; align-items: stretch;
  }
  .panel {
    border: 1.3px solid #dadce0; border-radius: 7px; overflow: hidden; background: #fafbfc;
  }
  .p-hdr {
    padding: 7px 11px; color: #fff; font-size: 11.5px; font-weight: 700;
    display: flex; justify-content: space-between; align-items: center;
  }
  .p-hdr.ch { background: linear-gradient(90deg, #b31412, #d93025); }
  .p-hdr.ai { background: linear-gradient(90deg, #065A82, #1a73e8); }
  .p-hdr span { font-size: 9.2px; opacity: 0.9; font-weight: 500; }
  .p-list { padding: 8px 10px; display: flex; flex-direction: column; gap: 6px; }
  .item {
    background: #fff; border: 1px solid #e0e3e7; border-radius: 5px;
    padding: 5.5px 8px; display: grid; grid-template-columns: 112px 1fr; gap: 7px; align-items: center;
  }
  .item-k { font-size: 10px; font-weight: 700; color: #202124; }
  .item-k.red { color: #b31412; }
  .item-k.blue { color: #065A82; }
  .item-v { font-size: 9.3px; color: #3c4043; line-height: 1.35; }
  .cross-col {
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; font-weight: 900; color: #065A82;
  }

  .mid-bar {
    margin: 9px 0;
    background: #fef7e0;
    border: 1.2px solid #f9ab00;
    border-radius: 6px;
    padding: 7px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
  }
  .mid-lbl {
    font-size: 10.5px; font-weight: 700; color: #b06000; white-space: nowrap;
  }
  .mid-txt {
    font-size: 9.6px; color: #3c4043; line-height: 1.4;
  }

  .bot-title {
    font-size: 11.5px; font-weight: 700; color: #065A82; margin-bottom: 7px;
    display: flex; align-items: center; gap: 8px;
  }
  .bot-title::before {
    content: "▼"; color: #1a73e8; font-size: 11px;
  }
  .media-grid {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px;
  }
  .m-card {
    border: 1.3px solid #dadce0; border-radius: 7px; overflow: hidden; background: #fff;
    display: flex; flex-direction: column;
  }
  .m-card.c1 { border-top: 4px solid #1a73e8; }
  .m-card.c2 { border-top: 4px solid #00897b; }
  .m-card.c3 { border-top: 4px solid #e37400; }
  .m-card.c4 { border-top: 4px solid #7b1fa2; }
  .mc-h { padding: 7px 9px 6px 9px; background: #f8f9fa; border-bottom: 1px solid #e8eaed; }
  .mc-tag { font-size: 8.8px; font-weight: 700; letter-spacing: 0.3px; }
  .c1 .mc-tag { color: #1a73e8; }
  .c2 .mc-tag { color: #00695c; }
  .c3 .mc-tag { color: #b06000; }
  .c4 .mc-tag { color: #6a1b9a; }
  .mc-name { font-size: 11.5px; font-weight: 700; color: #202124; margin-top: 1px; line-height: 1.25; }
  .mc-body { padding: 7px 9px; flex: 1; display: flex; flex-direction: column; gap: 5px; }
  .mc-from {
    font-size: 8.8px; background: #f1f3f4; color: #3c4043; padding: 3px 6px; border-radius: 4px; line-height: 1.3;
  }
  .mc-pts { font-size: 9.2px; color: #202124; line-height: 1.4; }
  .mc-pts div { margin-bottom: 2px; }
  .mc-foot {
    padding: 5.5px 9px; font-size: 8.8px; font-weight: 700; border-top: 1px solid #e8eaed;
  }
  .c1 .mc-foot { background: #e8f0fe; color: #174ea6; }
  .c2 .mc-foot { background: #e0f2f1; color: #004d40; }
  .c3 .mc-foot { background: #fef7e0; color: #8c4a00; }
  .c4 .mc-foot { background: #f3e5f5; color: #4a148c; }

  .foot {
    margin-top: 10px; font-size: 9.3px; color: #5f6368; border-top: 1px solid #e0e0e0;
    padding-top: 6px; display: flex; justify-content: space-between;
  }
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 1：第一性原理推导链——从“AI-Native SSD 五大挑战 × AI 负载六大特点”推导四类介质需求</div>
    <div class="hdr-sub">基线 Survey v12：带宽 / 寿命 / 长尾 / 稳定性 / 池化交叉推导</div>
  </div>

  <div class="top-grid">
    <div class="panel">
      <div class="p-hdr ch">维度 A：AI-Native SSD 面临的五大核心挑战<span>源自 Survey v12 实证</span></div>
      <div class="p-list">
        <div class="item"><div class="item-k red">① 带宽与并发挑战</div><div class="item-v">总线墙 + 16KB 读放大 + 随机访问 Plane 倾斜（FlashAccel 损失 52% 有效带宽）</div></div>
        <div class="item"><div class="item-k red">② 寿命与写放大挑战</div><div class="item-v">KV 日写百 TB 杀盘；冷热混写致 WAF 2.5–4.0×；刚性 10 年保持期过量编程磨损</div></div>
        <div class="item"><div class="item-k red">③ 长尾时延挑战</div><div class="item-v">70/30 混载 P99.9 飙至 600–3000+ µs；tPROG/tBERS 阻断；无易失写缓存同步刷盘</div></div>
        <div class="item"><div class="item-k red">④ 稳定性与可靠性</div><div class="item-v">10⁸+ 热读引爆读干扰与 Read Retry 尖刺；多租户干扰；83°C–85°C 温控断崖降频</div></div>
        <div class="item"><div class="item-k red">⑤ 池化与共享挑战</div><div class="item-v">单机私盘孤岛冗余；跨节点 CXL/NVMe-oF 池化跳数开销、缓存一致性与带宽争抢</div></div>
      </div>
    </div>

    <div class="cross-col">×</div>

    <div class="panel">
      <div class="p-hdr ai">维度 B：AI 负载的六大本质运行特点<span>Workload DNA</span></div>
      <div class="p-list">
        <div class="item"><div class="item-k blue">A. 读写极端极化</div><div class="item-v">权重/Engram 近 100% 静态热读 vs. 活跃 KV/Checkpoint 高频写且仅需短保持期</div></div>
        <div class="item"><div class="item-k blue">B. 粒度双峰撕裂</div><div class="item-v">256KB–16MB 权重流式吞吐并存于 64B–2KB 稀疏行读（Engram/AgentFS）</div></div>
        <div class="item"><div class="item-k blue">C. 强同步门控木桶</div><div class="item-v">TTFT/TPOT 强屏障同步，单盘 P99.99 尖刺即可令整批 GPU 算力空转</div></div>
        <div class="item"><div class="item-k blue">D. 稀疏可滤与熵结构</div><div class="item-v">&gt;90% 冷 KV 无效可近存筛除；BF16 指数位极度集中且低位尾数天然容错</div></div>
        <div class="item"><div class="item-k blue">E. 跨节点高频共享</div><div class="item-v">Prefix/权重/共享记忆需多 GPU 并发扇出，单机副本造成巨大容量与带宽浪费</div></div>
        <div class="item"><div class="item-k blue">F. 脉冲式混合稳态</div><div class="item-v">持续热读叠加周期性 Checkpoint/KV 驱逐海啸写，要求 7×24 稳态零掉速</div></div>
      </div>
    </div>
  </div>

  <div class="mid-bar">
    <div class="mid-lbl">⚡ 物理约束冲突（为什么单一介质物理上不可能通吃？）</div>
    <div class="mid-txt">超短位线低 tR/多 Plane 必然牺牲 4×–8× 比特密度（高成本）；高写耐久短保持期单元参数与 10⁹ 次抗热读偏压存在电压机制冲突；近 GPU 硅中介层极致带宽（TB/s）与跨机柜 PB 级共享池化存在物理互联距离互斥 → <strong>必然分化出四类正交的介质需求类别！</strong></div>
  </div>

  <div class="bot-title">推导结论：下一代 AI-Native 存储架构的四类核心介质需求与本质特征</div>
  <div class="media-grid">
    <div class="m-card c1">
      <div class="mc-h"><div class="mc-tag">需求类别 I · 超低延细粒度写/读</div><div class="mc-name">内存级超低时延介质<br>(AI-SCM / Sub-Page)</div></div>
      <div class="mc-body">
        <div class="mc-from"><strong>推导源：</strong>长尾③ + 寿命② × 粒度撕裂 B + 同步门控 C + 高频写 A</div>
        <div class="mc-pts">
          <div>• tR 1.5–2 µs；混载 P99.9 ≤ 35 µs</div>
          <div>• 512B/1KB 子页独立感应（RAF≤1.2×）</div>
          <div>• 60–100 DWPD + 亚微秒 P/E 挂起</div>
          <div>• CXL.mem 64B + gio_uring 直访</div>
        </div>
      </div>
      <div class="mc-foot">承接：活跃 KV / 热 Prefix / Engram 热表 / Agent 元数据</div>
    </div>

    <div class="m-card c2">
      <div class="mc-h"><div class="mc-tag">需求类别 II · 极高并发抗热读</div><div class="mc-name">近算力高带宽扩展介质<br>(HBF / Read-Centric)</div></div>
      <div class="mc-body">
        <div class="mc-from"><strong>推导源：</strong>带宽① + 稳定性④ × 静态热读 A + 稀疏可滤 D</div>
        <div class="mc-pts">
          <div>• 8–16 Die × 64–96 Plane 3D 堆叠</div>
          <div>• 单栈有效带宽 1.6–2.4 TB/s（≥85%）</div>
          <div>• 10⁹ 次抗读干扰偏压 + 位级非对称 ECC</div>
          <div>• 底座集成双缓冲 SRAM + Top-K/解压</div>
        </div>
      </div>
      <div class="mc-foot">承接：MoE/Dense 权重 / 百万冷 KV / 全量 Engram</div>
    </div>

    <div class="m-card c3">
      <div class="mc-h"><div class="mc-tag">需求类别 III · 确定性稳态容量</div><div class="mc-name">流隔离确定性容量介质<br>(FDP Gen6 TLC/QLC)</div></div>
      <div class="mc-body">
        <div class="mc-from"><strong>推导源：</strong>寿命② + 长尾③ + 稳定性④ × 脉冲稳态 F + TCO 约束</div>
        <div class="mc-pts">
          <div>• 标配 PLP 非易失日志（根治无缓存抖动）</div>
          <div>• 原生 FDP 硬流隔离（WAF ≤ 1.15×）</div>
          <div>• 混载 P99.9 ≤ 100–200 µs + 弹性短保持期</div>
          <div>• 温控“保读限写”稳态防断崖降频</div>
        </div>
      </div>
      <div class="mc-foot">承接：Checkpoint / 冷 Prefix / RAG / Agent 长期记忆</div>
    </div>

    <div class="m-card c4">
      <div class="mc-h"><div class="mc-tag">需求类别 IV · 跨节点共享织网</div><div class="mc-name">可组合池化共享介质层<br>(CXL 3.x / Fabric Pool)</div></div>
      <div class="mc-body">
        <div class="mc-from"><strong>推导源：</strong>池化⑤ + 稳定性④ × 跨节点高频共享 E + 弹性扩容</div>
        <div class="mc-pts">
          <div>• CXL 3.1/4.0 Switch 多主机零拷贝共享</div>
          <div>• GPUDirect Load-Store 绕过 CPU 转发</div>
          <div>• 硬件多租户隔离（邻居退化 NNI &lt; 5%）</div>
          <div>• 跨节点热点页动态迁移与磨损均衡</div>
        </div>
      </div>
      <div class="mc-foot">承接：多机共享 Prefix 池 / 集群 KV 池 / 弹性权重池</div>
    </div>
  </div>

  <div class="foot">
    <span>推导逻辑闭环：五大现实挑战定义“不能突破的底线”，六大 AI 负载特点决定“差异化分化方向”，二者正交锁定四类下一代介质需求。</span>
    <span>AI-Native SSD Whitepaper v2 · Fig. 1</span>
  </div>
</body></html>
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1120, "height": 900}, device_scale_factor=2)
    html_path = os.path.join(SCRATCH, "nextgen_fig0_challenge_to_media.html")
    out_path = os.path.join(SCRATCH, "nextgen_fig0_challenge_to_media.png")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(FIG_DEDUCTION_HTML)
    page.goto("file://" + html_path, wait_until="networkidle")
    h = page.evaluate("document.body.scrollHeight")
    page.set_viewport_size({"width": 1120, "height": h})
    page.screenshot(path=out_path, full_page=True)
    print(f"Rendered nextgen_fig0_challenge_to_media.png: 1120x{h} (@2x)")
    browser.close()
