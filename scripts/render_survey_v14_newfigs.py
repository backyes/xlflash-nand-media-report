import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

COMMON = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1120px; background: #ffffff;
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", "Roboto", sans-serif;
    color: #202124; padding: 16px 20px 14px 20px;
  }
  .hdr {
    display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
    border-bottom: 2.5px solid #065A82; padding-bottom: 6px; margin-bottom: 12px;
  }
  .hdr-t { font-size: 14.8px; font-weight: 700; color: #065A82; white-space: nowrap; }
  .hdr-s { font-size: 9.6px; color: #5f6368; white-space: nowrap; }
  .foot {
    margin-top: 9px; font-size: 9.1px; color: #5f6368; border-top: 1px solid #e0e0e0;
    padding-top: 5px; display: flex; justify-content: space-between;
  }
"""

# ==============================================================================
# NEW FIG 3: NAND First Principles (4 Physical Axioms -> 5 Core Engineering Bottlenecks)
# ==============================================================================
FIG3_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON}
  .main {{ display: grid; grid-template-columns: 360px 36px 1fr; gap: 6px; align-items: stretch; }}
  .col-h {{
    padding: 6.5px 10px; border-radius: 6px 6px 0 0; color: #fff; font-size: 11.2px; font-weight: 700;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .col-h.ax {{ background: linear-gradient(90deg, #065A82, #1a73e8); }}
  .col-h.pr {{ background: linear-gradient(90deg, #b31412, #d93025); }}
  .col-h span {{ font-size: 8.8px; opacity: 0.92; font-weight: 500; }}
  .col-b {{
    border: 1.2px solid #dadce0; border-top: none; border-radius: 0 0 6px 6px;
    background: #fafbfc; padding: 8px; display: flex; flex-direction: column; gap: 7px;
  }}
  .ax-card {{
    background: #fff; border: 1px solid #d2e3fc; border-left: 4px solid #1a73e8;
    border-radius: 5px; padding: 7px 9px; flex: 1;
  }}
  .ax-id {{ font-size: 9px; font-weight: 700; color: #1a73e8; letter-spacing: 0.3px; }}
  .ax-t {{ font-size: 11px; font-weight: 700; color: #202124; margin: 1px 0 3px 0; }}
  .ax-d {{ font-size: 9.2px; color: #3c4043; line-height: 1.4; }}

  .mid-arrow {{
    display: flex; flex-direction: column; justify-content: space-around; align-items: center;
    color: #065A82; font-size: 18px; font-weight: 900; padding: 26px 0;
  }}

  .pr-card {{
    background: #fff; border: 1px solid #f1d4d2; border-left: 4px solid #d93025;
    border-radius: 5px; padding: 6.5px 10px;
    display: grid; grid-template-columns: 165px 1fr; gap: 9px; align-items: center;
  }}
  .pr-card.p2 {{ border-left-color: #e37400; border-color: #f6dfc2; }}
  .pr-card.p3 {{ border-left-color: #8e24aa; border-color: #e4c9ec; }}
  .pr-card.p4 {{ border-left-color: #00796b; border-color: #c2e3df; }}
  .pr-card.p5 {{ border-left-color: #174ea6; border-color: #c6dafc; }}
  .pr-left {{ display: flex; flex-direction: column; gap: 2px; }}
  .pr-name {{ font-size: 11px; font-weight: 700; color: #202124; }}
  .pr-src {{
    display: inline-block; width: fit-content; font-size: 8.5px; font-weight: 700;
    padding: 1px 6px; border-radius: 3px; background: #e8f0fe; color: #174ea6;
  }}
  .pr-eq {{
    font-family: "Roboto Mono", monospace; font-size: 8.6px; color: #b31412; font-weight: 700; margin-top: 1px;
  }}
  .pr-right {{ font-size: 9.2px; color: #3c4043; line-height: 1.4; }}
  .pr-right strong {{ color: #202124; }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-t">图 3：NAND 闪存第一性原理因果树——从四大晶体管/阵列物理公理推导五大核心工程难点</div>
    <div class="hdr-s">Survey v14 · 第 2.6 节：本质物理约束决定系统级上限</div>
  </div>
  <div class="main">
    <div>
      <div class="col-h ax">底层物理原点：NAND 四大物理公理<span>不可绕过的半导体物理</span></div>
      <div class="col-b">
        <div class="ax-card">
          <div class="ax-id">AXIOM 1 · 量子隧穿与擦写不对称</div>
          <div class="ax-t">不可原地覆写（Erase-Before-Write）</div>
          <div class="ax-d">写靠局域高压 Fowler-Nordheim 隧穿注入电子（按页 ISPP，600–900 µs）；擦靠整阱反向高压抽出电子（必须按 16–64 MB 整块擦除，3–10 ms），每次隧穿留下不可逆氧化层界面缺陷。</div>
        </div>
        <div class="ax-card">
          <div class="ax-id">AXIOM 2 · 模拟电荷多档编码</div>
          <div class="ax-t">有限电压窗切分 2ᵏ 档 Vth 分布</div>
          <div class="ax-d">在 ~5–6V 有限电压窗塞入 1/3/4 bit（2/8/16 档高斯峰），相邻水位余量缩至百毫伏级；热泄漏（Retention）、Vpass 读干扰与邻单元耦合持续令分布展宽漂移。</div>
        </div>
        <div class="ax-card">
          <div class="ax-id">AXIOM 3 · 串联与长字线面积经济学</div>
          <div class="ax-t">NAND String + 16 KB 整行字线共享</div>
          <div class="ax-d">数十至上百单元串联省触点，同一金属字线横向串联 131,072+ 单元（16 KB 页）共享感测放大器——换取比 DRAM 低 10× 成本，却丧失字节级随机寻址能力。</div>
        </div>
        <div class="ax-card">
          <div class="ax-id">AXIOM 4 · 导线 RC 定律与香农纠错界</div>
          <div class="ax-t">τ ∝ R·C ∝ L² 与 2–4 KB 长码 LDPC</div>
          <div class="ax-d">高密阵列长导线延迟按长度平方增长（非选字线充电占大头）；高原生误码率（RBER）在信息论上强制要求 2–4 KB 长码字 LDPC 方可保 UBER ≤ 10⁻¹⁷。</div>
        </div>
      </div>
    </div>

    <div class="mid-arrow">
      <div>➜</div><div>➜</div><div>➜</div><div>➜</div><div>➜</div>
    </div>

    <div>
      <div class="col-h pr">必然导出的五大核心工程难点与数学下界<span>从物理器件到 FTL 系统级传导</span></div>
      <div class="col-b">
        <div class="pr-card">
          <div class="pr-left">
            <div class="pr-name">① 读放大（RAF）</div>
            <span class="pr-src">公理 3 + 公理 4</span>
            <div class="pr-eq">RAF = ⌈S_ECC / S_req⌉ = 4–32×</div>
          </div>
          <div class="pr-right"><strong>物理传导：</strong>整条 16 KB 字线被迫同步加压感应，且 2–4 KB LDPC 码字不可拆分译码；读取 512B/1KB 数据也必须搬运整码字/整页，总线与能耗被无效字节占满。</div>
        </div>
        <div class="pr-card p2">
          <div class="pr-left">
            <div class="pr-name">② 写放大（WAF）</div>
            <span class="pr-src">公理 1（页写 vs 块擦）</span>
            <div class="pr-eq">WAF ≈ 1/(1−u) ≈ (1+op)/(2·op)</div>
          </div>
          <div class="pr-right"><strong>物理传导：</strong>“页写（16 KB）/块擦（32 MB）”千倍粒度鸿沟迫使覆写异地追加，旧页变垃圾触发 FTL 垃圾回收（GC）搬移有效页；冷热混写下稳态 WAF 飙升至 2.5–4.0×。</div>
        </div>
        <div class="pr-card p3">
          <div class="pr-left">
            <div class="pr-name">③ 时延抖动（Tail Jitter）</div>
            <span class="pr-src">公理 1 + 公理 2 + 公理 3</span>
            <div class="pr-eq">tR : tPROG : tBERS ≈ 1 : 15 : 150</div>
          </div>
          <div class="pr-right"><strong>物理传导：</strong>不可中断的毫秒级写/擦与 GC 阻塞微秒级读；加之窄电压余量随机触发多轮 Read Retry 与 LDPC 软判决（单次读暴涨 5–20×），导致 P99.9 较均值劣化 10–40×。</div>
        </div>
        <div class="pr-card p4">
          <div class="pr-left">
            <div class="pr-name">④ 寿命耗竭（Endurance）</div>
            <span class="pr-src">公理 1 × 公理 2 × WAF</span>
            <div class="pr-eq">TBW_eff = (Cap × P/E) / WAF</div>
          </div>
          <div class="pr-right"><strong>物理传导：</strong>FN 隧穿持续击伤氧化层形成陷阱；比特数 k 越大、容忍陷阱密度呈指数崩跌（SLC 10⁵ → TLC 3k → QLC 1k P/E）；叠加 WAF 放大令高频写场景数月杀盘。</div>
        </div>
        <div class="pr-card p5">
          <div class="pr-left">
            <div class="pr-name">⑤ 小数据稀疏读取壁垒</div>
            <span class="pr-src">公理 2 + 3 + 4 + FTL 映射墙</span>
            <div class="pr-eq">4TB 盘 64B 映射表 = 256 GB DRAM!</div>
          </div>
          <div class="pr-right"><strong>三重死锁：</strong>（1）阵列无字节独立选通，离散小读无法摊薄整行 RC 与能耗；（2）每点触发完整 tR + 长码 ECC，有效带宽按稀疏度崩塌；（3）FTL 映射粒度从 4KB 缩至 64B 会令 L2P 表暴涨 64×（4 GB → 256 GB），击穿盘内 DRAM 物理上限！</div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot">
    <span>第一性原理启示：NAND 五大工程难点并非固件写得不好，而是四条半导体物理公理的必然映射；破解之道唯有软硬跨层重构。</span>
    <span>NAND Flash Survey v14 · Fig. 3</span>
  </div>
</body></html>
"""

# ==============================================================================
# NEW FIG 10: Non-AI SSD Internal Architecture & 1995-2024 Transaction-Driven History
# ==============================================================================
FIG10_HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
{COMMON}
  .sec-lbl {{
    font-size: 11px; font-weight: 700; color: #065A82; margin-bottom: 6px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .sec-lbl span {{ font-size: 9px; font-weight: 500; color: #5f6368; }}

  /* Top: SSD Internal Architecture */
  .ssd-box {{
    border: 1.4px solid #065A82; border-radius: 7px; padding: 9px 11px; background: #f8fbff;
    display: grid; grid-template-columns: 148px 20px 330px 20px 1fr; gap: 4px; align-items: stretch;
    margin-bottom: 12px;
  }}
  .blk {{
    background: #fff; border: 1px solid #c6dafc; border-radius: 5px; padding: 7px 8px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .blk-t {{ font-size: 10.2px; font-weight: 700; color: #065A82; margin-bottom: 4px; border-bottom: 1px solid #e8f0fe; padding-bottom: 2px; }}
  .blk-p {{ font-size: 8.8px; color: #3c4043; line-height: 1.38; }}
  .arr {{ display: flex; align-items: center; justify-content: center; color: #1a73e8; font-size: 15px; font-weight: 900; }}
  .ctrl-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px; margin-top: 4px; }}
  .mini {{ background: #e8f0fe; border-radius: 4px; padding: 4px 6px; font-size: 8.5px; color: #174ea6; line-height: 1.3; }}
  .mini.org {{ background: #fef7e0; color: #8c4a00; }}
  .mini.grn {{ background: #e6f4ea; color: #0d5224; }}
  .mini strong {{ display: block; font-size: 8.8px; }}
  .ch-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px; margin-top: 4px; }}
  .ch {{
    border: 1px solid #b2dfdb; background: #e0f2f1; border-radius: 4px; padding: 4px 5px; text-align: center;
  }}
  .ch-t {{ font-size: 8.8px; font-weight: 700; color: #004d40; }}
  .ch-d {{ font-size: 8px; color: #00695c; margin-top: 2px; line-height: 1.25; }}
  .par-bar {{
    margin-top: 5px; background: #00695c; color: #fff; font-size: 8.4px; font-weight: 700;
    text-align: center; padding: 3px 6px; border-radius: 4px;
  }}

  /* Bottom: 4-Era Transaction-Driven Timeline */
  .eras {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px; }}
  .era {{
    border: 1.2px solid #dadce0; border-radius: 7px; overflow: hidden; background: #fff;
    display: flex; flex-direction: column;
  }}
  .era.e1 {{ border-top: 4px solid #5f6368; }}
  .era.e2 {{ border-top: 4px solid #1a73e8; }}
  .era.e3 {{ border-top: 4px solid #00897b; }}
  .era.e4 {{ border-top: 4px solid #e37400; }}
  .eh {{ padding: 6.5px 9px; background: #f8f9fa; border-bottom: 1px solid #e8eaed; }}
  .ey {{ font-size: 8.8px; font-weight: 700; }}
  .e1 .ey {{ color: #5f6368; }} .e2 .ey {{ color: #1a73e8; }} .e3 .ey {{ color: #00695c; }} .e4 .ey {{ color: #b06000; }}
  .et {{ font-size: 11px; font-weight: 700; color: #202124; margin-top: 1px; }}
  .eb {{ padding: 7px 9px; flex: 1; font-size: 8.9px; color: #3c4043; line-height: 1.4; }}
  .drv {{
    background: #fef7e0; color: #8c4a00; padding: 3px 6px; border-radius: 4px;
    font-size: 8.5px; margin-bottom: 5px; line-height: 1.3;
  }}
  .eb ul {{ list-style: none; padding: 0; }}
  .eb li {{ margin-bottom: 3px; }}
  .eb li strong {{ color: #202124; }}
  .ef {{
    padding: 5px 9px; font-size: 8.5px; font-weight: 700; border-top: 1px solid #e8eaed;
    background: #f1f3f4; color: #202124;
  }}
</style></head><body>
  <div class="hdr">
    <div class="hdr-t">图 10：通用（非 AI-Native）SSD 盘体全架构解剖与 1995–2024 事务驱动演进里程碑全景</div>
    <div class="hdr-s">Survey v14 · 第 14 章：硬件四级并行拓扑、FTL 五大子系统与三十年经典研究节点</div>
  </div>

  <div class="sec-lbl">
    <span>（上）现代通用企业级 SSD 内部硬件架构与 FTL 固件子系统解剖</span>
    <span>核心逻辑：用多核主控 + DRAM L2P + 四级物理并行度，将裸 NAND 封装为高并发块设备</span>
  </div>
  <div class="ssd-box">
    <div class="blk">
      <div class="blk-t">1. 主机接口与协议栈</div>
      <div class="blk-p">
        <strong>协议演进：</strong><br>
        SATA/AHCI (1队列×32)<br>
        ➜ <strong>PCIe/NVMe</strong> (64K队列×64K)<br>
        ➜ Linux io_uring / SPDK<br><br>
        <strong>功能：</strong>PCIe PHY、DMA 引擎、MSI-X 中断、多命名空间与 FDP/ZNS 接口解析。
      </div>
    </div>
    <div class="arr">⇄</div>
    <div class="blk">
      <div class="blk-t">2. 多核主控 SoC &amp; FTL 固件核心</div>
      <div class="ctrl-grid">
        <div class="mini"><strong>FTL 五大核心引擎</strong>L2P 映射(DFTL) / 垃圾回收(GC) / 磨损均衡 / 坏块与刷新 / 掉电恢复</div>
        <div class="mini org"><strong>DRAM &amp; PLP 保护</strong>1 GB/TB L2P 映射表 + 写缓冲（或 HMB）；电容阵列保掉电刷盘</div>
        <div class="mini grn"><strong>硬件 ECC 与加解密</strong>2–4 KB LDPC 硬/软判决译码、Read-Retry 调度、AES-XTS</div>
        <div class="mini"><strong>后端通道调度器</strong>8–16 通道独立闪存控制器、命令队列、P/E Suspend 仲裁</div>
      </div>
    </div>
    <div class="arr">⇄</div>
    <div class="blk">
      <div class="blk-t">3. 后端 3D NAND 闪存阵列（四级物理并行拓扑）</div>
      <div class="ch-row">
        <div class="ch"><div class="ch-t">CH 0</div><div class="ch-d">Chip 0..N<br>Die 0..M<br>2–16 Plane</div></div>
        <div class="ch"><div class="ch-t">CH 1</div><div class="ch-d">Chip 0..N<br>Die 0..M<br>2–16 Plane</div></div>
        <div class="ch"><div class="ch-t">CH 2..14</div><div class="ch-d">Toggle/ONFI<br>独立高速总线<br>交错并发</div></div>
        <div class="ch"><div class="ch-t">CH 15</div><div class="ch-d">Chip 0..N<br>Die 0..M<br>Block→Page</div></div>
      </div>
      <div class="par-bar">四级并行度优先序（Hu et al. ICS '11 / Chen et al. HPCA '11）：Channel 级 &gt; Die 级 &gt; Plane 级 &gt; Chip 级</div>
    </div>
  </div>

  <div class="sec-lbl">
    <span>（下）1995–2024 非 AI-Native SSD 四阶段“重要事务驱动”演进历史与里程碑研究节点</span>
    <span>每一代架构跃迁均由具体上层业务事务倒逼产生</span>
  </div>
  <div class="eras">
    <div class="era e1">
      <div class="eh"><div class="ey">STAGE I · 1995–2008</div><div class="et">FTL 奠基与磁盘仿真期</div></div>
      <div class="eb">
        <div class="drv"><strong>驱动事务：</strong>嵌入式/工控与笔记本替代机械硬盘，实现基本块接口兼容</div>
        <ul>
          <li>• <strong>FTL 诞生 (1995)：</strong>屏蔽先擦后写，模拟 512B 磁盘扇区</li>
          <li>• <strong>混合映射 (FAST '07)：</strong>用日志块缓解块映射全块合并写放大</li>
          <li>• <strong>Agrawal (ATC '08)：</strong>首次系统揭示 SSD 内部并行度、对齐与 GC 权衡</li>
        </ul>
      </div>
      <div class="ef">介质/接口：2D SLC/MLC · PATA/SATA</div>
    </div>

    <div class="era e2">
      <div class="eh"><div class="ey">STAGE II · 2009–2013</div><div class="et">页映射、并行与 NVMe 破壁期</div></div>
      <div class="eb">
        <div class="drv"><strong>驱动事务：</strong>个人 PC 普及与企业单机 OLTP 关系库高随机 IOPS 事务</div>
        <ul>
          <li>• <strong>DFTL (ASPLOS '09)：</strong>按需缓存页映射，奠定现代企业级 FTL</li>
          <li>• <strong>四级并行 (HPCA/ICS '11)：</strong>释放多通道多 Die 并发（7.2× 带宽）</li>
          <li>• <strong>NVMe 1.0 (2011)：</strong>64K 多队列取代 AHCI 单队列瓶颈</li>
          <li>• <strong>FAST '12/'13：</strong>P/E 挂起、保持期放宽、LDPC-in-SSD</li>
        </ul>
      </div>
      <div class="ef">介质/接口：2D MLC · SATA3 → PCIe 3.0</div>
    </div>

    <div class="era e3">
      <div class="eh"><div class="ey">STAGE III · 2014–2018</div><div class="et">云多租户、3D NAND 与尾延治理</div></div>
      <div class="eb">
        <div class="drv"><strong>驱动事务：</strong>公有云虚拟化混部与 RocksDB/LSM-Tree 分布式数据库事务</div>
        <ul>
          <li>• <strong>3D NAND 转型：</strong>16KB 页与数十 MB 擦除块膨胀，解决 2D 微缩墙</li>
          <li>• <strong>软硬协同：</strong>Multi-Stream ('14)、F2FS ('15)、WiscKey ('16) 破 Log-on-Log</li>
          <li>• <strong>长尾治理：</strong>Tail at Store ('16)、Tiny-Tail ('17)、MittOS ('17)</li>
          <li>• <strong>LightNVM ('17) &amp; Proc.IEEE ('17)：</strong>开放通道探索与错误物理综述</li>
        </ul>
      </div>
      <div class="ef">介质/接口：3D TLC · PCIe 3.0/4.0 NVMe</div>
    </div>

    <div class="era e4">
      <div class="eh"><div class="ey">STAGE IV · 2019–2024</div><div class="et">软件定义接口与确定性收敛期</div></div>
      <div class="eb">
        <div class="drv"><strong>驱动事务：</strong>超大规模云原生块/对象存储、PB 级数据湖与 P99.9 SLA 契约</div>
        <ul>
          <li>• <strong>NVMe ZNS (ATC '21)：</strong>顺序写分区削减 DRAM 与 OP，P99.9 降 2–4×</li>
          <li>• <strong>NVMe FDP (2023–24)：</strong>低侵入流隔离接棒 Multi-Stream（WAF→1.0）</li>
          <li>• <strong>确定性：</strong>IODA (SOSP '21)、Read-Retry Opt (ASPLOS '21)</li>
          <li>• <strong>零中断栈：</strong>SPDK / io_uring、DRAM-less HMB 与早期 CSD</li>
        </ul>
      </div>
      <div class="ef">介质/接口：200L+ TLC/QLC · PCIe 4/5</div>
    </div>
  </div>

  <div class="foot">
    <span>历史分水岭：三十年非 AI-Native SSD 围绕“高并发通用块仿真 + 降 WAF + 治多租户长尾”走向成熟，为 2025+ AI-Native 存储重构奠定全部底座。</span>
    <span>NAND Flash Survey v14 · Fig. 10</span>
  </div>
</body></html>
"""

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1120, "height": 900}, device_scale_factor=2)
    for fname, html_doc in [
        ("survey_fig3_nand_first_principles.png", FIG3_HTML),
        ("survey_fig10_ssd_arch_history.png", FIG10_HTML),
    ]:
        hp = os.path.join(SCRATCH, fname.replace(".png", ".html"))
        op = os.path.join(SCRATCH, fname)
        open(hp, "w", encoding="utf-8").write(html_doc)
        page.goto("file://" + hp, wait_until="networkidle")
        h = page.evaluate("document.body.scrollHeight")
        page.set_viewport_size({"width": 1120, "height": h})
        page.screenshot(path=op, full_page=True)
        print(f"Rendered {fname}: 1120x{h} (@2x)")
    b.close()
