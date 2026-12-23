import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

COMMON_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1120px;
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "Roboto", sans-serif;
    color: #202124;
    padding: 18px 20px 16px 20px;
  }
  .hdr {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 2.5px solid #065A82;
    padding-bottom: 7px;
    margin-bottom: 14px;
  }
  .hdr-title { font-size: 16px; font-weight: 700; color: #065A82; letter-spacing: 0.2px; }
  .hdr-sub { font-size: 10.5px; color: #5f6368; }
  .foot {
    margin-top: 10px;
    font-size: 9.5px;
    color: #5f6368;
    border-top: 1px solid #e0e0e0;
    padding-top: 6px;
    display: flex;
    justify-content: space-between;
  }
"""

# ==============================================================================
# FIG 1: Five Paradigm Shifts (Legacy Block SSD vs Next-Gen AI-Native SSD)
# ==============================================================================
FIG1_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON_CSS}
  .shift-list {{ display: flex; flex-direction: column; gap: 9px; }}
  .shift-row {{
    display: grid;
    grid-template-columns: 165px 1fr 44px 1fr 195px;
    align-items: stretch;
    border: 1px solid #dadce0;
    border-radius: 7px;
    overflow: hidden;
    background: #fff;
  }}
  .dim-box {{
    background: linear-gradient(135deg, #065A82 0%, #1a73e8 100%);
    color: #fff;
    padding: 9px 11px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .dim-num {{ font-size: 9.5px; opacity: 0.85; font-weight: 700; letter-spacing: 0.5px; }}
  .dim-name {{ font-size: 12px; font-weight: 700; margin-top: 2px; line-height: 1.3; }}
  .old-box {{
    background: #fef6f5;
    padding: 8px 11px;
    border-right: 1px dashed #f5c6cb;
  }}
  .new-box {{
    background: #f0f7ff;
    padding: 8px 11px;
    border-left: 1px dashed #b6d4fe;
  }}
  .tag-old {{
    display: inline-block; font-size: 9px; font-weight: 700;
    background: #fce8e6; color: #c5221f; padding: 1px 6px; border-radius: 3px; margin-bottom: 3px;
  }}
  .tag-new {{
    display: inline-block; font-size: 9px; font-weight: 700;
    background: #d2e3fc; color: #174ea6; padding: 1px 6px; border-radius: 3px; margin-bottom: 3px;
  }}
  .box-h {{ font-size: 11.5px; font-weight: 700; color: #202124; margin-bottom: 2px; }}
  .box-p {{ font-size: 10px; color: #3c4043; line-height: 1.4; }}
  .arrow-box {{
    display: flex; align-items: center; justify-content: center;
    background: #f8f9fa; color: #1a73e8; font-size: 18px; font-weight: 900;
  }}
  .kpi-box {{
    background: #e6f4ea;
    padding: 8px 10px;
    border-left: 2px solid #137333;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .kpi-lbl {{ font-size: 9px; font-weight: 700; color: #137333; text-transform: uppercase; }}
  .kpi-val {{ font-size: 10.5px; font-weight: 700; color: #0d5224; margin-top: 2px; line-height: 1.35; }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 2：下一代 SSD 五大系统新思维跃迁（传统块设备范式 vs. AI-Native 存储系统范式）</div>
    <div class="hdr-sub">综合基线：Survey v12（56 篇学术前沿 + 五大原厂 + Gen5 商用盘实测）</div>
  </div>
  <div class="shift-list">
    <div class="shift-row">
      <div class="dim-box"><div class="dim-num">PARADIGM 01</div><div class="dim-name">寻址与粒度范式<br>对象语义化</div></div>
      <div class="old-box"><span class="tag-old">旧范式 · 固定块黑盒</span><div class="box-h">4KB/16KB 固定 LBA 块接口</div><div class="box-p">上层语义在 FTL 边界彻底丢失；Engram 64B–2KB 查表与 Agent 小文件承受 4×–32× 读放大；冷热混写引爆 GC。</div></div>
      <div class="arrow-box">➜</div>
      <div class="new-box"><span class="tag-new">新思维 · 语义多粒度内存层</span><div class="box-h">Sub-Page 行读取 + FDP 对象原生隔离</div><div class="box-p">支持 512B/1KB/2KB 细粒度按行直读与 256KB 流式块读双轨；硬件强制按对象（权重/KV/日志）分流，GC 零串扰。</div></div>
      <div class="kpi-box"><div class="kpi-lbl">关键指标跃迁</div><div class="kpi-val">RAF ≤ 1.2×（小粒度）<br>WAF_dev ≤ 1.05–1.15</div></div>
    </div>
    <div class="shift-row">
      <div class="dim-box"><div class="dim-num">PARADIGM 02</div><div class="dim-name">时延评估范式<br>混合确定性 SLA</div></div>
      <div class="old-box"><span class="tag-old">旧范式 · 均值/纯读口径</span><div class="box-h">单看 QD1 均值（~70µs）与纯读规格</div><div class="box-p">70/30 混合负载下 tPROG/tBERS 阻塞、无易失写缓存刷盘与 Host 锁竞争令 P99.9 飙升至 500–3,000+ µs。</div></div>
      <div class="arrow-box">➜</div>
      <div class="new-box"><span class="tag-new">新思维 · 混合长尾一等公民</span><div class="box-h">读绝对抢占 + 亚微秒挂起 + 硬件无锁提交</div><div class="box-p">硬件级 P/E Suspend/Resume 保障读不被写阻断；HBM 内 gio_uring 与 GPU Green Context 隔离计算/I/O 域。</div></div>
      <div class="kpi-box"><div class="kpi-lbl">关键指标跃迁</div><div class="kpi-val">AI-SCM P99.9 ≤ 35 µs<br>Gen6 TLC P99.9 ≤ 150 µs</div></div>
    </div>
    <div class="shift-row">
      <div class="dim-box"><div class="dim-num">PARADIGM 03</div><div class="dim-name">带宽利用范式<br>无倾斜 Plane 并发</div></div>
      <div class="old-box"><span class="tag-old">旧范式 · 标称总线峰值</span><div class="box-h">堆砌 PCIe 速率与理论顺序带宽</div><div class="box-p">随机 KV 访问触发 Balls-into-Bins 倾斜（FlashAccel 实证损失 52% 有效带宽）；控制器内部通道拥塞严重。</div></div>
      <div class="arrow-box">➜</div>
      <div class="new-box"><span class="tag-new">新思维 · 有效并发与预取隐藏</span><div class="box-h">32–96 Plane 轮转映射 + 双缓冲片上 SRAM</div><div class="box-p">片上 SRAM ≥ 2×BW×tR 隐藏介质时延；NandMmap 跨 Plane 均衡与 GroupWrite 消除尾核木桶效应。</div></div>
      <div class="kpi-box"><div class="kpi-lbl">关键指标跃迁</div><div class="kpi-val">有效带宽利用率 ≥ 85%<br>HBF 单栈 ≥ 1.0–2.0 TB/s</div></div>
    </div>
    <div class="shift-row">
      <div class="dim-box"><div class="dim-num">PARADIGM 04</div><div class="dim-name">可靠性与寿命范式<br>负载自适应弹性</div></div>
      <div class="old-box"><span class="tag-old">旧范式 · 刚性统一标称</span><div class="box-h">一刀切 1–3 DWPD + 10 年数据保持期</div><div class="box-p">KV Cache 日写百 TB 快速“杀盘”；而权重/Prefix/Engram 承受 10⁸+ 高频热读引爆读干扰雪崩与 Read Retry 尾时延。</div></div>
      <div class="arrow-box">➜</div>
      <div class="new-box"><span class="tag-new">新思维 · 读写分化 + AI 容错协同</span><div class="box-h">弹性保持期换 P/E + 抗读干扰偏压 + 位级 ECC</div><div class="box-p">瞬态 KV 用短保持期换 3×–5× P/E；热读区配低干扰读偏压；MSB 强保护 / LSB 跳过重试消除 Read Retry 毛刺。</div></div>
      <div class="kpi-box"><div class="kpi-lbl">关键指标跃迁</div><div class="kpi-val">抗读干扰 ≥ 10⁸–10⁹ 次<br>Read Retry 率 &lt; 10⁻⁶</div></div>
    </div>
    <div class="shift-row">
      <div class="dim-box"><div class="dim-num">PARADIGM 05</div><div class="dim-name">系统角色范式<br>近存计算与算力协同</div></div>
      <div class="old-box"><span class="tag-old">旧范式 · 被动数据搬运外设</span><div class="box-h">CPU 中转拷贝 + 全量数据回传 GPU</div><div class="box-p">冷 KV 全量回传导致 &gt;90% 带宽浪费在低分 Token；Host DRAM 拷贝与内核态中断吞噬 30%–50% 端到端时延。</div></div>
      <div class="arrow-box">➜</div>
      <div class="new-box"><span class="tag-new">新思维 · 近存过滤 + CXL/GPU 直连</span><div class="box-h">片上 Top-K 过滤/熵压缩 + GPUDirect/CXL.mem</div><div class="box-p">控制器集成指数位无损压缩（LoomKV）与近存内积筛选（InstAttention/CXL-PNM），GPU 零拷贝直访存储层。</div></div>
      <div class="kpi-box"><div class="kpi-lbl">关键指标跃迁</div><div class="kpi-val">无效流量缩减 5×–10×<br>协议开销占比 &lt; 15%</div></div>
    </div>
  </div>
  <div class="foot">
    <span>核心判断：下一代 SSD 竞争不再是单一“层数 + PCIe 代际”军备竞赛，而是跨介质-控制器-协议-AI 算法五层协同的系统工程。</span>
    <span>AI-Native SSD Whitepaper · Fig. 2</span>
  </div>
</body></html>
"""

# ==============================================================================
# FIG 2: L1-L5 Full-Stack Co-Design Architecture
# ==============================================================================
FIG2_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON_CSS}
  .arch {{ display: flex; flex-direction: column; gap: 8px; }}
  .layer {{
    display: grid;
    grid-template-columns: 150px 1fr;
    border-radius: 7px;
    border: 1.2px solid #dadce0;
    overflow: hidden;
  }}
  .l-badge {{
    padding: 9px 10px;
    color: #fff;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .l5 .l-badge {{ background: #174ea6; }}
  .l4 .l-badge {{ background: #065A82; }}
  .l3 .l-badge {{ background: #00796b; }}
  .l2 .l-badge {{ background: #e37400; }}
  .l1 .l-badge {{ background: #b31412; }}
  .l-code {{ font-size: 9.5px; font-weight: 700; opacity: 0.9; }}
  .l-name {{ font-size: 12px; font-weight: 700; margin-top: 2px; line-height: 1.25; }}
  .l-body {{
    padding: 8px 10px;
    background: #fafbfc;
    display: grid;
    gap: 8px;
  }}
  .cols-6 {{ grid-template-columns: repeat(6, 1fr); }}
  .cols-4 {{ grid-template-columns: repeat(4, 1fr); }}
  .cols-3 {{ grid-template-columns: repeat(3, 1fr); }}
  .card {{
    background: #fff;
    border: 1px solid #d2d6dc;
    border-radius: 5px;
    padding: 6px 8px;
  }}
  .card-t {{ font-size: 10.5px; font-weight: 700; color: #202124; margin-bottom: 2px; }}
  .card-d {{ font-size: 9.3px; color: #5f6368; line-height: 1.35; }}
  .obj-card {{ border-top: 3px solid #1a73e8; }}
  .obj-card.c2 {{ border-top-color: #00897b; }}
  .obj-card.c3 {{ border-top-color: #1e8e3e; }}
  .obj-card.c4 {{ border-top-color: #e37400; }}
  .obj-card.c5 {{ border-top-color: #8e24aa; }}
  .obj-card.c6 {{ border-top-color: #d93025; }}
  .pill {{
    display: inline-block; margin-top: 3px; font-size: 8.5px; font-weight: 700;
    padding: 1px 5px; border-radius: 3px; background: #e8f0fe; color: #174ea6;
  }}
  .connector {{
    text-align: center; font-size: 9.5px; font-weight: 700; color: #065A82;
    letter-spacing: 0.4px; margin: -3px 0;
  }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 3：下一代 AI-Native SSD L1–L5 全栈协同重构架构与六大 AI 对象通路</div>
    <div class="hdr-sub">打通介质物理层、确定性控制器、片上近存算子、CXL/GPU 直连协议与跨对象编排</div>
  </div>
  <div class="arch">
    <div class="layer l5">
      <div class="l-badge"><div class="l-code">LAYER 5 · 负载语义层</div><div class="l-name">六大 AI 对象<br>跨介质协同编排</div></div>
      <div class="l-body cols-6">
        <div class="card obj-card"><div class="card-t">① 模型权重/MoE</div><div class="card-d">大块顺序/专家热读，高吞吐优先</div><span class="pill">➜ HBF / Gen6 TLC</span></div>
        <div class="card obj-card c2"><div class="card-t">② 活跃 KV Cache</div><div class="card-d">高频写+长尾敏感，低 WA 优先</div><span class="pill">➜ CXL / AI-SCM</span></div>
        <div class="card obj-card c3"><div class="card-t">③ Prefix 共享 KV</div><div class="card-d">多请求并发重读，抗读干扰优先</div><span class="pill">➜ AI-SCM / FDP TLC</span></div>
        <div class="card obj-card c4"><div class="card-t">④ 冷 KV/Attention</div><div class="card-d">稀疏 Top-K 检索，近存过滤优先</div><span class="pill">➜ HBF / 近存 SSD</span></div>
        <div class="card obj-card c5"><div class="card-t">⑤ AgentFS 记忆</div><div class="card-d">小文件版本更新，细粒度写优先</div><span class="pill">➜ AI-SCM / ZNS</span></div>
        <div class="card obj-card c6"><div class="card-t">⑥ Engram 查表</div><div class="card-d">64B–2KB 按行直读，低 tR 优先</div><span class="pill">➜ CXL / Row-SSD</span></div>
      </div>
    </div>
    <div class="connector">▼  语义透传：FDP Stream ID / Sub-Page Row-Read / Retention Hint / Top-K Filter Command  ▼</div>
    <div class="layer l4">
      <div class="l-badge"><div class="l-code">LAYER 4 · 互联协议层</div><div class="l-name">GPU 直连与<br>双模低开销协议栈</div></div>
      <div class="l-body cols-4">
        <div class="card"><div class="card-t">PCIe 6.0/7.0 + CXL 3.1/4.0 双模</div><div class="card-d">同时支持 NVMe 块流（14–56 GB/s）与 CXL.mem 64B 缓存行直访（&lt; 250 ns 热命中）</div></div>
        <div class="card"><div class="card-t">GPUDirect Storage / Load-Store</div><div class="card-d">GPU 经 PCIe Switch/CXL Fabric 零拷贝直达 SSD 缓冲区，彻底绕过 Host CPU 与页缓存</div></div>
        <div class="card"><div class="card-t">HBM 内无锁 gio_uring + 域隔离</div><div class="card-d">SQ/CQ 驻留 HBM 并配合硬件计算/I/O 域隔离（Green Context），消除内核中断与锁抖动</div></div>
        <div class="card"><div class="card-t">NVMe 2.x+ AI 扩展命令集</div><div class="card-d">新增 512B/1KB/2KB Row-Read、对象级 FDP Placement、读干扰/磨损遥测主动上报</div></div>
      </div>
    </div>
    <div class="connector">▼  零拷贝数据面 + 命令下推（Pushdown）  ▼</div>
    <div class="layer l3">
      <div class="l-badge"><div class="l-code">LAYER 3 · 近存算子层</div><div class="l-name">控制器片上<br>轻量近存加速引擎</div></div>
      <div class="l-body cols-4">
        <div class="card"><div class="card-t">位级熵感知无损压缩（LoomKV 式）</div><div class="card-d">拆分 BF16/FP8 指数高字节与尾数低字节流式压/解，压缩比 1.35×–1.6×，解压 &lt; 1 µs</div></div>
        <div class="card"><div class="card-t">近存向量内积与 Top-K 过滤</div><div class="card-d">在通道/控制器端执行粗粒度 Query-Key 评分，仅回传高分块，PCIe 流量缩减 5×–10×</div></div>
        <div class="card"><div class="card-t">N-gram/Engram 硬件哈希行读取</div><div class="card-d">片上多哈希偏移映射 + 聚合小行打包，单次请求并行取回多路稀疏嵌入向量</div></div>
        <div class="card"><div class="card-t">AgentFS 元数据/索引卸载</div><div class="card-d">片上轻量 KV/目录树缓存与增量日志合并，消除 POSIX 小文件 4×–10× 元数据写放大</div></div>
      </div>
    </div>
    <div class="connector">▼  确定性队列调度 &amp; 无倾斜 Plane 映射  ▼</div>
    <div class="layer l2">
      <div class="l-badge"><div class="l-code">LAYER 2 · 控制器/FTL 层</div><div class="l-name">确定性调度与<br>硬件隔离微架构</div></div>
      <div class="l-body cols-4">
        <div class="card"><div class="card-t">读绝对抢占 + 亚微秒 P/E 挂起</div><div class="card-d">写/擦除操作支持 ≤ 5–10 µs 粒度 Suspend/Resume，读请求零等待插队，彻底压平 P99.9</div></div>
        <div class="card"><div class="card-t">双缓冲预取 SRAM + NandMmap</div><div class="card-d">配 SRAM ≥ 2×BW×tR 隐藏读时延；跨 Plane 轮转映射 + 256KB GroupWrite 消除 52% 倾斜损失</div></div>
        <div class="card"><div class="card-t">硬件级 FDP 流隔离 + PLP 日志</div><div class="card-d">彻底取代无保护写缓存：轻量非易失日志（MRAM/SLC）+ 按对象分流，无后台 GC 抖动</div></div>
        <div class="card"><div class="card-t">AI 数值感知非对称 ECC</div><div class="card-d">指数/符号位（MSB）强 LDPC 护航，尾数低位（LSB）允许旁路软判决，避免 Read Retry 雪崩</div></div>
      </div>
    </div>
    <div class="connector">▼  高速 Toggle/ONFI 4.8–8.0 GT/s 接口 + 多 Plane 独立字线控制  ▼</div>
    <div class="layer l1">
      <div class="l-badge"><div class="l-code">LAYER 1 · 介质物理层</div><div class="l-name">3D NAND 物理<br>与封装级重构</div></div>
      <div class="l-body cols-4">
        <div class="card"><div class="card-t">1–2 µs 级超短位线 SLC/XL-FLASH</div><div class="card-d">继续缩短 BL 长度、高速字线斜坡预充与双边驱动，突破 3 µs 门槛向 1.5–2.0 µs 迈进</div></div>
        <div class="card"><div class="card-t">32–96 Plane + Sub-Page 独立感应</div><div class="card-d">解耦“物理页”与“感应颗粒”，支持 512B/1KB/2KB 子页按需充电感应，降低读能耗与 RAF</div></div>
        <div class="card"><div class="card-t">HBF 3D 堆叠与 CBA 混合键合</div><div class="card-d">8–16 Die 垂直互连 + 逻辑底座（CBA）直连 GPU 中介层，单栈提供 0.8–2.0 TB/s 超高带宽</div></div>
        <div class="card"><div class="card-t">弹性保持期与抗读干扰物理区</div><div class="card-d">物理分区提供“10⁹ 次抗热读偏压区”与“短保持期（天/周级）超高 P/E 瞬态写区”</div></div>
      </div>
    </div>
  </div>
  <div class="foot">
    <span>架构要义：用 L1–L2 解决“物理确定性与并行倾斜”，用 L3–L4 消除“CPU/PCIe 搬运浪费”，用 L5 实现“按对象精准匹配介质成本”。</span>
    <span>AI-Native SSD Whitepaper · Fig. 3</span>
  </div>
</body></html>
"""

# ==============================================================================
# FIG 3: 6 AI Objects x 8 Next-Gen SSD Capabilities Heatmap Matrix
# ==============================================================================
FIG3_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON_CSS}
  table {{ width: 100%; border-collapse: collapse; font-size: 10px; }}
  th {{
    background: #065A82; color: #fff; padding: 8px 6px; text-align: center;
    border: 1px solid #044361; font-weight: 700; line-height: 1.3;
  }}
  th.left {{ text-align: left; padding-left: 10px; width: 175px; }}
  td {{
    padding: 7px 6px; text-align: center; border: 1px solid #dadce0; line-height: 1.3;
  }}
  td.obj {{
    text-align: left; padding-left: 10px; font-weight: 700; color: #202124; background: #f8f9fa;
  }}
  td.obj small {{ display: block; font-weight: 400; color: #5f6368; font-size: 8.8px; margin-top: 2px; }}
  .lv3 {{ background: #d93025; color: #fff; font-weight: 700; }}
  .lv2 {{ background: #f9ab00; color: #202124; font-weight: 700; }}
  .lv1 {{ background: #e8f0fe; color: #174ea6; font-weight: 600; }}
  .lv0 {{ background: #f1f3f4; color: #80868b; }}
  .legend {{
    display: flex; gap: 18px; align-items: center; margin-top: 10px; font-size: 10px; color: #3c4043;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 6px; }}
  .swatch {{ width: 14px; height: 14px; border-radius: 3px; display: inline-block; }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 4：六大 AI 存储对象对下一代 SSD 八大硬件改进方向的优先级热力矩阵</div>
    <div class="hdr-sub">依据对象访问粒度、读写比、热读频次与延迟敏感度量化分级</div>
  </div>
  <table>
    <thead>
      <tr>
        <th class="left">AI 存储对象类别</th>
        <th>超低 tR &amp;<br>混合 P99.9</th>
        <th>多 Plane &amp;<br>HBF 高带宽</th>
        <th>Sub-Page<br>512B–2KB 行读</th>
        <th>FDP 流隔离<br>&amp; 低 WAF</th>
        <th>弹性保持期<br>高写耐久</th>
        <th>10⁸–10⁹<br>抗读干扰</th>
        <th>片上过滤<br>&amp; 熵压缩</th>
        <th>CXL.mem /<br>GPU 直连</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="obj">① 模型权重 / MoE 专家<small>ZeRO / FlexGen / FLINT / HBF</small></td>
        <td class="lv2">高<br><small>MoE 按需</small></td>
        <td class="lv3">极高<br><small>核心瓶颈</small></td>
        <td class="lv1">中<br><small>稀疏神经元</small></td>
        <td class="lv0">低<br><small>静态只读</small></td>
        <td class="lv0">低<br><small>偶发更新</small></td>
        <td class="lv3">极高<br><small>热点专家</small></td>
        <td class="lv2">高<br><small>权重量化压</small></td>
        <td class="lv3">极高<br><small>直通 HBM</small></td>
      </tr>
      <tr>
        <td class="obj">② 活跃 KV Cache<small>Beluga / CXL-PNM / NVLLM</small></td>
        <td class="lv3">极高<br><small>逐 Token 尾延</small></td>
        <td class="lv3">极高<br><small>读写并发</small></td>
        <td class="lv1">中<br><small>按块/页取</small></td>
        <td class="lv3">极高<br><small>防 GC 抖动</small></td>
        <td class="lv3">极高<br><small>日写百 TB</small></td>
        <td class="lv1">中<br><small>周期淘汰</small></td>
        <td class="lv3">极高<br><small>指数位压缩</small></td>
        <td class="lv3">极高<br><small>CXL / gio_uring</small></td>
      </tr>
      <tr>
        <td class="obj">③ Prefix Cache / 共享 KV<small>SolidAttention / MiniMax-M4</small></td>
        <td class="lv3">极高<br><small>TTFT 决胜</small></td>
        <td class="lv2">高<br><small>多路扇出</small></td>
        <td class="lv1">中<br><small>Chunk 对齐</small></td>
        <td class="lv2">高<br><small>冷热分层</small></td>
        <td class="lv2">高<br><small>系统提示更新</small></td>
        <td class="lv3">极高<br><small>公共前缀热读</small></td>
        <td class="lv2">高<br><small>省容量 40%</small></td>
        <td class="lv3">极高<br><small>跨节点池化</small></td>
      </tr>
      <tr>
        <td class="obj">④ 冷 KV / Attention 状态<small>Tutti / InstAttention / HiFC</small></td>
        <td class="lv2">高<br><small>解码窗口内</small></td>
        <td class="lv3">极高<br><small>长上下文扫读</small></td>
        <td class="lv2">高<br><small>按头/层取</small></td>
        <td class="lv2">高<br><small>冷热隔离</small></td>
        <td class="lv2">高<br><small>长会话持久化</small></td>
        <td class="lv2">高<br><small>反复重读</small></td>
        <td class="lv3">极高<br><small>Top-K 筛选</small></td>
        <td class="lv2">高<br><small>近存回传</small></td>
      </tr>
      <tr>
        <td class="obj">⑤ Agent 文件系统记忆<small>AgentFS / SMFS</small></td>
        <td class="lv2">高<br><small>多步工具调用</small></td>
        <td class="lv1">中<br><small>并发小 I/O</small></td>
        <td class="lv3">极高<br><small>小文件/元数据</small></td>
        <td class="lv3">极高<br><small>版本日志隔离</small></td>
        <td class="lv2">高<br><small>持续追加写</small></td>
        <td class="lv1">中<br><small>检索高频段</small></td>
        <td class="lv2">高<br><small>目录索引卸载</small></td>
        <td class="lv1">中<br><small>POSIX/NVMe</small></td>
      </tr>
      <tr>
        <td class="obj">⑥ N-gram / Engram 表<small>DeepSeek Engram / Strata</small></td>
        <td class="lv3">极高<br><small>异步预取红线</small></td>
        <td class="lv2">高<br><small>并发随机行读</small></td>
        <td class="lv3">极高<br><small>64B–2KB 按行</small></td>
        <td class="lv1">中<br><small>只读表分区</small></td>
        <td class="lv0">低<br><small>训练后固化</small></td>
        <td class="lv3">极高<br><small>高频词表热读</small></td>
        <td class="lv2">高<br><small>片上哈希聚合</small></td>
        <td class="lv3">极高<br><small>CXL / PCIe 预取</small></td>
      </tr>
    </tbody>
  </table>
  <div class="legend">
    <strong>需求优先级图例：</strong>
    <div class="leg-item"><span class="swatch lv3"></span><span><strong>极高（P0 决定性瓶颈）</strong>：必须由下一代硬件直接根治</span></div>
    <div class="leg-item"><span class="swatch lv2"></span><span><strong>高（P1 显著增益）</strong>：软硬协同显著改善 SLA/TCO</span></div>
    <div class="leg-item"><span class="swatch lv1"></span><span><strong>中（P2 辅助优化）</strong></span></div>
    <div class="leg-item"><span class="swatch lv0"></span><span><strong>低（非主要矛盾）</strong></span></div>
  </div>
  <div class="foot">
    <span>设计洞察：不存在单一介质通吃六类对象；将“高频写（②⑤）”与“超高频热读（①③⑥）”物理与机制解耦是下一代架构核心。</span>
    <span>AI-Native SSD Whitepaper · Fig. 4</span>
  </div>
</body></html>
"""

# ==============================================================================
# FIG 4: 2026-2030 Three Archetypes Quantitative Roadmap
# ==============================================================================
FIG4_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON_CSS}
  .cols {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}
  .arch-card {{
    border: 1.5px solid #dadce0;
    border-radius: 8px;
    overflow: hidden;
    background: #fff;
    display: flex;
    flex-direction: column;
  }}
  .arch-card.a1 {{ border-top: 5px solid #1a73e8; }}
  .arch-card.a2 {{ border-top: 5px solid #00897b; }}
  .arch-card.a3 {{ border-top: 5px solid #e37400; }}
  .ac-hdr {{ padding: 10px 12px 8px 12px; background: #f8f9fa; border-bottom: 1px solid #e0e0e0; }}
  .ac-tag {{ font-size: 9px; font-weight: 700; letter-spacing: 0.4px; text-transform: uppercase; }}
  .a1 .ac-tag {{ color: #1a73e8; }}
  .a2 .ac-tag {{ color: #00695c; }}
  .a3 .ac-tag {{ color: #b06000; }}
  .ac-title {{ font-size: 13.5px; font-weight: 700; color: #202124; margin-top: 2px; }}
  .ac-sub {{ font-size: 9.8px; color: #5f6368; margin-top: 2px; }}
  .ac-body {{ padding: 10px 12px; flex: 1; display: flex; flex-direction: column; gap: 8px; }}
  .metric {{
    background: #fafbfc; border: 1px solid #e8eaed; border-radius: 5px; padding: 6px 8px;
  }}
  .m-top {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px; }}
  .m-name {{ font-size: 10px; font-weight: 700; color: #3c4043; }}
  .m-gain {{ font-size: 9.5px; font-weight: 700; color: #137333; background: #e6f4ea; padding: 1px 5px; border-radius: 3px; }}
  .m-bar-wrap {{ display: grid; grid-template-columns: 120px 1fr; gap: 6px; align-items: center; font-size: 9.2px; white-space: nowrap; }}
  .bar-bg {{ height: 11px; background: #eceff1; border-radius: 3px; overflow: hidden; }}
  .bar-26 {{ height: 100%; background: #9aa0a6; border-radius: 3px; }}
  .bar-30-a1 {{ height: 100%; background: #1a73e8; border-radius: 3px; }}
  .bar-30-a2 {{ height: 100%; background: #00897b; border-radius: 3px; }}
  .bar-30-a3 {{ height: 100%; background: #e37400; border-radius: 3px; }}
  .m-note {{ font-size: 9px; color: #5f6368; margin-top: 3px; }}
  .ac-foot {{
    padding: 8px 12px; background: #f1f3f4; font-size: 9.5px; color: #202124; line-height: 1.4;
    border-top: 1px solid #e0e0e0;
  }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-title">图 5：2026 基准 → 2030 目标：下一代 SSD 三大分化形态量化演进路线图</div>
    <div class="hdr-sub">告别“通用一盘走天下”：面向 AI 内存层级分化为超低时延盘、HBF 高带宽盘与确定性大容量盘</div>
  </div>
  <div class="cols">
    <!-- Archetype 1 -->
    <div class="arch-card a1">
      <div class="ac-hdr">
        <div class="ac-tag">ARCHETYPE A · 超低时延内存缓存层</div>
        <div class="ac-title">AI-SCM 超低时延 SSD</div>
        <div class="ac-sub">XL-FLASH Gen3+ / Z-NAND / CXL 3.1+ 双模</div>
      </div>
      <div class="ac-body">
        <div class="metric">
          <div class="m-top"><span class="m-name">裸介质读时延 tR</span><span class="m-gain">↓ 40–50%</span></div>
          <div class="m-bar-wrap"><span>2026: 3–5 µs</span><div class="bar-bg"><div class="bar-26" style="width:72%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 1.5–2 µs</span><div class="bar-bg"><div class="bar-30-a1" style="width:32%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">70/30 混合 P99.9 时延</span><span class="m-gain">↓ 60–70%</span></div>
          <div class="m-bar-wrap"><span>2026: 80–120 µs</span><div class="bar-bg"><div class="bar-26" style="width:85%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 20–35 µs</span><div class="bar-bg"><div class="bar-30-a1" style="width:26%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">最小物理感应粒度</span><span class="m-gain">4×–8× 细化</span></div>
          <div class="m-bar-wrap"><span>2026: 4 KB</span><div class="bar-bg"><div class="bar-26" style="width:80%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 512B–1KB</span><div class="bar-bg"><div class="bar-30-a1" style="width:20%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">写寿命 &amp; 抗读干扰</span><span class="m-gain">10× 抗热读</span></div>
          <div class="m-note">60–100 DWPD 持续写；抗读干扰达 10⁹ 次热读零重试；支持 CXL.mem 64B 缓存行访问。</div>
        </div>
      </div>
      <div class="ac-foot"><strong>精准落位：</strong>活跃 KV 热层、共享 Prefix、Engram 高频行查表、AgentFS 元数据与 WAL 日志。</div>
    </div>

    <!-- Archetype 2 -->
    <div class="arch-card a2">
      <div class="ac-hdr">
        <div class="ac-tag">ARCHETYPE B · 高带宽闪存扩展层</div>
        <div class="ac-title">HBF 高带宽 AI 内存盘</div>
        <div class="ac-sub">8–16 Die 3D 堆叠 × 64–96 Plane + 硅中介层</div>
      </div>
      <div class="ac-body">
        <div class="metric">
          <div class="m-top"><span class="m-name">单栈有效读带宽</span><span class="m-gain">↑ 2.5×–4×</span></div>
          <div class="m-bar-wrap"><span>2026: ~0.5–0.8 TB/s</span><div class="bar-bg"><div class="bar-26" style="width:35%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 1.6–2.4 TB/s</span><div class="bar-bg"><div class="bar-30-a2" style="width:92%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">Plane 有效带宽利用率</span><span class="m-gain">48% → ≥85%</span></div>
          <div class="m-bar-wrap"><span>2026: ~48% (倾斜)</span><div class="bar-bg"><div class="bar-26" style="width:48%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: ≥85% (均衡)</span><div class="bar-bg"><div class="bar-30-a2" style="width:88%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">单栈容量密度（vs HBM）</span><span class="m-gain">8×–16× 容量</span></div>
          <div class="m-bar-wrap"><span>2026: 192–512 GB</span><div class="bar-bg"><div class="bar-26" style="width:36%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 1–2 TB/Stack</span><div class="bar-bg"><div class="bar-30-a2" style="width:95%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">片上预取与近存算力</span><span class="m-gain">5× 减搬运</span></div>
          <div class="m-note">配 32–64 MB 双缓冲 SRAM + 底座集成 Top-K 注意力粗筛与指数位解压引擎，能耗比 ≥ 40 GB/s/W。</div>
        </div>
      </div>
      <div class="ac-foot"><strong>精准落位：</strong>万亿参数 MoE 专家权重库、百万 Token 冷 KV 池、全量 Engram 条件记忆表。</div>
    </div>

    <!-- Archetype 3 -->
    <div class="arch-card a3">
      <div class="ac-hdr">
        <div class="ac-tag">ARCHETYPE C · 确定性大容量池化层</div>
        <div class="ac-title">AI-Capacity 确定性 SSD</div>
        <div class="ac-sub">PCIe 6.0/7.0 FDP TLC/QLC（升级主流 Gen5 盘）</div>
      </div>
      <div class="ac-body">
        <div class="metric">
          <div class="m-top"><span class="m-name">70/30 混合 P99.9 SLA</span><span class="m-gain">↓ 5×–10×</span></div>
          <div class="m-bar-wrap"><span>2026: 600–2500 µs</span><div class="bar-bg"><div class="bar-26" style="width:92%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 100–200 µs</span><div class="bar-bg"><div class="bar-30-a3" style="width:22%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">单盘顺序/有效读带宽</span><span class="m-gain">↑ 2×–4×</span></div>
          <div class="m-bar-wrap"><span>2026: 14 GB/s (Gen5)</span><div class="bar-bg"><div class="bar-26" style="width:28%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: 28–56 GB/s</span><div class="bar-bg"><div class="bar-30-a3" style="width:90%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">设备写放大 WAF_dev</span><span class="m-gain">3.5× → 1.05×</span></div>
          <div class="m-bar-wrap"><span>2026: 2.5–4.0×</span><div class="bar-bg"><div class="bar-26" style="width:82%"></div></div></div>
          <div class="m-bar-wrap"><span>2030: ≤ 1.05–1.15×</span><div class="bar-bg"><div class="bar-30-a3" style="width:25%"></div></div></div>
        </div>
        <div class="metric">
          <div class="m-top"><span class="m-name">写缓冲与弹性寿命</span><span class="m-gain">3× 实际寿命</span></div>
          <div class="m-note">标配 PLP 掉电保护 + 轻量非易失写缓冲（根治无写缓存抖动），支持 FDP 多流与弹性短保持期写区。</div>
        </div>
      </div>
      <div class="ac-foot"><strong>精准落位：</strong>训练 Checkpoint、PB 级 RAG 语料库、冷 Prefix 归档、大规模 Agent 长期记忆池。</div>
    </div>
  </div>
  <div class="foot">
    <span>基准对照：2026 基准盘综合 Kioxia XL-FLASH Gen2/3、早期 HBF 样片及华为 HWE72P453T8L007N 等 Gen5 TLC 实测/规格数据。</span>
    <span>AI-Native SSD Whitepaper · Fig. 5</span>
  </div>
</body></html>
"""

FIGS = [
    ("nextgen_fig1_paradigm_shift.png", FIG1_HTML),
    ("nextgen_fig2_fullstack_arch.png", FIG2_HTML),
    ("nextgen_fig3_object_matrix.png", FIG3_HTML),
    ("nextgen_fig4_roadmap_2030.png", FIG4_HTML),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1120, "height": 900}, device_scale_factor=2)
    for fname, html in FIGS:
        html_path = os.path.join(SCRATCH, fname.replace(".png", ".html"))
        out_path = os.path.join(SCRATCH, fname)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        page.goto("file://" + html_path, wait_until="networkidle")
        height = page.evaluate("document.body.scrollHeight")
        page.set_viewport_size({"width": 1120, "height": height})
        page.screenshot(path=out_path, full_page=True)
        print(f"Rendered {fname}: 1120x{height} (@2x)")
    browser.close()
