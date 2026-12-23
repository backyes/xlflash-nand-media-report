"""
Restructure nand_report_batch.json (v6) into a formal Survey Paper (综述论文) layout
with ZERO content loss, sequential Figure (图 1–5) & Table (表 1–8) numbering,
Abstract/Keywords/Roadmap, Open Challenges, and consolidated References.
"""
import copy
import json
import os

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
SRC_JSON = os.path.join(SCRATCH, "nand_report_batch.json")
OUT_JSON = os.path.join(SCRATCH, "nand_survey_batch.json")

src = json.load(open(SRC_JSON, encoding="utf-8"))

def get(idx):
    return copy.deepcopy(src[idx])

def h2(text):
    return {
        "op": "heading",
        "text": text,
        "level": "2",
        "font_family": "Roboto",
        "font_size": 16,
        "bold": True,
        "text_color": "#1a73e8",
        "space_above": 18,
        "space_below": 6,
    }

def h3(text):
    return {
        "op": "heading",
        "text": text,
        "level": "3",
        "font_family": "Roboto",
        "font_size": 13,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 10,
        "space_below": 4,
    }

def p(text, space_below=6, **kw):
    d = {"op": "append", "text": text, "space_below": space_below}
    d.update(kw)
    return d

def callout(label, body, bg="#e8f0fe", label_color="#1a73e8", font_size=10):
    return {
        "op": "rich-text",
        "paragraph_bg_color": bg,
        "font_size": font_size,
        "space_above": 4,
        "space_below": 8,
        "runs": [
            {"text": label, "bold": True, "text_color": label_color, "font_family": "Roboto"},
            {"text": body, "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    }

def ref_item(tag, text):
    return {
        "op": "rich-text",
        "font_size": 9.5,
        "space_above": 1,
        "space_below": 2,
        "runs": [
            {"text": tag + " ", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": text, "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    }

def bullet_item(lead, body, space_below=3):
    return {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "space_above": 2,
        "space_below": space_below,
        "runs": [
            {"text": lead, "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": body, "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    }

def std_table(rows, font_size=8.1):
    return {
        "op": "insert-table",
        "table_data": rows,
        "table_header_bg_color": "#e8f0fe",
        "table_header_text_color": "#1a73e8",
        "table_header_bold": True,
        "table_font_family": "Roboto",
        "table_font_size": font_size,
        "table_border_color": "#dadce0",
        "table_border_width": 0.5,
    }

def replace_in_op(op, pairs):
    op = copy.deepcopy(op)
    if "text" in op and isinstance(op["text"], str):
        for old, new in pairs:
            op["text"] = op["text"].replace(old, new)
    if "runs" in op:
        for r in op["runs"]:
            if "text" in r and isinstance(r["text"], str):
                for old, new in pairs:
                    r["text"] = r["text"].replace(old, new)
    return op

ops = [
    # Global style
    get(0),
    # Title (Survey framing)
    {
        "op": "heading",
        "text": "超低时延与主流 3D NAND 闪存介质技术综述：架构、演进、长尾 SLA 与成本分析",
        "level": "1",
        "font_family": "Roboto",
        "font_size": 22,
        "bold": True,
        "text_color": "#1a73e8",
        "space_above": 0,
        "space_below": 6,
    },
    # Metadata
    {
        "op": "rich-text",
        "font_size": 9.8,
        "text_color": "#5f6368",
        "italic": True,
        "space_below": 8,
        "runs": [
            {"text": "文档类型：", "bold": True, "italic": False, "text_color": "#202124", "font_family": "Roboto"},
            {"text": "技术综述（Survey）   •   ", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
            {"text": "更新日期：", "bold": True, "italic": False, "text_color": "#202124", "font_family": "Roboto"},
            {"text": "2026 年 12 月   •   ", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
            {"text": "覆盖厂商：", "bold": True, "italic": False, "text_color": "#202124", "font_family": "Roboto"},
            {"text": "Kioxia/SanDisk、Samsung、SK hynix/Solidigm、Micron、YMTC", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
        ],
    },
    {"op": "horizontal-rule"},

    # ================= ABSTRACT =================
    h2("摘要（Abstract）"),
    p(
        "本文系统综述了存储级内存（SCM）导向的超低时延 3D NAND 介质（Kioxia XL-FLASH、Samsung Z-NAND/zNAND-O）与传统独立 SLC、伪 SLC（pSLC）、主流 3D TLC 及高密 3D QLC 之间的本质差异，并进一步深入大模型（LLM）推理与训练负载下沉至 NAND 闪存系统的前沿学术研究。全文按照“历史演进 → 分类体系 → 底层物理 → 厂商格局 → 长尾 SLA → 成本经济性 → 大模型负载四维学术前沿 → 选型与商用实案”的综述脉络展开：（1）梳理 2008–2027 年 SSD 整盘/接口带宽剪刀差、读时延双轨分叉、IOPS 512B 拐点与物理擦除块 128 倍膨胀曲线；（2）从寿命、带宽、时延、颗粒度四维建立对比分类体系，拆解 XL-FLASH 逼近 3 µs 读时延的六大芯片物理机理及跨介质 4KB 请求基础时延构成；（3）横评五大头部原厂技术路线与三大收敛趋势；（4）结合 2025–2026 商业企业盘实测与顶会研究，剖析 P99.9 ≤ 100–200 µs SLA 壁垒与 L1–L4 全栈攻关；（5）在 2026 年底涨价周期下量化对比 QLC 至 HBM4（含 DDR4）的成本与 TCO 边界；（6）分四章系统梳理大模型（LLM）负载映射到 NAND 闪存上的学术前沿——涵盖长尾时延、读写带宽与 I/O 放大、写寿命耗竭及介质可靠性/读干扰/容错协同。",
        space_below=6,
    ),
    {
        "op": "rich-text",
        "font_size": 10,
        "space_below": 6,
        "runs": [
            {"text": "关键词（Keywords）：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "XL-FLASH；Z-NAND；3D NAND；SLC / pSLC / TLC / QLC；CBA 晶圆键合；读时延 tR；长尾时延（P99.9）；NVMe FDP；大模型 KV Cache 卸载；读干扰（Read Disturb）；存内计算（In-Flash Computing）；DDR4/DDR5/HBM 成本对比", "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    },
    # Key Verification callout (old #6)
    get(6),
    # Survey Roadmap box
    callout(
        "综述阅读导览（Structure）：",
        "第 1 节回顾 2008–2027 历史演进与核心矛盾（图 1–2，表 1）；第 2 节建立介质分类体系与四维工程指标（表 2–3）；第 3 节深入芯片物理层拆解 3 µs 降延机理，并横向剖析各介质单次 4KB 请求的基础时延组成与特长（图 3–4，表 4–5）；第 4 节横评全球五大原厂路线图（表 6）；第 5 节聚焦商业 SSD 长尾时延行业水位与 P99.9 ≤ 100–200 µs 全栈攻关（图 5，表 7–8）；第 6 节量化 2026 年底成本与 DDR4/DDR5/HBM 层级 TCO（图 6，表 9）；第 7–10 节分四章系统综述大模型（LLM）负载映射到 NAND 闪存的四维前沿学术论文——依次覆盖长尾时延（图 7，表 10）、读写带宽与 I/O 放大（表 11）、写寿命与磨损治理（表 12）以及介质可靠性/读干扰/容错协同（表 13）；第 11 节给出架构选型指南、Kioxia XL-FLASH 与华为 PCIe 5.0 企业盘（HWE72P453T8L007N）实案对比（表 14）与开放挑战；第 12 节汇总全部 39 篇参考文献与公开数据源。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 1: Introduction & Evolution =================
    h2("1. 引言与历史演进脉络（2008–2027）"),
    h3("1.1 研究背景、动机与核心问题界定"),
    get(5),   # Exec summary context para
    p(
        "本综述重点回答四个递进的工程与学术问题：（Q1）XL-FLASH 与传统 SLC、pSLC、TLC 的本质区别是什么，其“3 µs 读时延”在芯片电路层如何实现？（Q2）在真实商业 SSD 产品中，为什么主流 TLC 难以在混合稳态下守住 P99.9 ≤ 100–200 µs 的 SLA，学术界与云厂商如何协同破局？（Q3）在 2026 年底存储超级涨价周期下，各类介质及 DDR4/DDR5/HBM 内存层级的成本与 TCO 边界位于何处？（Q4）当大模型（LLM）权重、KV Cache、RAG 向量索引与训练 Checkpoint 大规模下沉到 NAND 闪存后，在长尾时延、读写带宽放大、写寿命耗竭与介质可靠性四个维度上暴露了哪些颠覆传统认知的新问题，2024–2026 学术界给出了怎样的跨层破局方案？",
        space_below=6,
    ),
    h3("1.2 演进总览与带宽/时延双曲线（剪刀差与双轨分叉）"),
    get(58),  # Evolution intro (3 eras)
    replace_in_op(get(59), [("图 2 展示了", "图 1 展示了")]),
    p(
        "主机/接口狂飙与阵列写吞吐的“剪刀差”：",
        space_above=4, space_below=2, bold=True, text_color="#065A82",
    ),
    get(61),  # 4.1 bandwidth analysis
    p(
        "时延曲线先吃“协议栈红利”，后陷“介质双轨分叉”：",
        space_above=4, space_below=2, bold=True, text_color="#065A82",
    ),
    get(63),  # 4.2 latency analysis

    h3("1.3 IOPS 拐点、3D 堆叠、寿命与擦除块膨胀"),
    replace_in_op(get(64), [("图 3 进一步对比", "图 2 进一步对比")]),
    p(
        "IOPS 与 3D 堆叠——从“4KB 块存储”向“512B AI 显存扩展”跃迁：",
        space_above=4, space_below=2, bold=True, text_color="#065A82",
    ),
    get(66),  # 4.3 IOPS analysis
    p(
        "寿命与擦除块——3D CTF 救活了寿命，却制造了“大 Block 膨胀”隐患：",
        space_above=4, space_below=2, bold=True, text_color="#065A82",
    ),
    get(68),  # 4.4 endurance/block analysis

    h3("1.4 三阶段代际演进总结"),
    replace_in_op(get(69), [("表 5 总结了", "表 1 总结了")]),
    get(70),  # old Table 5 -> new Table 1

    # ================= SECTION 2: Taxonomy & Design Dimensions =================
    h2("2. NAND 介质分类体系与核心设计维度"),
    h3("2.1 介质分类体系与跨代际定位"),
    get(8),   # Device physics baseline (SLC vs TLC vs pSLC)
    get(9),   # XL-FLASH 4 structural changes intro
    get(10),  # 16-Plane
    get(11),  # 4KB/512B
    get(12),  # CBA bonding
    get(13),  # Multi-gen cell mode evolution
    replace_in_op(get(14), [("表 1 系统对比了", "表 2 系统对比了")]),
    get(15),  # old Table 1 -> new Table 2
    get(16),  # Economic view: area for latency

    h3("2.2 读写寿命（Endurance：P/E Cycles 与系统级 DWPD）"),
    get(32),  # Section 2 intro
    get(34),  # 2.1 p1
    get(35),  # 2.1 p2

    h3("2.3 读写带宽（Bandwidth：接口速率、核心吞吐与 Plane 并行度）"),
    get(37),  # 2.2 p1
    get(38),  # 2.2 p2

    h3("2.4 读写时延（Latency：tR、tPROG、tBERS 与长尾诱因）"),
    get(40),  # 2.3 p1
    get(41),  # 2.3 p2

    h3("2.5 读写颗粒度（Granularity：Read / Program / Erase 与 512B 演进）"),
    get(43),  # 2.4 intro
    get(44),  # Read unit
    get(45),  # Program unit
    get(46),  # Erase unit
    get(47),  # old Table 3 ref -> still Table 3!
    get(48),  # old Table 3 -> new Table 3
    p(
        "说明：表 3 汇总了五类介质的典型工程参数区间；其中 XL-FLASH Gen 3 / Z-NAND 在寿命、时延与颗粒度三项上显著领先，而主流 TLC 与高密 QLC 牺牲部分单 Die 性能换取极致位密度。",
        font_size=9.5, italic=True, text_color="#5f6368", space_below=6,
    ),

    # ================= SECTION 3: Device Physics & Low-Latency Mechanisms =================
    h2("3. 底层物理机制洞察：XL-FLASH 如何突破 3 µs 极限"),
    h3("3.1 一次 NAND 读操作（tR）的四阶段拆解与 pSLC 下限"),
    get(18),  # 1.1 p1
    replace_in_op(get(19), [("图 1 基于 Kioxia", "图 3 基于 Kioxia")]),

    h3("3.2 六大底层硬件降延机制"),
    get(21),  # 1.2 intro
    get(22),  # Mechanism 1
    get(23),  # Mechanism 2
    get(24),  # Mechanism 3
    get(25),  # Mechanism 4
    get(26),  # Mechanism 5
    get(27),  # Mechanism 6

    h3("3.3 同代 3D NAND 四种形态底层对比"),
    replace_in_op(get(28), [("表 2 从芯片目标函数", "表 4 从芯片目标函数")]),
    get(29),  # old Table 2 -> new Table 4
    get(30),  # Bottom-line physics callout

    h3("3.4 跨介质 4KB 请求基础时延拆解、组成与核心特长全景"),
    p(
        "从芯片级物理时序跨越到系统级实测，一次无队列冲突（QD1）、无读重试的 4KB 随机 I/O 请求，其端到端基础时延由四个串联环节构成：（1）主机软件栈与互联总线（Host + PCIe/NVMe 或 内存控制器）——Linux 内核中断路径常规耗时 12–18 µs，切换至 SPDK / io_uring IOPOLL 轮询模式可压至 3–5 µs（其中 PCIe Gen5 x4 传输 4KB 仅需 ~0.5–1 µs）；（2）SSD 主控前端解析、L2P 映射查表与 ECC 编解码——随介质纠错强度从 3–6 µs（Optane / XL-FLASH 轻量硬判决）递增至 14–25 µs（TLC/QLC 高强度 LDPC）；（3）NAND 通道总线传输（tDMA）——按 4.8 GT/s 传 4KB 仅需 0.85 µs，传统低速工控 SLC 则需 2.5–10 µs；（4）介质本体物理操作（读感应 tR 或写编程 tPROG）。图 4 直观对比了从 HBM/DRAM 到高密 QLC 各形态在 4KB 读路径上的四段占比迁移，以及 4KB 写路径上“前台 PLP 缓存 ACK 假象”与“后端真实介质落盘”的巨大落差：",
        space_below=6,
    ),
    p(
        "表 5 综合汇总了八大介质形态完成一次 4KB 读/写请求的基础时延、端到端四段构成、主导瓶颈及各自在存储架构中的核心特长与短板：",
        space_below=6,
    ),
    {
        "op": "insert-table",
        "table_data": [
            ["介质形态", "4KB 读基础时延\n(SPDK 轮询 / 中断)", "4KB 读端到端组成拆解\n(主机 / 主控ECC / 总线 / tR)", "4KB 写基础时延\n(前台 ACK vs. 真实落盘)", "主导瓶颈与核心特长（Sweet Spot）"],
            ["HBM3E / HBM4\nDDR5 / DDR4\n(内存层级参照)", "~0.07–0.09 µs (HBM)\n~0.15–0.25 µs (DDR)\n(首字 60–100 ns)", "无块协议栈/无 FTL/无 ECC 迭代；纯内存控制器 + 突发传输", "与读完全对称\n(~0.07–0.25 µs 原地字节写)", "特长：亚微秒字节寻址、零写放大、极致带宽（HBM TB/s 级）。\n短板：易失、容量受限、成本达 $7–$36/GB（XL-FLASH 的 5–25×）。"],
            ["3D XPoint\n(Optane P5800X\n停产标杆)", "~7–10 µs (轮询)\n~16–20 µs (中断)", "主机 3.5 + 主控 3.0 + 总线 0.5 + 介质 1.5 µs", "前台 ~7 µs\n真实落盘 ~6–10 µs\n(无写缓存假象)", "主导瓶颈：主机协议栈与主控（占 ~80%）。\n特长：原地覆写、无块擦除、读写近乎零互扰，100 DWPD 极平坦尾时延；已停产。"],
            ["XL-FLASH Gen 3\n/ Z-NAND\n(专用 SLC SCM)", "~11–15 µs (轮询)\n~20–25 µs (中断)", "主机 3.5 + 主控/轻ECC 5.5 + tDMA 0.85 + tR 3.0 µs", "前台 ~6–8 µs (PLP)\n真实落盘 30–75 µs\n(4KB 原生页无合并)", "主导瓶颈：主机与主控（占 ~70%，tR 仅占 ~23%）。\n特长：4KB/512B 无读放大、16-Plane 单 Die 16+ GB/s 读、50–60 DWPD、几乎无 Read Retry；AI KV Cache / WAL 热层首选。"],
            ["XL-FLASH Gen 2\n(MLC 256Gb)", "~18–23 µs (轮询)\n~28–33 µs (中断)", "主机 3.5 + 主控 6.5 + tDMA 1.2 + tR ~9.0 µs", "前台 ~7–9 µs (PLP)\n真实落盘 80–150 µs", "主导瓶颈：介质与主控均衡（各约 45%）。\n特长：较 SLC 省 ~35% 成本（2–2.5× TLC），仍保留 16-Plane 与 4KB 页优势；“性价比 SCM”。"],
            ["TLC 降维 pSLC\n(复用 TLC Die)", "~33–40 µs (轮询)\n~45–52 µs (中断)", "主机 4.0 + 主控 10.0 + tDMA 1.3 + tR 18–22 µs", "前台 ~7–10 µs (PLP)\n真实落盘 100–250 µs\n(16KB 页)", "主导瓶颈：物理长字线 RC（tR 占 ~55%）。\n特长：零额外流片、30K–60K P/E 高耐久写缓冲；短板：16KB 读放大未消、容量折损 67%，性价比受挤压。"],
            ["传统独立 SLC\n(工控/车规/航天)", "~38–48 µs (轮询)\n~50–60 µs (中断)", "主机 5.0 + 主控 10.0 + 低速 tDMA 4.5 + tR 18–22 µs", "多无 PLP，直写落盘\n100–250 µs", "主导瓶颈：介质 tR + 慢接口（0.4–1.6 GT/s）。\n特长：−40~85°C 宽温、长供货周期、抗辐射与极端数据保持力；不面向数据中心高并发性能。"],
            ["主流 3D TLC\n(PCIe 5.0 旗舰\nBiCS8 / G9)", "~55–68 µs (轮询)\n~68–85 µs (中断)", "主机 4.0 + 主控/LDPC 14.0 + tDMA 1.3 + tR 40–45 µs", "前台 6–10 µs (PLP)\n真实落盘 350–1,200 µs\n(One-Shot 48–288KB)", "主导瓶颈：介质 tR（占 ~68–72%）。\n特长：性能、寿命（1–3 DWPD）与成本（$220–$320/TB）的最佳平衡，高并发纯读可达 3–5.5M IOPS；短板：混合写阻塞与老化 Read Retry 抖动。"],
            ["高密 3D QLC\n(2Tb Die\n60–245TB)", "~110–135 µs (轮询)\n~125–150 µs (中断)", "主机 4.0 + 重 LDPC 20.0 + tDMA 1.5 + tR 85–110 µs", "前台 10–15 µs (PLP)\n真实落盘 1.5–4.0 ms\n(16KB IU 易触发 RMW)", "主导瓶颈：16 态介质 tR（占 ~78%）与重 ECC。\n特长：极致单盘密度（245TB）与最低每 TB 成本（~$151/TB），适合大块顺序读/AI 语料湖；最忌 4K 随机小写。"],
        ],
        "table_header_bg_color": "#e8f0fe",
        "table_header_text_color": "#1a73e8",
        "table_header_bold": True,
        "table_font_family": "Roboto",
        "table_font_size": 8.1,
        "table_border_color": "#dadce0",
        "table_border_width": 0.5,
    },
    callout(
        "4KB 请求拆解的核心规律（瓶颈迁移律）：",
        "（1）主导瓶颈迁移：在 QLC 与主流 TLC 上，介质感应 tR 占整盘读时延的 68%–79%，优化软件栈收益有限（中断改轮询仅省 ~15%–20%）；而当介质进化到 XL-FLASH Gen 3（tR 3 µs）或 Optane 后，介质仅占 18%–23%，主机软件栈与主控一跃成为 70%+ 的主导瓶颈——此时是否采用 SPDK 轮询/CXL 直连，直接决定整盘时延是 ~13 µs 还是 ~23 µs（相差近一倍）。（2）4KB 写时延的“双面性”：所有带 PLP 电容的企业盘在轻载 QD1 下都能给出 6–12 µs 的写时延，但这只是 DRAM 缓冲的“借记”；唯有真实落盘 tPROG 与写入对齐粒度（XL-FLASH 4KB/30–75 µs vs. TLC 288KB/1.2 ms vs. QLC 512KB/4 ms）决定高并发稳态下的写吞吐天花板与读干扰强度。",
        bg="#fef7e0",
        label_color="#b06000",
        font_size=9.8,
    ),

    # ================= SECTION 4: Industry Landscape & Vendor Architectures =================
    h2("4. 全球五大头部厂商架构路线图与收敛趋势"),
    h3("4.1 五大原厂 SLC / 低时延与主流 TLC 架构全景"),
    get(51),  # Section 3 intro
    p(
        "表 6 横向对比了 Kioxia/SanDisk、Samsung、SK hynix/Solidigm、Micron 与 YMTC 在主力 TLC 代际、外围键合架构与超低时延介质布局上的核心差异：",
        space_below=6,
    ),
    get(52),  # old Table 4 -> new Table 6

    h3("4.2 2025–2026 三大底层技术收敛趋势"),
    get(53),  # Trends intro
    get(54),  # Trend 1: Wafer bonding
    get(55),  # Trend 2: Plane divergence
    get(56),  # Trend 3: AI 512B + ULL revival

    # ================= SECTION 5: Tail Latency & P99.9 SLA =================
    h2("5. SSD 长尾时延行业现状与 P99.9 ≤ 100–200 µs SLA 攻关"),
    get(91),  # Chapter 6 intro

    h3("5.1 商业 SSD 长尾时延行业水位与“口径陷阱”"),
    replace_in_op(get(93), [("图 5 汇总了 2025–2026", "图 5 汇总了 2025–2026")]),
    replace_in_op(get(94), [("表 7 进一步整理了", "表 7 进一步整理了")]),
    get(95),  # old Table 7 -> new Table 7
    get(96),  # Summary paragraph after table

    h3("5.2 端到端时延预算与六大技术壁垒"),
    get(98),  # Latency budget math
    get(99),  # Barrier 1
    get(100), # Barrier 2
    get(101), # Barrier 3
    get(102), # Barrier 4
    get(103), # Barrier 5
    get(104), # Barrier 6

    h3("5.3 行业前沿研究与全栈攻关路线（L1–L4）"),
    get(106), # Intro to 4-layer co-design
    get(107), # L1
    get(108), # L2
    get(109), # L3
    get(110), # L4
    replace_in_op(get(111), [("表 8 总结了面对", "表 8 总结了面对")]),
    get(112), # old Table 8 -> new Table 8
    replace_in_op(get(113), [("配合第五章 TCO 分析", "配合第 6 节 TCO 分析")]),

    # ================= SECTION 6: Cost Structure & TCO =================
    h2("6. 成本结构、2026 年底行情与内存层级 TCO 对比"),
    h3("6.1 2025–2026 超级周期背景与“成本–时延”帕累托边界"),
    get(72),  # Old ch 5 intro
    replace_in_op(get(73), [("图 4 汇总了", "图 6 汇总了"), ("因此，本章同时", "因此，本节同时")]),

    h3("6.2 结构性成本倍率：比特密度与外围面积的双重“税”"),
    get(75),  # pSLC
    get(76),  # XL-FLASH Gen 2
    get(77),  # XL-FLASH Gen 1/3 & Z-NAND
    get(78),  # Industrial SLC
    get(79),  # 3D QLC

    h3("6.3 2026 年 12 月绝对价格锚点与 2027 趋势（含 DDR4/DDR5/HBM 参照）"),
    replace_in_op(get(81), [("表 6 将上述倍率", "表 9 将上述倍率")]),
    get(82),  # old Table 6 -> new Table 9 (incl. DDR4 row)

    h3("6.4 TCO 洞察：XL-FLASH 为何“贵而不贵”与 DDR4 旧代溢价"),
    get(84),  # Capacity vs tier
    get(85),  # Cost per IOPS
    get(86),  # Endurance / PB written
    get(87),  # DDR4 legacy premium
    get(88),  # pSLC awkward spot
    replace_in_op(get(89), [("本章绝对价格", "本节绝对价格")]),

    # ================= SECTION 7: LLM-on-NAND (I) Tail Latency =================
    h2("7. 大模型负载下的 NAND 学术研究（一）：长尾时延与推理 SLO 治理"),
    p(
        "随着大语言模型（LLM）向百万 Token 长上下文、多轮 Agentic 工作流、稀疏注意力（Sparse Attention）与十亿级向量 RAG 演进，模型权重、KV Cache 与知识库全面突破 GPU HBM 与主机 DRAM 的容量天花板，大规模下沉至 NAND 闪存层级。2024–2026 年间，FAST、SOSP、OSDI、MICRO、HPCA、ACL 等顶会及预印本涌现出大量面向“大模型 + NAND/SSD”的系统与体系结构研究。图 7 汇总了大模型负载映射到 NAND 闪存的四维学术研究全景与代表论文矩阵：",
        space_below=6,
    ),
    h3("7.1 问题机理：为什么大模型推理与 RAG 检索极易引爆 NAND 尾时延"),
    p(
        "在传统数据库之外，大模型推理（TTFT 首字时延 / TPOT 字间时延 SLO）与 RAG 检索对 NAND 长尾时延提出了全新的挑战。当 KV Cache 或向量索引卸载到 SSD 后，负载特征会同时触发三类尾时延放大器：（1）粒度错配放大——稀疏注意力与 PagedAttention 仅需读取少量被选中的 Token 块（常不足 4KB），但在 16KB 物理页、大并发队列的 SSD 上会退化为海量碎散随机读；（2）多轮 Agentic 读写互扰——Agentic 负载的读流量常为写流量的数十倍，但并发 KV 落盘写入与后台 GC 会争抢 SSD 内部通道与 Die，实测导致 SSD 读带宽骤降近 60%，直接拉爆 Append-Prefill 阶段的尾时延；（3）RAG 两阶段串行叠加——磁盘向量图检索（多跳随机读）结束后再串行发起数百至数千篇 Top-K 原文随机读，在工业级大 K（K = 100–3,000）场景下使端到端尾时延成倍恶化。",
        space_below=6,
    ),
    h3("7.2 典型代表论文深度剖析"),
    bullet_item(
        "SolidAttention（USENIX FAST '26，Zheng et al.，上海交大 IPADS）—— 端侧受限内存下的低时延 SSD 稀疏 KV 推理 [17]：",
        "面向 128K 长上下文下 8B 模型仅 KV Cache 即需 16+ GB、远超端侧 DRAM/VRAM 的现实困境，论文精准诊断出“稀疏注意力细粒度 Token 访问与 SSD 粗粒度块 I/O 之间的结构性错配”。其提出三项核心协同机制：（a）Token 级 K/V 交错合并布局（Consolidation），把同一 Token 的 Key/Value 物理交错紧凑存储以拉满单次 SSD 读有效带宽；（b）利用相邻解码迭代间稀疏块选择的高度相似性实施跨步预取（Prefetcher），将 SSD 读时延移出解码关键路径；（c）基于微任务与 DAG 的异步调度器，精细重叠 GPU 计算与 SSD I/O。在消费级 GPU/iGPU 实测中，128K 上下文下实现最高 3.1× 推理加速、98% 的 KV 内存占用削减及 46% 能效提升。",
    ),
    bullet_item(
        "Janus（arXiv:2609.36938，2026）—— 面向多轮 Agentic 负载的 SSD 稀疏 KV 存储系统 [18]：",
        "聚焦 SWE-Bench-Pro、Terminal-Bench 等长程多轮 Agentic 编程/推理任务及 DeepSeek 稀疏注意力（DSA），首次系统量化了 SSD 上稀疏 KV 的两大 I/O 病灶：PagedAttention 造成的非连续写入碎片 + 稀疏索引导致的零散随机读，以及并发写使 SSD 读带宽恶化近 60% 的严重读写干扰。Janus 通过基于索引预测的稀疏 KV 提前预取与读写路径解耦调度，显著压缩了多轮追加预填充（Append-Prefill）阶段的长尾卡顿，性能大幅超越全量加载的 LMCache 与 GPU 直连 SSD 基线 Tutti。",
    ),
    bullet_item(
        "Mooncake（USENIX FAST '25 最佳论文，Qin et al.，月之暗面 & 清华大学）—— 以 KVCache 为中心的 PD 分离与多级存储池 [19]：",
        "针对云端高并发长上下文推理的 TTFT 与 TBT（Time-Between-Tokens）尾时延违约问题，Mooncake 打破计算中心范式，将集群内空闲 CPU DRAM 与本地 NVMe SSD 统一池化为分布式 KVCache 存储层（Mooncake Store），并通过预填充/解码（PD）分离与基于预测的过载早期拒绝（Early Rejection）机制，防止突发长上下文请求压垮存储与 HBM 队列，在真实生产流量下大幅提升满足严苛延迟 SLO 的有效吞吐（Goodput）。",
    ),
    bullet_item(
        "PipeANN / OdinANN（OSDI '25 / '26）与 ConStore（arXiv:2610.21676，2026）—— RAG 磁盘向量检索与正文抓取的尾时延协同 [20]：",
        "面向大模型 RAG 外部知识库，图索引系统（DiskANN → PipeANN / OdinANN）通过流水线化束搜索（Beam Search）与动态更新隔离，压低多跳 SSD 向量搜索本身的 P99 时延；但 ConStore 进一步揭示：当工业级 RAG 检索规模扩展至 K = 100–3,000（供给重排模型）时，紧随其后的正文随机读（Content Fetch）耗时已追平甚至超过向量检索本身。ConStore 提出投机式内联内容预取（SICP，在 DiskANN/SPANN 迭代收敛过程中监听候选队列稳定性并并发预取正文）与共检索感知分段布局（RPAG + GCF），在不改变最终 Top-K 精度的前提下，在 1 亿至 10 亿向量规模上将 DiskANN 端到端检索时延降低最高 48%、SPANN 降低 25%。",
        space_below=6,
    ),
    h3("7.3 横向对比与研究洞察"),
    p("表 10 系统对比了大模型负载下治理 NAND 长尾时延的四类代表性学术工作：", space_below=6),
    std_table([
        ["代表论文与来源", "目标大模型负载", "识别的 NAND 长尾根因", "核心系统与软硬协同机制", "核心量化成效"],
        ["SolidAttention\n(USENIX FAST '26)", "128K 长上下文稀疏 KV 端侧推理", "细粒度 Token 读与 SSD 粗粒度页错配；GPU 同步等待 SSD I/O", "Token 级 K/V 交错合并 + 跨步相似性预取 + 微任务 DAG 重叠调度", "128K 上下文提速最高 3.1×；KV 内存降 98%；能效 +46%"],
        ["Janus\n(arXiv 2026)", "多轮 Agentic（SWE-Bench）+ 稀疏注意 KV", "PagedAttention 非连续写 + 稀疏散点读；并发写致读带宽暴跌 ~60%", "索引预测驱动稀疏 KV 预取 + 读写干扰隔离调度", "大幅压低 Append-Prefill 尾时延，显著优于 LMCache / Tutti"],
        ["Mooncake\n(USENIX FAST '25)", "云端大规模长上下文多租户 Serving", "长上下文 Prefill 挤占 Decode 队列；缓存未命中引发 TTFT 尖峰", "KVCache 中心 PD 分离 + DRAM/SSD 分布式池化 + 早期拒绝 SLO 调度", "高载稳守 TTFT/TBT SLO，显著提升有效 Goodput"],
        ["PipeANN / ConStore\n(OSDI '25 / arXiv '26)", "十亿级向量 RAG 检索 + 大 K 正文加载", "多跳图遍历随机读 + 大 K（100–3000）正文随机读串行叠加", "图搜索流水线化 + 投机内联正文预取（SICP）+ 共检索聚合布局（RPAG）", "端到端 RAG 检索时延降 25%–48%（十亿向量规模验证）"],
    ]),
    callout(
        "第 7 节研究洞察（“算法稀疏性 ≠ 物理低时延”定律）：",
        "大模型算法层引入稀疏注意力或向量剪枝后，逻辑读量虽骤降 80%–95%，但访存模式从大块顺序退化为 512B–4KB 零散随机读；在主流 16KB 页 3D TLC SSD 上，若再叠加并发 KV 写入，读写互扰会瞬间抹平稀疏算法红利。学术界在软件侧正沿着“合并布局 → 跨步预测预取 → 读写隔离”演进，而这与第 3 节硬件侧 Kioxia XL-FLASH Gen 3 引入 16-Plane 与 512B 原生细粒度读优化形成完美双向奔赴。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 8: LLM-on-NAND (II) Bandwidth & Amplification =================
    h2("8. 大模型负载下的 NAND 学术研究（二）：读写带宽瓶颈与 I/O 放大治理"),
    h3("8.1 问题机理：外部总线墙、16KB 读放大与训练/推理写流量洪峰"),
    p(
        "大语言模型自回归解码（Decode）阶段的算术强度极低，是典型的带宽受限（Memory-Bandwidth-Bound）负载。然而，单块 PCIe 5.0 NVMe SSD 的外部总线带宽（14.8 GB/s）与 GPU HBM3E/HBM4（3–8 TB/s）之间存在 200–500 倍的悬殊落差。更致命的是，NAND 闪存的物理访问约束会诱发严重的 I/O 放大：（1）读放大（Read Amplification）——按激活神经元、MoE 专家或稀疏注意力头读取权重/KV 时，哪怕仅需几百字节，普通 TLC NAND 也必须按 16KB 物理页整页激活感应并经总线传出 4KB–16KB；（2）写带宽与元数据放大——大模型训练期高频全量 Checkpoint（TB 级突发写）与推理期未压缩 KV 落盘，叠加小块张量逐一序列化，极易把存储链路与 SSD 写入带宽彻底打穿。",
        space_below=6,
    ),
    h3("8.2 典型代表论文深度剖析"),
    bullet_item(
        "LLM in a Flash（ACL '24，Alizadeh et al.，Apple）—— 闪存驻留权重推理与读放大消除 [21]：",
        "针对模型权重超越 DRAM 容量 2 倍以上的端侧推理场景，论文系统建模了 NAND 闪存的顺序大块吞吐优势与小块随机读惩罚。依托前馈网络（FFN）极高的激活稀疏性，提出两项闪存感知优化：（a）滑窗复用（Windowing），在 DRAM 中保留最近几个 Token 的激活神经元以削减重复读闪存次数；（b）行列捆绑（Row-Column Bundling），将同一神经元对应的上投影行向量与下投影列向量物理相邻存储，把零散随机读合并为更大块连续读取，直接消除 NAND 随机读放大。实测使超内存大模型在 CPU 上提速 4–5×、GPU 上提速 20–25×。",
    ),
    bullet_item(
        "PowerInfer-2（SOSP '24 / arXiv，上海交大 IPADS）—— 面向移动 UFS/NAND 闪存的神经元簇 I/O 流水线 [22]：",
        "进一步将权重卸载推进至内存极度紧张的智能手机（UFS 4.0 NAND 闪存）。论文指出单神经元粒度读取会触发严重的闪存读放大与低队列利用率，因而提出以神经元簇（Neuron Cluster）为基本 I/O 调度单元，将热点神经元常驻 DRAM、冷神经元按簇通过细粒度 I/O 流水线与异构 CPU/NPU 计算并行隐藏，并引入弹性神经元缓存，首次在 12 GB 内存手机上流畅运行 47B 参数大模型。",
    ),
    bullet_item(
        "近存/存内计算与高带宽闪存破壁 —— InstInfer [23]、Cambricon-LLM（MICRO '24）[24]、Smart-Infinity（HPCA '24）[25] 与 HBF-LLM（2026）[26]：",
        "当软件布局优化将外部 PCIe/UFS 带宽榨干后，体系结构学界转向直接利用 NAND 阵列内部高出数倍的聚合带宽：（a）InstInfer（2024/2025）利用计算存储盘（CSD）将长上下文 Attention 计算直接卸载至盘内执行，使海量 KV 扫描留在盘内通道消化，彻底绕开 PCIe 带宽瓶颈；（b）Cambricon-LLM（MICRO '24）提出 NPU 与专用 NAND Flash 芯片紧耦合的 Chiplet 架构与硬件分块调度，赋能端侧 70B 模型高速推理；（c）Smart-Infinity（HPCA '24）面向 SSD 卸载的大模型训练场景，在真实近存处理（NSP）硬件上集成梯度压缩/解压加速器，攻克训练期参数与优化器状态交换的存储带宽墙；（d）Leveraging High-Bandwidth Flash for High-Throughput LLM Inference（arXiv:2607.10186，2026）系统评估了 16-Die TSV 堆叠的 HBF 架构如何以单栈数倍于传统 SSD 的带宽承接高吞吐大模型权重与 KV 读流。",
    ),
    bullet_item(
        "LoomKV（arXiv:2611.32954，2026）与 AITurbo（USENIX FAST '26）—— 无损压缩与分组 I/O 治理读写放大 [27]：",
        "从数据体积与协议栈双管齐下削减放大：LoomKV 在 GPU 端通过 CUDA IPC 直接对 128-Token 跨层 KV 块（TileStream 记录）实施无损编码压缩后再落盘至 DRAM/SSD，加载时由 GPU 直接解压还原原始比特，大幅压低写入 SSD 的字节量与 PCIe 搬运带宽；AITurbo（FAST '26）则针对云端 AI 训练 Checkpoint 读写与推理 KV 加载中海量小文件与元数据放大问题，设计面向 AI 任务的分组 I/O API 与透明聚合层，显著提升云存储有效吞吐。",
        space_below=6,
    ),
    h3("8.3 横向对比与研究洞察"),
    p("表 11 总结了大模型负载下突破 NAND 读写带宽墙与治理 I/O 放大的代表性研究路线：", space_below=6),
    std_table([
        ["代表论文与来源", "攻克的放大/带宽瓶颈", "系统层级", "核心技术手段", "核心量化成效"],
        ["LLM in a Flash\n(Apple · ACL '24)", "权重随机小读放大、外部带宽受限", "算法 + 存储布局", "Windowing 跨 Token 复用 + Row-Column Bundling 大块连续合并", "超 DRAM 2× 模型：CPU 提速 4–5×，GPU 提速 20–25×"],
        ["PowerInfer-2\n(SOSP '24 / arXiv)", "移动 UFS/NAND 细粒度读放大与低吞吐", "运行时 + I/O 流水线", "神经元簇级 I/O 调度 + 热神经元常驻 DRAM + CPU/NPU 计算重叠", "12GB 内存手机流畅运行 47B 大模型"],
        ["InstInfer / Cambricon-LLM\n(HPCA / MICRO '24)", "长上下文 KV 与 70B 权重的 PCIe 外部总线墙", "CSD 盘内 / Chiplet 近存", "CSD 盘内 Attention 计算；NPU+NAND Chiplet 紧耦合与高效分块", "绕开主机 PCIe 墙，释放盘内/片内高聚合带宽"],
        ["Smart-Infinity\n(HPCA '24)", "SSD 卸载大模型训练的双向带宽瓶颈", "近存处理（NSP）真实硬件", "NSP 设备端硬件辅助梯度压缩/解压与近存更新", "显著提升 SSD 卸载训练的扩展性与端到端吞吐"],
        ["HBF-LLM / LoomKV / AITurbo\n(FAST '26 / arXiv '26)", "外置 PCIe 带宽天花板、KV 写体积与 Checkpoint 小 I/O 放大", "封装（HBF）+ 压缩 + 云存储 API", "16-Die TSV 高带宽闪存；GPU 无损 TileStream 块压缩；AI 分组 I/O API", "HBF 逼近 TB/s 级读带宽；显著削减 KV/Checkpoint 读写放大"],
    ]),
    callout(
        "第 8 节研究洞察（从“软件拼块凑整”迈向“算存融合与 TSV 扩宽”）：",
        "学术界治理大模型 NAND 带宽瓶颈已走过两代范式：第一代（LLM in a Flash、PowerInfer-2、LoomKV）在不改硬件的前提下，通过物理布局重组、神经元簇合并与无损压缩消除读/写放大，把 PCIe/UFS 接口利用率推向物理上限；第二代（InstInfer、Cambricon-LLM、Smart-Infinity、HBF）则正视“接口永远慢于阵列内部”的剪刀差（呼应第 1.2 节），要么把计算下沉到 SSD/NAND 芯片内部，要么通过 HBF 的 TSV 垂直堆叠与 64–96 Plane 彻底重构闪存带宽形态。",
        bg="#e6f4ea",
        label_color="#137333",
        font_size=9.5,
    ),

    # ================= SECTION 9: LLM-on-NAND (III) Write Endurance =================
    h2("9. 大模型负载下的 NAND 学术研究（三）：写寿命耗竭与磨损均衡治理"),
    h3("9.1 问题机理：打破“大模型只读不写”幻觉——KV Cache 日百 TB 写入如何“杀盘”"),
    p(
        "长期以来，业界普遍认为大模型推理属于“写一次权重、读千万次”的读密集负载，对 NAND 擦写寿命（P/E）并不敏感。但 2025–2026 年的多项实证论文彻底颠覆了这一假设：随着多轮对话、长程 Agentic 编码（如 Claude Code 工作流）与跨请求 Prefix 复用普及，Serving 系统为了用低廉存储容量换取昂贵 GPU Prefill 算力，正将海量动态生成的 KV Cache 持续刷入本地 SSD。一方面，生产集群单节点每日可产生 81–240 TB 的 KV 写入量；另一方面，PagedAttention 产生的碎片化小块追加（例如每生成 1K Token 触发高达 32K 次小写入）与 3D TLC 16KB 页 / 24–64 MB 大擦除块严重冲突，叠加传统 write-through / write-back 盲目落盘，导致标称 5 年质保的企业级 TLC SSD 往往在不到 1 年内即耗尽 TBW 报废。",
        space_below=6,
    ),
    h3("9.2 典型代表论文深度剖析"),
    bullet_item(
        "Gandalf —— Flash Shall Not Die!（arXiv:2610.30791，2026 年 10 月）—— 首个寿命感知的注意力语义级 KV 卸载系统 [28]：",
        "该论文基于 SemiAnalysis Claude Code 真实生产轨迹首次量化揭示了“KV Cache 杀盘”危机：代表性混合架构模型每日产生 81–240 TB KV 状态（并发活跃工作集峰值达 8.6 TB，远超主机 DRAM 经济上限），常规 SSD 寿命被压至不足 1 年。作者证明，单纯靠访问频次阈值过滤（如访问 2 次才写 SSD）会因忽视不同注意力层的未来复用差异而大幅拖垮缓存命中率。Gandalf 的核心突破在于引入应用层语义感知——将每轮对话高频重写、体积小且复用周期极短的线性注意力状态（Linear State）严格留在 DRAM，仅将高复用价值的传统全注意力（Full-Attention）KV Cache 准入写入 SSD。实测在几乎零命中率损失的前提下，将 SSD 寿命平均延长 7.3×，并可直接推广至 HBF 架构。",
    ),
    bullet_item(
        "HiFC（2025/2026）[29] 与 KiF（IEEE CAL '26）[30] —— 高耐久 pSLC 隔离分区与存内 KV 写管理：",
        "HiFC 实测持续长上下文服务每日产生 1.98 TiB KV 写入，明确指出普通 1TB TLC SSD 默认仅 750 TBW 无法支撑多年运行；论文提出绕过主机 DRAM 的 GPU-Direct Storage（GDS）块级直换引擎，并将全部高频 KV 写入严格隔离在盘内 200 GiB 高耐久 pSLC 分区（6,000 TiB TBW，较 TLC 提升 8×），最终实现 3 年 TCO 降低高达 4.5×。KiF（IEEE Computer Architecture Letters '26）则剖析了端侧存内计算（IFP）承载动态 KV 的磨损困境——指出每生成 1K Token 可触发 32K 次写操作并在 16KB 页上引发剧烈写放大，提出基于可靠 pSLC 写管理与专用片内 GEMV 加速器的存内 KV 方案，较常规 SSD 卸载吞吐提升 4.1×。",
    ),
    bullet_item(
        "KVNAND（arXiv:2512.03608，2025）[31] 与 LLM Inference in a Flash!（arXiv:2609.16161，2026）[32] —— 写磨损定量建模与静态字典“去写入化”：",
        "KVNAND 针对无 DRAM 的 3D NAND 存内推理架构，建立端侧 KV 写入可靠性模型，测算出 65B 模型以 3 tokens/s 持续解码 5 年将累计产生 143 TB KV 写入（且随解码速率线性放大），并通过离散/紧凑放置空间探索最大化器件寿命。同期研究 LLM Inference in a Flash! 则从数学表示上根治动态写磨损：提出基于闪存常驻静态字典的稀疏字典编码（Sparse Dictionary Coding），用极轻量的稀疏索引码替代原始 KV 向量写入，将“高磨损动态覆写”转化为“零磨损静态字典高并发读”，在长上下文下同步达成 4.4× 时延削减与 6.8× 能效提升。",
    ),
    bullet_item(
        "NVMe FDP 消除设备内 WAF + 短保持期（Relaxed Retention）释放物理 P/E 上限 [12]：",
        "除了削减主机写入量（Host Writes），降低设备内写放大（Device WAF）与提升物理 P/E 上限同等关键。Penn State 与 Samsung 在商用 PM9D3a FDP SSD 上的最新实测（arXiv:2610.02676v3，2026 年 12 月）证实，仅通过 Reclaim Unit Handle（RUH）隔离不同生命周期的数据流，即可在 90% 盘体利用率下将设备 WAF 压至 ~1.0。更进一步，学界与原厂共识指出：KV Cache 与训练中间 Checkpoint 均属于小时/天级短生命周期派生数据，若通过协议显式下发松弛保持期（Relaxed Retention）提示、允许控制器降低编程脉冲电压精度，可大幅削减隧穿氧化层磨损，使 TLC/pSLC 物理 P/E 寿命放大 10–50×。",
        space_below=6,
    ),
    h3("9.3 横向对比与研究洞察"),
    p("表 12 系统对比了治理大模型 NAND 写寿命耗竭的四条代表性学术技术路线：", space_below=6),
    std_table([
        ["代表论文与来源", "揭示的写入磨损痛点", "治理层级", "核心降磨损 / 延寿机制", "核心量化成效"],
        ["Gandalf\n(arXiv Oct 2026)", "Claude Code 生产轨迹日写 81–240 TB KV，常规 SSD 寿命 < 1 年", "应用语义 + 分层准入", "按注意力类型分流：短命 Linear State 留 DRAM，高复用 Full-Attention KV 进 SSD", "SSD 寿命平均延长 7.3×，缓存命中率几乎零损失"],
        ["HiFC / KiF\n(2025 / IEEE CAL '26)", "持续长上下文日写 1.98 TiB；每 1K Token 触发 32K 小写放大", "介质模式（pSLC）+ GDS/IFP", "GDS 绕过 DRAM 将 KV 隔离至 200 GiB pSLC 区（6,000 TiB TBW）；片内 pSLC 管理", "3 年 TCO 降最高 4.5×；KiF 吞吐较 SSD 卸载提升 4.1×"],
        ["KVNAND / Dict-KV\n(arXiv '25 / '26)", "65B @ 3 tok/s 5 年写 143 TB，且随吞吐线性增长", "数据表示 + 放置优化", "寿命导向 KV 放置探索；静态闪存字典 + 稀疏字典编码消除动态 KV 覆写", "大幅削减闪存动态写流量；长上下文时延降 4.4×、能效 6.8×"],
        ["FDP + Relaxed Retention\n(PSU/Samsung '26)", "高利用率下碎片写致 GC 写放大与高压编程氧化层疲劳", "NVMe 协议 + 器件物理", "NVMe FDP 冷热流隔离压低 WAF；短生命周期弱编程放宽断电保持期", "90% 利用率下 WAF→~1.0；松弛保持期理论延寿 10–50×"],
    ]),
    callout(
        "第 9 节研究洞察（大模型写寿命治理的四道防线）：",
        "公式“实际磨损 = 主机写入量 × 设备 WAF ÷ 物理 P/E”精准刻画了学术界的四道防线：（1）语义过滤减主机写（Gandalf）；（2）压缩与字典编码消源头写（LoomKV / 稀疏字典）；（3）物理隔离压低 WAF（NVMe FDP / HiFC pSLC 分区）；（4）高耐久介质或短保持期抬升物理 P/E（XL-FLASH 50–60 DWPD / Relaxed Retention）。这同时警示架构师：绝对不可直接用 1 DWPD 读密集 TLC 盘（如第 11.2 节的 3.84TB 华为盘）无过滤地承接高频 KV Cache 卸载！",
        bg="#fef7e0",
        label_color="#b06000",
        font_size=9.5,
    ),

    # ================= SECTION 10: LLM-on-NAND (IV) Reliability & Fault Tolerance =================
    h2("10. 大模型负载下的 NAND 学术研究（四）：介质可靠性、读干扰与容错协同"),
    h3("10.1 问题机理：高频热读引爆的读干扰雪崩与存内推理的比特容错边界"),
    p(
        "大模型负载把 3D NAND 闪存的可靠性推向了“一热一算”两个极端：（1）在读密集端（常驻模型权重、热点 MoE 专家、RAG 向量索引与高频系统提示词 Prefix KV），同一批物理块会被循环读取数百万至上亿次。由于 3D CTF NAND 每次读取需对同串其余数百条未选中字线施加 6–8V 通过电压 VPASS，高频热读会迅速累积读干扰（Read Disturb）电荷注入误差，迫使 SSD 控制器频繁触发读重试（Read Retry）与整块搬移的读回收（Read Reclaim），使可靠性问题直接演变为剧烈的性能断崖与额外写磨损；（2）在算存融合端（晶圆键合 W2W 3D NAND 存内执行 FFN/Attention），阵列下方 CMOS 逻辑面积寸土寸金，无法容纳传统 SSD 控制器中庞大的软判决 LDPC 译码器；而大模型权重对高位比特（尤其是浮点指数位 MSB）翻转极为敏感，原始误码率（RBER）一旦失控将直接导致困惑度（Perplexity）飙升或静默数据损坏（SDC）。",
        space_below=6,
    ),
    h3("10.2 典型代表论文深度剖析"),
    bullet_item(
        "现代商用 SSD 读干扰系统级实证（arXiv:2608.14073，2026 年 8 月）[33] 与 3D CT NAND 读干扰机理治理 [34]：",
        "2026 年 8 月的最新实证研究对十余款现代商用 NVMe SSD 进行了系统级读干扰压力测试，暴露出令人警觉的事实：3D NAND 单 Block 页数暴增使单次读干扰波及范围急剧扩大，一旦块读次数跨越阈值（典型约 400K 次）触发读回收（Read Reclaim）与读重试，绝大多数商用盘的平均读带宽较峰值下滑 22.1%（最差盘高达 83.8%），部分盘甚至周期性断崖跌至 ~1 MB/s，产生长达 1 秒级别的读长尾冻结！器件与 FTL 协同研究（Chun et al. / TCAD）则提出通过多档低读压模式（降低 VPASS 抑制指数级读干扰）、热读数据定向放置于快页/抗干扰块以及前瞻式平滑读回收，将读干扰管理时间开销削减 73% 并显著抹平 I/O 响应抖动。",
    ),
    bullet_item(
        "NVLLM（arXiv:2604.25699，2026）—— 面向 3D NAND 存内大模型推理的乱序容错点积引擎（OoO-ECDP）[35]：",
        "针对晶圆键合（W2W）3D NAND 直接在闪存下方 CMOS 执行大模型 FFN 计算时“CMOS 面积受限 + NAND 非零 RBER 推高困惑度与拉低推理精度”的死结，NVLLM 提出将错误检测与纠错彻底解耦的容错点积引擎（ERDPE）。其计算流水线直接消费原始 NAND 页读出数据执行 BF16/INT8 点积，并为每条 PE 通道配备双缓冲与飞权重寄存器（Fly-Weight Register）：当某权重段检测到 ECC 报错时，MAC 单元无需停顿等待纠错，而是通过旁路立即消费下一健康权重段，同时由仲裁器将出错段送入共享计分板（Scoreboard）在后台异步纠错回填。最终仅付出 2.7% 的 CMOS 面积代价，即在非零 RBER 条件下维持满周期 MAC 吞吐与零精度退化，在最高 30B 参数模型上较 A800 外部卸载加速 16.7–37.9×、较 SSD 方案加速 4.7×，数据搬运能耗降低 5.6×。",
    ),
    bullet_item(
        "面向神经网络权重的闪存原生容错编码 —— WISER（DATE '21，Samsung & SKKU）[36]、实数域 ECC-DNN（arXiv:2602.00076，2026）[37] 与 MCFlash（arXiv:2605.05119，2026）[38]：",
        "（a）WISER 针对 MLC/TLC NAND 存储神经网络权重时的非对称电压态漂移错误，提出权重位翻转编码（Weight-bit Inversion），把易错比特映射至高稳态电压区间并重点保护权重高位，在 16K P/E 高磨损下大幅抑制精度坍塌；（b）实数域 ECC-DNN（2026）在不增加额外模型参数与外部校验存储的前提下，在训练期对权重施加结构化实数线性约束，借助线性规划与稀疏恢复在推理期联合检测并纠正存储位翻转与计算通路错误；（c）MCFlash（2026）直接在商用现货（COTS）3D NAND 芯片上结合 MLC 数据编码与动态参考电压 VREF 调优，首次实现超 10 亿次无错片内批量按位运算，在经历 10,000 次 P/E 磨损后仍将误码率压制在 0.015% 以下。",
    ),
    bullet_item(
        "大规模推理集群的分级校验与“丢弃重算代纠错”实践（SDC 防护）[39]：",
        "面向云端大规模推理节点与分布式 KV 池（如 CMX/G3.5 层），系统可靠性设计正从“所有数据一视同仁执行毫秒级重型纠错”转向语义分级契约：（1）模型静态权重属于高敏持久态，单个浮点指数位静默损坏（SDC）就会导致模型永久性输出乱码/幻觉，加载前必须强制端到端校验和（Checksum）验证；（2）KV Cache 属于可由原始 Prompt 重新计算的派生临时态，只需轻量每块校验和快速检错——一旦底层 NAND 发生不可纠错读失败或触发高耗时软判决重试，直接向上层快速报错并由 GPU 丢弃重算（Discard & Recompute），在杜绝静默精度腐败的同时守住微秒/毫秒级推理尾时延确定性。",
        space_below=6,
    ),
    h3("10.3 横向对比与研究洞察"),
    p("表 13 汇总了大模型负载下治理 NAND 读干扰、存内 RBER 与静默数据损坏（SDC）的代表性学术与工程方案：", space_below=6),
    std_table([
        ["代表论文与实践", "面对的可靠性威胁", "技术切入点", "核心容错 / 抗干扰机制", "核心量化成效"],
        ["Read Disturb 实证 & 3D CT 治理\n(arXiv Aug '26 / TCAD)", "热权重/RAG 索引高频循环读引发读干扰、Read Retry 与 Read Reclaim 雪崩", "FTL + 器件读压协同", "揭示商用盘读带宽周期跌至 ~1 MB/s；多档低 VPASS 读压 + 抗干扰放置 + 前瞻读回收", "实测商用盘均值掉速 22%（最差 83.8%）；前瞻治理降开销 73%"],
        ["NVLLM (OoO-ECDP)\n(arXiv 2026)", "W2W 3D NAND 存内 FFN 计算 CMOS 面积受限 + RBER 拉高 LLM 困惑度", "存内微架构 + 轻量 ECC", "检错与纠错解耦 + 双缓冲乱序点积旁路 + 共享计分板异步回填", "仅 2.7% CMOS 面积实现零精度损失；加速 16.7–37.9×，能耗降 5.6×"],
        ["WISER / ECC-DNN / MCFlash\n(DATE / arXiv '26)", "高磨损 MLC/TLC 状态漂移、权重/通路联合错、片内运算误码", "编码层 + 电压调优", "权重位翻转避高错态；实数域线性约束联合纠错；动态 VREF 片内运算", "16K P/E 稳保权重精度；MCFlash 10K P/E 后误码率 < 0.015%"],
        ["大规模推理分级 SDC 防护\n(云端/CMX 实践)", "权重高位静默腐败（永久幻觉）与 KV 重试拖垮尾时延", "系统语义分级契约", "权重加载强端到端校验和；派生 KV 块轻量检错 + 失败直接丢弃重算", "杜绝静默精度崩塌，同时消除毫秒级软判决重试长尾"],
    ]),
    callout(
        "第 10 节研究洞察（从“统一 10⁻¹⁸ 强纠错”迈向“大模型语义分级可靠性”）：",
        "传统块存储将每一字节视为同等不可容错的金融账本，付出巨大 LDPC 面积、Read Retry 尾时延与 Read Reclaim 写放大代价。而大模型工作负载天然具备鲜明的语义分层：静态权重与向量图拓扑极怕高位比特静默翻转和热读干扰（需要低读压/前瞻读回收、端到端校验或 NVLLM 式乱序无损纠错）；动态 KV Cache 则是短寿命派生数据，最适合“轻量检错 + 快速失败丢弃重算 + 松弛保持期”的软硬协同契约。这一范式转变正在重塑下一代 AI-Native SSD 与 HBF 的纠错电路设计。",
        bg="#fce8e6",
        label_color="#c5221f",
        font_size=9.5,
    ),

    # ================= SECTION 11: Synthesis, Selection & Open Challenges =================
    h2("11. 面向系统架构师的选型框架、商用盘实案对比与开放挑战"),
    h3("11.1 三类典型场景的介质与协议栈匹配"),
    get(115), # Selection intro
    get(116), # Scenario A
    get(117), # Scenario B
    get(118), # Scenario C

    h3("11.2 典型商用盘实案对比：Kioxia XL-FLASH vs. 华为 HWE72P453T8L007N（3.84TB Gen5 TLC）"),
    p(
        "为将前文的介质分类、4KB 时延拆解、长尾 SLA 与大模型写寿命框架落地到具体硬件选型，本节选取一块实机识别到的华为企业级 NVMe SSD——VID/SSVID = 0x19e5、型号 HWE72P453T8L007N、固件 1073、NVMe 2.0、容量 3.84 TB（约 3.49 TiB）、当前命名空间 512B LBA（支持 4KB LBA）、9 档电源状态（25W–9W）、警告/临界温度 83°C/85°C、Volatile Write Cache Not Present——与 Kioxia XL-FLASH（FL6 商业盘与 Gen 3 / GP2 路线）进行逐项对标。依据华为企业盘编码规则（对照前代 PCIe 4.0 ES3500P V6 型号 HWE62P44...）及官方规格核验，HWE72P453T8L007N 属于华为第 7 代 PCIe 5.0 × 4 / NVMe 2.0 读密集型 3D TLC 企业盘（对应华为 OceanDisk 300P PCIe 5.0 3.84 TB 1 DWPD 规格族：工作温限 0–83°C、顺序读/写 14,800/8,200 MB/s、4K 随机读/写 3,000K/350K IOPS、QD1 读/写 58/7 µs）。",
        space_below=6,
    ),
    p(
        "表 14 从底层介质、接口协议、4KB 读写时延、长尾 SLA、寿命与成本六个维度系统对比两者的本质定位差异：",
        space_below=6,
    ),
    std_table([
        ["对比维度", "华为 HWE72P453T8L007N\n(OceanDisk 300P PCIe 5.0 级，3.84TB)", "Kioxia XL-FLASH（整盘与介质）\nFL6 (Gen1/PCIe 4.0) → GP2 (Gen3/PCIe 6.0)"],
        ["产品层级与核心定位", "高性能通用/读密集型 3D TLC 企业盘（1 DWPD，7% OP）；面向数据中心常规热温数据、高带宽读与数据库主存盘。", "存储级内存（SCM）专用超低时延闪存；面向 AI KV Cache、向量索引热层、金融/数据库 WAL 日志等严苛尾时延层。"],
        ["底层介质与物理颗粒度", "主流 3D TLC（3 bit/cell）；16KB 物理页、4–6 Plane、One-Shot 大页组合写、24–64 MB 大擦除块。", "专用 SLC（Gen 2 可选 MLC）；16-Plane 短线重构、原生 4KB 物理页（Gen 3 专项优化 512B）、1–4 MB 小擦除块。"],
        ["接口协议与功耗/温控", "PCIe 5.0 × 4 / NVMe 2.0；25W 峰值包络（平均 18W，<5W Idle），9 档电源（25W–9W）；警告 83°C / 临界 85°C。", "FL6：PCIe 4.0 × 4 / NVMe 1.4（14–19W）；GP2：PCIe 6.0 × 4 / NVMe 2.x（面向 GPU 直连高速链路）。"],
        ["4KB 随机读基础时延 (QD1)", "官方标称 58 µs（典型 Gen5 TLC 水平，其中介质 tR ~40 µs 占约 70%）。", "FL6 整盘 29 µs（Gen1 tR ~4 µs）；Gen 3 介质 tR 3 µs，整盘预期 ~10–15 µs（轮询）。读时延快 2–5×。"],
        ["4KB 写时延与 VWC=0 语义", "官方标称 7 µs（PLP 保护写缓存 ACK）；真实 3D TLC 后端落盘 tPROG 350–1,200 µs，稳态 4K 随机写 350K IOPS。", "FL6 标称 8 µs（PLP ACK）；真实介质 tPROG 仅 30–75 µs（4KB 原生页无合并），稳态写反压极轻。"],
        ["长尾时延 (P99.9 稳态)", "纯读低-中 QD 可守 ~120–200 µs；70/30 混合稳态下受 3.84TB 较小 Die 数与 7% OP 制约，P99.9 跃升至 0.9–2+ ms。", "依托宽窗口 SLC、几乎无 Read Retry 与 16-Plane 极低冲突，混合读写稳态 P99.9 可原生逼近/守住 100–200 µs。"],
        ["顺序带宽与峰值 IOPS", "14,800 MB/s 读 / 8,200 MB/s 写；4K 随机读 3.0M IOPS。顺序带宽显著强于旧代 PCIe 4.0 FL6。", "FL6：1.5M 读 / 400K 写 IOPS；未来 GP2（PCIe 6.0）：28 GB/s 与 18M+ IOPS（512B 细粒度）。"],
        ["寿命、容量与 2026 年底成本", "1 DWPD（5 年约 7 PBW）；容量 3.84TB（同族可达 30.72TB）；企业级 TLC 约 $220–$320/TB（单盘约 $850–$1,250）。", "50–60 DWPD（写耐久高 50–60×）；单盘多为 800GB–3.2TB；约 $1,000–$1,800/TB（每 TB 贵 4–6×，但按每 PB 写入成本仅 1/5–1/10）。"],
    ], font_size=8.2),
    callout(
        "针对 HWE72P453T8L007N 实机 NVMe 参数的三项关键工程解读：",
        "（1）“无易失写缓存（VWC Not Present）”并非没有写缓存——恰恰相反，该盘配备了企业级硬件掉电保护（PLP），板载 DRAM 写缓存在断电时可安全落盘，因此协议层声明为非易失（VWC = 0），主机无需频繁下发 NVMe Flush，这也是其 QD1 写时延低至 7 µs 的原因；（2）512B LBA vs. 4KB LBA 务必重格式化——当前命名空间运行在 512B 逻辑块下，对 16KB 物理页 / 4KB 映射粒度的 3D TLC 盘极易在非对齐小写入时诱发控制器内部 RMW（读-改-写），生产上线前建议优先执行 nvme format 切换至 4KB LBA（而 XL-FLASH Gen 3 才在物理层专门优化了 512B 读取）；（3）9 档电源（25W–9W）与 83°C/85°C 温控——PCIe 5.0 满载功耗高，9 档电源用于精细化功耗封顶与动态降频，高密机箱需保证风道充足，避免逼近 83°C 警告线触发热节流破坏尾时延；同时 3.84TB 1 DWPD 定位读密集，结合第 9 节 Gandalf/HiFC 的写寿命洞察，若需高频 KV Cache 卸载或严苛混合 P99.9，应搭配 XL-FLASH 热层（或至少选用 3 DWPD 混合型大容量版）。",
        bg="#e6f4ea",
        label_color="#137333",
        font_size=9.5,
    ),

    h3("11.3 2027 年关键跟踪节点与开放挑战（Open Challenges）"),
    get(119), # 2027 tracking callout
    bullet_item(
        "挑战一 — 细粒度与成本的长期博弈：",
        "如何通过 CBA 混合键合与规模效应将 SLC 型 SCM 介质成本稳定压至 TLC 的 2.5–3× 以内，决定其能否从利基缓存扩张为 AI 推理标配内存扩展层。",
    ),
    bullet_item(
        "挑战二 — 跨层确定性 SLA 的生态碎片化：",
        "NVMe FDP、PLM、Read Recovery Level 与 OCP 遥测虽已标准化，但不同主控实现差异大，上层大模型框架（vLLM / SGLang）与数据库仍缺乏开箱即用的自适应尾时延与寿命治理接口。",
    ),
    bullet_item(
        "挑战三 — 短保持期（Relaxed Retention）与分级可靠性协议标准化：",
        "在 KV Cache 等小时/天级临时数据场景中，若能通过 NVMe 协议标准化显式传递数据寿命与可重算语义契约，可在不换介质的前提下大幅降低 TLC/SLC 编程应力、Read Retry 尾时延与读干扰开销。",
        space_below=8,
    ),

    # ================= SECTION 12: References =================
    h2("12. 参考文献与公开资料来源（References）"),
    p("以下汇总本综述引用的核心学术论文、原厂公开技术披露、第三方实测基准及市场追踪机构数据：", font_size=9.5, space_below=4, text_color="#5f6368"),
    ref_item("[1]", "Kouchi et al., \"A 128-Gb 1-b/cell 96-Word-Line-Layer 3-D Flash Memory to Improve Random Read Latency With tPROG = 75 µs and tR = 4 µs,\" IEEE ISSCC / JSSC, 2020."),
    ref_item("[2]", "Kioxia Forum / Tom's Hardware, \"Kioxia's 3rd-gen XL-Flash hits Optane-class 3-microsecond read latency with 70% higher density (ahead of 18M IOPS GP2 SSDs),\" Nov 2026."),
    ref_item("[3]", "Samsung Electronics, \"Z-SSD SZ985 Brochure (99.999% read QoS <90 µs / 150 µs mixed)\" & FMS 2025/2026 zNAND-O / V10 BV-NAND disclosures."),
    ref_item("[4]", "Wu et al., \"Reducing SSD Read Latency via NAND Flash Program and Erase Suspension,\" USENIX FAST '12."),
    ref_item("[5]", "Hao et al., \"The Tail at Store: A Revelation from Millions of Hours of Disk and SSD Deployments,\" USENIX FAST '16."),
    ref_item("[6]", "Yan et al., \"Tiny-Tail Flash: Near-Perfect Elimination of Garbage Collection Tail Latencies in NAND SSDs,\" USENIX FAST '17."),
    ref_item("[7]", "Hao et al., \"MittOS: Supporting Millisecond Tail Tolerance with Fast Rejecting SLO-Aware OS Interface,\" ACM SOSP '17."),
    ref_item("[8]", "Li et al., \"IODA: A Host/Device Co-Design for Strong Predictability Contract on Modern Flash Storage,\" ACM SOSP '21."),
    ref_item("[9]", "Skourtis et al. / Klimovic et al., \"RAIL: Predictable, Low Tail Latency for NVMe Flash,\" ACM Transactions on Storage (TOS), 2021–2022."),
    ref_item("[10]", "Kim et al. (Mutlu Group), \"Reducing Solid-State Drive Read Latency by Optimizing Read-Retry,\" ACM ASPLOS '21."),
    ref_item("[11]", "Yang et al. (Alibaba Cloud), \"The Past, the Present and the Future of Local Storage in Cloud (RISTRETTO / LATTE),\" USENIX FAST '26."),
    ref_item("[12]", "Lan et al. (Penn State & Samsung), \"FDP: The Data Placement Promise of Modern NVMe SSDs,\" arXiv:2610.02676v3, Dec 2026."),
    ref_item("[13]", "COLA: \"Enabling Low-latency Reads for Flash-based SSDs via Code-Level Optimization,\" DAC '26; Micron, \"Why latency in mainstream data center SSDs matters\" & \"FDP and Latency Monitor\" technical blogs, 2024."),
    ref_item("[14]", "Commercial Benchmarks & Specs: ServeTheHome (Kioxia CM9-R Oct 2026, XD8 Dec 2026, Phison Pascari X201P Dec 2026, DapuStor X2900P Aug 2023); Tom's Hardware (Kioxia CD9P-R Dec 2026); DapuStor X5900P / R5100; Intel Optane P5800X Brief; Solidigm D7-PS1010 / D5-P5336; Kioxia FL6."),
    ref_item("[15]", "Market & Pricing Trackers (2025–2026): TrendForce, MemoryIndex, Silicon Analysts (NAND 1Tb TLC / 2Tb QLC Die, DDR4 EOL spot/contract inversion, DDR5 RDIMM, HBM3E/HBM4 ASP guidance, Dec 2026)."),
    ref_item("[16]", "Huawei Enterprise, \"OceanDisk 300P Superior-Performance SSD Specifications (PCIe 5.0 × 4, NVMe 2.0, 3D TLC, 3.84 TB 1 DWPD: 14,800/8,200 MB/s, 3,000K/350K IOPS, 58/7 µs QD1, 0–83°C),\" e.huawei.com, 2026."),
    ref_item("[17]", "Zheng et al. (SJTU IPADS), \"SolidAttention: Low-Latency SSD-based Serving on Memory-Constrained PCs,\" USENIX FAST '26 (Feb 2026)."),
    ref_item("[18]", "Janus Authors, \"Efficient Agentic LLM Serving over SSD-based Sparse KV Storage,\" arXiv:2609.36938, Sep 2026."),
    ref_item("[19]", "Qin et al. (Moonshot AI & Tsinghua), \"Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving,\" USENIX FAST '25 (Best Paper)."),
    ref_item("[20]", "Guo & Lu, \"PipeANN / OdinANN: Low-Latency Graph-Based Vector Search on SSD,\" OSDI '25/'26; Zhuang et al., \"ConStore: Search-Overlapped Prefetch and Co-Retrieval-Aware Content Storage for Disk-Based ANNS,\" arXiv:2610.21676, Oct 2026."),
    ref_item("[21]", "Alizadeh et al. (Apple), \"LLM in a Flash: Efficient Large Language Model Inference with Limited Memory,\" ACL '24."),
    ref_item("[22]", "Xue et al. (SJTU IPADS), \"PowerInfer-2: Fast Large Language Model Inference on a Smartphone,\" SOSP '24 / arXiv:2406.06282."),
    ref_item("[23]", "Pan et al., \"InstInfer: In-Storage Attention Offloading for Cost-Effective Long-Context LLM Inference,\" arXiv:2409.04992 / HPCA."),
    ref_item("[24]", "Yu et al., \"Cambricon-LLM: A Chiplet-Based Hybrid Architecture for On-Device Inference of 70B LLM,\" IEEE/ACM MICRO '24."),
    ref_item("[25]", "Jang et al., \"Smart-Infinity: Fast Large Language Model Training using Near-Storage Processing on a Real System,\" IEEE HPCA '24."),
    ref_item("[26]", "\"Leveraging High-Bandwidth Flash for High-Throughput LLM Inference,\" arXiv:2607.10186, Jul 2026."),
    ref_item("[27]", "LoomKV: \"Lossless KV Cache Compression from GPU Memory to SSD for LLM Serving,\" arXiv:2611.32954, Nov 2026; Hao et al., \"AITurbo: Fast Cloud Storage for AI Jobs via Grouped I/O API,\" USENIX FAST '26."),
    ref_item("[28]", "Gandalf Authors, \"Flash Shall Not Die! Increasing Flash Storage Lifetime for KV Cache Offloading,\" arXiv:2610.30791, Oct 2026."),
    ref_item("[29]", "HiFC Authors, \"HiFC: High-efficiency Flash-based KV Cache Swapping for Scaling Long-Context LLM Serving,\" 2025/2026."),
    ref_item("[30]", "KiF Authors, \"KiF: Accelerating Low-Batch LLM Inference Using In-Flash KV Cache,\" IEEE Computer Architecture Letters (CAL), 2026."),
    ref_item("[31]", "Deng et al., \"KVNAND: Efficient On-Device Large Language Model Inference Using DRAM-Free In-Flash Computing,\" arXiv:2512.03608, Dec 2025."),
    ref_item("[32]", "\"LLM Inference in a Flash! (Sparse Dictionary KV Coding & Compute-in-Flash),\" arXiv:2609.16161, Sep 2026."),
    ref_item("[33]", "\"Experimental Study on System-Level Performance Impact of Read Disturbance in Modern SSDs,\" arXiv:2608.14073, Aug 2026."),
    ref_item("[34]", "Chun et al. / Ha et al., \"Read Disturb and Reliability: The Complete Story for 3D CT NAND Flash\" & Retention-Correlated Read Disturb Mitigation, IEEE TCAD / Storage Systems."),
    ref_item("[35]", "NVLLM Authors, \"NVLLM: A 3D NAND-Centric Architecture Enabling Edge on-Device LLM Inference (OoO-ECDP),\" arXiv:2604.25699, Apr/Aug 2026."),
    ref_item("[36]", "Jang & Ko (Samsung Electronics & SKKU), \"WISER: Deep Neural Network Weight-bit Inversion for State Error Reduction in MLC NAND Flash,\" DATE '21."),
    ref_item("[37]", "\"Real-Numbered Error Correction Code for Neural Network (ECC-DNN),\" arXiv:2602.00076, Oct 2026."),
    ref_item("[38]", "\"MCFlash: Bulk Bitwise Processing in 3D NAND with Dynamic Reference Voltage Tuning,\" arXiv:2605.05119, May 2026."),
    ref_item("[39]", "Industry SDC & AI Storage Reliability Guidelines (Model Weight Load Checksum & CMX G3.5 KV Tier Per-Block Integrity Verification), 2026."),

    {"op": "horizontal-rule"},
    {
        "op": "append",
        "text": "超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v10）  •  基于公开论文、原厂披露与实测数据整理（2026 年 12 月）",
        "alignment": "CENTER",
        "font_size": 8,
        "text_color": "#9aa0a6",
        "italic": True,
        "space_above": 4,
    },
]

# Sanity check: ensure all 14 tables are present
tables = [o for o in ops if o["op"] == "insert-table"]
assert len(tables) == 14, f"Expected 14 tables, got {len(tables)}"

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ops, f, ensure_ascii=False, indent=2)

print(f"Wrote {len(ops)} survey ops ({len(tables)} tables) to {OUT_JSON}")
