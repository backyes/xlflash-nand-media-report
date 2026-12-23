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

def h4(text):
    return {
        "op": "heading",
        "text": text,
        "level": "4",
        "font_family": "Roboto",
        "font_size": 11,
        "bold": True,
        "text_color": "#174ea6",
        "space_above": 8,
        "space_below": 3,
    }

def paper_deep_dive(title, formulation, algorithm, setup, ablation):
    return [
        h4(title),
        bullet_item("① 核心问题与数学建模：", formulation, space_below=2),
        bullet_item("② 算法流程与微架构机制：", algorithm, space_below=2),
        bullet_item("③ 实验环境与复现配置：", setup, space_below=2),
        bullet_item("④ 关键消融结果与适用边界：", ablation, space_below=5),
    ]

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
    h3("7.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        "7.2.1 SolidAttention（USENIX FAST '26，Zheng et al.，上海交大 IPADS）[17]",
        "针对消费级 PC（仅 8–16 GB DRAM、6–8 GB 显存）运行 128K 长上下文推理时，8B 模型单 KV Cache 即占 16+ GB（超权重 4×）的困境，论文将动态稀疏注意力卸载到 SSD 时的端到端时延拆解为“块选择 + 散点随机读 + 注意力计算”：传统动态稀疏（Quest/InfLLM）按上下文将 KV 切块并提取代表向量，解码时选 Top-k 块（Score_b = q · id_b），但 K、V 分离存储导致单次读取粒度减半、I/O 次数翻倍，且增大逻辑块尺寸会直接劣化模型精度。",
        "三大软硬协同机制：（a）零开销 Token 级 K/V 交错合并（Consolidation）——在模型初始化阶段直接预拼接权重矩阵 W_KV = Concat(W_K, W_V)，通过单次矩阵乘法直接生成 Token 级交错排列的 [K_t, V_t] 连续布局，免去运行时重排开销，在不改变块内 Token 数（零精度损失）的前提下将单次 SSD 传输粒度翻倍、I/O 请求数减半；（b）投机式跨步预取器（Speculative Prefetcher）——利用相邻解码迭代间 Top-k 稀疏块集合的高度重合性，提前异步触发下一轮高概率 KV 块的 SSD 读取；（c）SSD 感知微任务 DAG 调度器——将层内计算与异步磁盘读取拆解为细粒度微任务节点，按数据依赖图精细重叠 GPU 计算与 SSD I/O。",
        "代码规模约 25K 行 C++/CUDA，基于 llama.cpp 实现；复现硬件覆盖消费级独显（NVIDIA RTX 4070）与核显（Intel Arc iGPU）及主流 NVMe SSD；评测 8B 级模型在最高 128K 上下文长度下的单并发交互式服务，对比 llama.cpp（全内存/换页）与基于批处理隐藏时延的 FlexGen。",
        "在 128K 上下文下实现最高 3.1× 解码加速、98% 的 KV 内存占用削减与 46% 能效提升。局限性在于其预取高度依赖相邻解码步的注意力局部性，若遇极端上下文跳转（如多文档随机问答），预取命中率下降会重新暴露部分 SSD 读时延。",
    ),
    *paper_deep_dive(
        "7.2.2 Janus（arXiv:2609.36938，He et al.，上海交大 & Infrawaves，2026）[18]",
        "针对多轮 Agentic 工作流（长历史 P = 70K–375K、中长追加查询 L = 1K–22K、短输出 O = 200–1K）的稀疏注意力模型（DeepSeek-V4 / GLM-5.2），论文量化揭示了两大定律：① Append-Prefill 阶段吃掉 ~99% 的历史 SSD KV 读取（随后数百步 Decode 几乎全命中 HBM）；② 多轮重复检索造成累计读/写放大达 3.9–23.5×，且并发 SSD 写会令读带宽暴跌近 60%。常规精确稀疏选择表示为式 (1)：S_t^(ℓ) = Idx^(ℓ)(h_t^(ℓ), {z_s^(ℓ)}_{s∈⟦P⟧}; k)，必须等层 ℓ 索引器算完才能读盘，导致 SSD 读直接卡在关键路径（占 Append-Prefill 耗时 >30%）。",
        "四大无损协同算法：（a）免训练前瞻预测（式 2）——提前 d 层复用目标层索引器，用早期隐状态预测：Ŝ_t^(ℓ) = Idx^(ℓ)(h_t^(ℓ−d), {z_s^(ℓ)}_{s=1}^P; k)，取并集 Ŝ^(ℓ) = ⋃_t Ŝ_t^(ℓ) 立即预取，到达层 ℓ 后仅对漏检差集 S^(ℓ) \\ Ŝ^(ℓ) 发纠偏读（Corrective Read），严格保证输出比特级无损；按模型结构对齐预测距离（DeepSeek-V4 稀密交替取 d = 2，GLM-5.2 IndexShare 取 d = 4），实测 Recall > 96%（仅 <4% 留关键路径）、冗余 < 5–10%；（b）无同步并行预测（式 3）——按历史分片 C_n 切分到 N 张 GPU，各卡独立求局部 Top-(k/N)：Ŝ_t^(ℓ,n) = Idx^(ℓ)(h_t^(ℓ−d), {z_s^(ℓ)}_{s∈C_n}; k/N) 并直接本地发 SSD 预取，彻底消除跨卡同步，预测加速 2.3–2.8×；（c）尽力读合并（Best-Effort Read Packing）+ CPU 辅助写合并（仅需 16 GiB CPU 缓冲即支撑 1.6T 模型，将 PagedAttention 散页按 Token 序整理为大块顺序写）；（d）阶段感知写限流（Phase-Aware Write Capping）——将后台写切为 256 MB 块，探测到在途 SSD 读时将单盘写带宽封顶在 512 MB/s，立刻挽回 ~90% 的满速读带宽。",
        "44K 行 Python + C++/CUDA，集成 vLLM 后端与 Tutti GPU 直连 NVMe（SQ/CQ 门铃）；实机配置为 8× NVIDIA H200（141 GB HBM，900 GB/s NVLink）+ 1 TB DRAM（实验中严格限制仅用 16 GB 缓冲）+ 8× KIOXIA CD8P-R 7.68 TB PCIe 5.0 SSD；模型覆盖 DeepSeek-V4-Flash（284B）、DeepSeek-V4-Pro（1.6T）、GLM-5.2（753B），均用 FP8 存权重/KV、FP4 存索引键；数据集为 SWE-Bench-Pro、Terminal-Bench 及工业界真实 Agentic 轨迹，基线对比 LMCache 与 Tutti。",
        "将暴露在关键路径的 SSD I/O 压缩至 Append-Prefill 总耗时的 < 6.5%，端到端 TTFT 较 LMCache/Tutti 加速 1.57–3.69×（均值 1.22–1.85×），同时解码效率零损失。局限性在于依赖模型原生内置轻量 Indexer，对稠密全注意力模型不直接适用。",
    ),
    *paper_deep_dive(
        "7.2.3 Mooncake（USENIX FAST '25 Best Paper，Qin et al.，月之暗面 & 清华大学）[19]",
        "构建长上下文 Prefill 算力模型：FLOPs_prefill = 2·P_lin·n + 2·L·d·n²（以 70B 模型 80 层、d = 8192 计，二次项与线性项在 n ≈ 104,446 Token 处交叉），同时定义显存占用代价 S·T（空间 × 驻留时长）。商业 SLO 合同同时约束 P90 TTFT ≤ 10× 空载基线与 P90 TBT ≤ 5× 空载基线，任一违约即计为零有效吞吐（Goodput = 0）。若仅在解码池入口做局部拒绝，过载请求白白耗尽 Prefill 算力；而朴素早期拒绝因 Prefill 到 Decode 的时延滞后，会诱发长达 20 分钟的集群反相负载剧烈振荡。",
        "（a）KVCache 中心 PD 分离与池化存储（Mooncake Store）——将集群各节点空闲 CPU DRAM、本地 NVMe SSD 与 RDMA 网卡整合为统一分布式缓存池，采用逐层异步预取与落盘（Layer-wise Streaming）将 KV 及时移出 HBM 以最小化 S·T；（b）Conductor 缓存感知调度（Algorithm 1）——对每个 Prefill 节点估算总 TTFT = T_queue + T_transfer + T_prefill，综合前缀命中率与队列长度选出满足 TTFT SLO 的最短节点，并基于启发式自动复制热点 KV 块；（c）基于系统级预测的早期拒绝（Prediction-Based Early Rejection）——不预测易失准的单请求输出长度，而是假设解码请求平均持续时间 t_d，预测当前请求在未来时刻 t 完成 Prefill 时的全池解码负载（当前解码数 + t 前将完工的在途 Prefill 数 − 超过 t_d 的将结束解码数），折算预期 TBT 与阈值 l_tbt 比对，超限则直接在入口返回 HTTP 429。",
        "实验集群包含 8 台 Prefill 实例 + 8 台 Decode 实例（另有 20 节点振荡观测与千卡级 NVIDIA A800/H800 生产部署，日处理超 1,000 亿 Token）；基准模型架构对标 LLaMA2-70B 级；回放 23,000 条真实 Kimi 长上下文请求轨迹（并以 2× 速率重放构造持续过载），对比随机路由、负载均衡路由、无早期拒绝及朴素早期拒绝。",
        "过载压测中，总拒绝请求数由基线 4,183 条 → 朴素早期拒绝 3,771 条 → 预测式早期拒绝 3,589 条，成功抹平反相振荡；实测长上下文有效请求容量提升 59%–498%（特定模拟场景最高 +525%），生产集群上 A800 与 H800 有效承载量分别提升 115% 与 107%。",
    ),
    *paper_deep_dive(
        "7.2.4 PipeANN / OdinANN（OSDI '25 / '26）与 ConStore（arXiv:2610.21676，Zhuang et al.，2026）[20]",
        "针对大模型 RAG 磁盘向量检索，现有研究多只优化小 K（K = 10）向量图搜索（如 PipeANN 将 DiskANN 束搜索流水线化、OdinANN 稳控动态更新尾时延），但工业级 RAG/重排链路需召回 K = 100–3,000 篇候选文档。ConStore 剖面分析发现：大 K 下两阶段时延 T_total = T_ANN(K) + T_fetch(K) 均随 K 近似线性增长，紧随其后的正文随机读 T_fetch(K) 已追平甚至超过向量检索本身，且文档按插入序存储导致共检索正文散落全盘、无法合并 I/O。",
        "双正交优化引擎：（a）投机式内联内容预取（SICP）——将 DiskANN 图跳步与 SPANN 倒排簇扫描统一抽象为渐进式候选队列演化，通过零侵入只读回调在搜索过程中定期广播候选快照，后台工作线程检测头部候选稳定性并在有界 I/O 预算内提前并发预取其正文，完全重叠检索与正文读且 100% 保持最终 Top-K 精确一致；（b）共检索感知布局与分组读取（RPAG + WASR + GCF）——基于历史查询日志将高频共检索文档聚合进连续段（CCS Segment），用仅 8B/文档的紧凑数组 doc_map 实现 O(1) 段偏移寻址（内存仅占索引 ~1%），配合组读（GCF）将多篇散读合并为页对齐批量读，并在负载漂移时按有界重写预算自适应重组（WASR）。",
        "复现平台：双路 Intel Xeon Gold 6230N（40 核）+ 251 GiB DRAM + 1.6 TB Intel NVMe SSD；RAG 语料库采用 Wikipedia DPR（2,100 万 1KB 段落，768 维向量）与三大两跳问答集（2WikiMultihopQA 12,576 题、HotpotQA 7,405 题、MuSiQue 2,417 题）；大规模扩展测试覆盖 BIGANN SIFT100M 与 SIFT1B（10 亿向量），Recall@K = 0.90/0.95/0.99，K ∈ [10, 1600]。",
        "跨多跳 QA 负载，ConStore 较最优逐文档读基线将端到端检索时延在 DiskANN 上降低 4%–48%（仅 RPAG 布局降 18%）、在 SPANN 上降最高 25%；在 SIFT100M/1B（Recall 0.90/0.95）上仅靠 SICP 重叠预取即可将 DiskANN 时延压降 40%–42%。局限性：当召回目标严苛至 Recall 0.99（如 SPANN 极度受限于搜索阶段）时，重叠收益收缩至 6%–11%。",
    ),
    h3("7.3 横向对比与研究洞察"),
    p("表 10 系统对比了大模型负载下治理 NAND 长尾时延的四类代表性学术工作：", space_below=6),
    std_table([
        ["代表论文与来源", "目标大模型负载", "识别的 NAND 长尾根因", "核心算法/公式与系统机制", "复现平台与核心量化成效"],
        ["SolidAttention\n(USENIX FAST '26)", "128K 长上下文稀疏 KV 端侧推理（8B）", "细粒度 Token 读与 SSD 块错配；K/V 分离使读粒度减半", "预拼接 W_KV 输出交错 K/V + 跨步相似性预取 + 微任务 DAG 调度", "RTX 4070 / Arc iGPU + llama.cpp；128K 提速 3.1×，KV 内存 −98%"],
        ["Janus\n(arXiv 2026)", "多轮 Agentic（SWE-Bench）+ 稀疏 KV（284B–1.6T）", "稀疏索引阻塞预取（占 >30%）；并发写致读带宽暴跌 ~60%", "免训练前瞻预测（d=2/4, Recall>96%）+ 无同步 Top-(k/N) + 512MB/s 写限流", "8×H200 + 8×CD8P-R 7.68TB；关键路径 I/O <6.5%，TTFT 提速 1.57–3.69×"],
        ["Mooncake\n(USENIX FAST '25)", "云端大规模长上下文多租户 Serving", "Prefill/Decode 抢占与反相负载振荡导致 TTFT/TBT 违约", "KVCache 中心 PD 分离 + DRAM/SSD 池化 + 系统级预测早期拒绝（t_d）", "8P+8D / 千卡 A800·H800，23K Kimi 轨迹；容量 +59%–498%，拒绝降至 3,589"],
        ["PipeANN / ConStore\n(OSDI '25 / arXiv '26)", "十亿级向量 RAG + 大 K（100–3000）正文抓取", "多跳图遍历 + 大 K 散点正文读串行叠加、共检索无局部性", "图搜索流水线 + 候选队列稳定度内联预取（SICP）+ 共检索分段（RPAG）", "Xeon 6230N + 1.6TB NVMe，DPR 21M / SIFT1B；时延降 25%–48%"],
    ]),
    callout(
        "第 7 节研究洞察（“算法稀疏性 ≠ 物理低时延”定律）：",
        "大模型算法层引入稀疏注意力或向量剪枝后，逻辑读量虽骤降 80%–95%，但访存模式从大块顺序退化为 512B–4KB 零散随机读；在主流 16KB 页 3D TLC SSD 上，若再叠加并发 KV 写入，读写互扰（−60% 读带宽）会瞬间抹平稀疏算法红利。学术界在软件侧正沿着“合并布局 → 跨步/前瞻预测预取 → 阶段写限流隔离”演进，而这与第 3 节硬件侧 Kioxia XL-FLASH Gen 3 引入 16-Plane 与 512B 原生细粒度读优化形成完美双向奔赴。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 8: LLM-on-NAND (II) Bandwidth & Amplification =================
    h2("8. 大模型负载下的 NAND 学术研究（二）：读写带宽瓶颈与 I/O 放大治理"),
    h3("8.1 问题机理：外部总线墙、16KB 读放大与训练/推理写流量洪峰"),
    p(
        "大语言模型自回归解码（Decode）阶段的算术强度极低（INT8 单 Batch 仅约 2 FLOPs/Byte），是典型的带宽受限（Memory-Bandwidth-Bound）负载。然而，单块 PCIe 5.0 NVMe SSD 的外部总线带宽（14.8 GB/s）与 GPU HBM3E/HBM4（3–8 TB/s）之间存在 200–500 倍的悬殊落差。更致命的是，NAND 闪存的物理访问约束会诱发严重的 I/O 放大：（1）读放大（Read Amplification）——按激活神经元、MoE 专家或稀疏注意力头读取权重/KV 时，哪怕仅需几百字节，普通 TLC NAND 也必须按 16KB 物理页整页激活感应并经总线传出 4KB–16KB；（2）写带宽与元数据放大——大模型训练期高频全量 Checkpoint（TB 级突发写）与推理期未压缩 KV 落盘，叠加小块张量逐一序列化，极易把存储链路与 SSD 写入带宽彻底打穿。",
        space_below=6,
    ),
    h3("8.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        "8.2.1 LLM in a Flash（ACL '24，Alizadeh et al.，Apple）[21]",
        "建立闪存驻留 LLM 推理的硬件代价模型：单 Token 推理时延由闪存读取时间 T_flash = Bytes_read / BW(chunk_size, threads) 与 DRAM 拷贝/计算时间共同决定。由于闪存随机读带宽随单次连续读块（Chunk Size）增大和多线程并发呈非线性飙升，论文明确了双目标优化：最小化读取字节数 Bytes_read + 最大化单次连续读块大小 chunk_size。利用 FFN 极高激活稀疏性（OPT-6.7B 达 97%，ReLU 微调后的 Falcon-7B 达 95%），可将读盘量压降一个数量级。",
        "三项核心机制：（a）低秩激活预测器（Low-Rank Predictor）——前 28 层用秩 r = 128（Falcon r = 256）、最后 4 层用高秩 r = 1024（r = 1152）在线预测激活神经元（OPT 仅 5% 漏报 / 7% 误报）；（b）滑窗复用（Windowing）——在 DRAM 维护最近 w 个 Token 激活的神经元滑窗，直接复用重叠神经元削减重复读盘；（c）行列捆绑（Row-Column Bundling）+ 零碎片 DRAM 管理——将同一神经元对应的上投影列与下投影行物理捆绑存储，直接将单次闪存读块翻倍（2× chunk size）；淘汰旧神经元时将末尾元素覆写到待删槽位、新权重顺序追加至尾部，消除整块 DRAM 搬移。",
        "在 Apple M1 Max（CPU / Metal GPU 后端）与 NVIDIA GPU 平台上评测 FP16 OPT-6.7B 与 ReLU-Falcon-7B，严格限定可用 DRAM 仅为模型体积的 ~50%（即运行超 DRAM 容量 2× 的模型），基线对比朴素按需加载与系统虚拟内存换页。",
        "在 2× 超内存条件下，相比朴素闪存加载在 CPU 后端提速 4×、Apple Metal 提速 7×、NVIDIA GPU 提速 20×。局限性：在带宽更低且不支持硬件稀疏加速的移动端 UFS 闪存上，未区分冷热神经元导致热点神经元跨捆绑包重复加载，I/O 占比仍高达 76.7%（为 PowerInfer-2 所揭示）。",
    ),
    *paper_deep_dive(
        "8.2.2 PowerInfer-2（SOSP '24 / arXiv:2406.06282，Xue et al.，上海交大 IPADS）[22]",
        "针对智能手机 LPDDR 与 UFS 4.0 闪存带宽受限及 NPU 缺乏稀疏算力的困境，论文用 Z3 求解器建立端侧异构代价模型，分解解码时延为 T_comp（Attention + Predictor + FFN 除以所选 CPU 核 FLOPS）、T_IO（(激活率 × 缓存未命中率 × 权重体积) / UFS 带宽）与 T_mem（激活权重 / 内存带宽），求解最优 CPU/NPU 核分配、线程数与热神经元缓存配额。",
        "四大闪存感知创新：（a）神经元簇（Neuron Cluster）抽象与 5 级跨矩阵流水线——打破矩阵间屏障，将每个簇拆分为 Pred → GIO（读 Gate）→ GC（算 Gate）→ UDIO（读 Up/Down）→ UDC（算 Up/Down）五阶段，用多计算线程 + 独立 I/O 线程消除等待气泡；（b）量化两阶段 4KB+4KB 读盘——对 INT4 模型（单神经元 Gate+Up+Down 含缩放因子占 7.5KB，对齐至 8KB），实测 UFS 两次 4KB 随机读有效带宽高于单次 8KB，且结合 80% 共激活特征，先读 4KB Gate，仅当输出非零时再读 4KB Up/Down，节省 20% 无效读；（c）Prefill 顺序整层预取——利用大 Batch 下激活率逼近 99.99% 的特性，切换至快 3× 的 UFS 顺序 I/O 整层预加载并与 NPU 密集计算完全重叠。",
        "在 PowerInfer 上新增 12K 行代码实现；真机评测采用 OnePlus 12（骁龙 8 Gen 3 + 24 GB DRAM + UFS 4.0）与 OnePlus Ace 2（16 GB DRAM）；模型覆盖 Bamboo-7B、Qwen2-7B、LLaMA-13B 及 TurboSparse-Mixtral-47B（47B 总参 / ~3B 激活），限定 DRAM 仅放 50%（Ace 2 放 25%）FFN 权重，并在 7–19 GB 内存梯度下压测，对比 llama.cpp、MLC-LLM 与 LLMFlash。",
        "OnePlus 12 上较 LLMFlash 平均提速 3.84×（最高 4.63×，Prefill 最高 22.47×）、较 llama.cpp 平均提速 24.6×（最高 27.8×），关键路径 I/O 占比从 LLMFlash 的 76.7% 压降至 13.7%；首次在手机端以 11.68 tokens/s 运行 47B 模型（即便仅剩 7 GB 可用内存仍达 2.13 tokens/s）。消融显示 47B 模型平均缓存未命中率仅 3.5%，但 P99 未命中率飙升至 18.9%，导致 P99 解码时延较均值慢 40.9%。",
    ),
    *paper_deep_dive(
        "8.2.3 InstInfer（arXiv:2409.04992 / HPCA，Pan et al.，北大 & 华为云 & 华科）[23]",
        "建立离线长上下文 KV 容量与 Roofline 模型：FP16 下 KV 体积为 4·b·s·p（权重仅 2·p），OPT-13B 在 b = 128、s = 2K 时权重 24 GB 而 KV 高达 200 GB（FlexGen 卸载后 KV 访问占解码总耗时 98.94%）。对比 NVIDIA A6000 与 Zynq7045 FPGA CSD 的 Roofline 表明：仅解码期 Attention（Logit + Attend）算术强度极低且强依赖 KV 扫描，最适合卸载至 CSD 消化其数十 GB/s 的盘内闪存聚合带宽，同时使 PCIe 跨总线搬运量骤减 s/2 倍（降幅达 94.0%）。",
        "（a）算法 1（SparF 闪存感知稀疏 Attention）——① 选当前查询绝对值最大的 Top-r 隐维度 i = argtopk(|q|, r)；② 双步加载 K^⊤_{[:, i]}（先按组大小 m 整页加载非全零页，再由 NFC 硬件滤波器剔除弱元素）；③ 用归一化近似得分 ŝ = softmax(q_{[i]}·K^⊤_{[:, i]} / √(d_h·‖q_{[i]}‖₁/‖q‖₁)) 选出 Top-k 关键 Token j 并记权和 α = sum(ŝ_{[j]})；④ 双步加载 K_{[j,:]}、V_{[j,:]} 并输出 out = α·s·V_{[j,:]} + (1−α)·v̄（平均 V 补偿被丢弃 Token）；（b）双索引 KV-FTL——鉴于 FP16 单头 128 维仅 256B（直接随机读在 4KB 页上劣化 16×），牺牲廉价闪存空间双份存储 K：Token 索引按 16 个连续 Token 拼 4KB 页跨通道条带化，隐维度索引按 2–8 维拼 1 页（覆盖 256–1K Token）；写入时将多头新 KV 聚合为整块大写入消除 WAF；（c）无文件系统 P2PDMA——GPU 与 InstCSD 通过 PCIe P2P 逐层流水线直传 KV，多 CSD 按注意力头（如 40 Heads）无依赖线性扩展。",
        "真机原型基于 Daisyplus OpenSSD（Xilinx ZU17EG UltraScale+ FPGA @ 285 MHz + 4 核 ARM + 2 GB DRAM，PCIe Gen3×4）+ FlexGen 软件栈；为对齐现代多通道盘，用真机微基准校准 NVMeVirt 虚拟化平台至低成本 Xilinx Zynq7045（8 通道 × 1.4 GB/s = 11.2 GB/s 内部带宽，对标 Samsung 980 Pro），主机配 NVIDIA A6000（48 GB），评测 OPT-13B（b = 32/64/128，s = 1K–4K）对比 DeepSpeed-MII 与 FlexGen。",
        "单 GPU + InstCSD 相比 FlexGen SSD 卸载在长序列推理中实现最高 11.1× 吞吐提升，双步加载在首步保留 ~50% 稀疏度、经 NFC 滤波达完整稀疏度。局限性：双份存 K 带来 1.5× KV 空间开销，且 CSD 算力仍较 GPU 弱 2–3 个数量级，仅适用于解码期 Attention 而无法接管 Prefill。",
    ),
    *paper_deep_dive(
        "8.2.4 Cambricon-LLM（MICRO '24，Yu et al.）[24] 与 Smart-Infinity（HPCA '24，Jang et al.）[25]",
        "Cambricon-LLM 针对端侧单 Batch 解码（INT8 下算术强度仅 AI = 2），对比“控制器内计算”（绕开 PCIe 但仍受单通道带宽约束）与“Die 内计算”（直吃多 Die/Plane 并行带宽但逻辑面积极度受限且绕开外部 ECC）。Smart-Infinity 则瞄准 ZeRO-Infinity 类 SSD 卸载大模型训练：每次迭代需经共享 PCIe 总线双向搬运 6M 优化器状态（FP32 参数/动量/方差）与 2M 梯度，成为多盘扩展死穴。",
        "Cambricon-LLM 采用 NPU + 专用 3D NAND Chiplet 混合封装：提出两步硬件感知分块（Hardware-Aware Tiling）——先对齐闪存页大小、通道数与芯片数确定最优 GeMV 分块形态，再利用闪存执行片内读-算的通道空闲窗口将部分权重搬至 NPU 并行算完（NPU 配 700 MB LPDDR5X 专存 KV），并嵌入轻量片上 ECC 护航推理精度。Smart-Infinity 在商用多块 Samsung SmartSSD 上构建两级机制：① SmartUpdate 将模型参数展平均匀分片至各 CSD，利用盘内独立私有 PCIe Switch 实现 SSD ↔ FPGA P2P 原地 Adam 更新，总聚合带宽随 CSD 数线性扩张；② SmartComp 由 GPU 按幅值排序筛选高幅值稀疏梯度（索引 + 值），经共享 PCIe 写入 CSD 后由轻量 FPGA 按索引散射解压，消除多盘写通道拥塞。",
        "Cambricon-LLM 基于 SSDsim + SmoothQuant INT8 评测 OPT 与 LLaMA2（6.7B–70B），精度在 HellaSwag/ARC/WinoGrande 验证，对比服务器 FlexGen-DRAM/SSD 与骁龙 8 Gen 2 上 MLC-LLM。Smart-Infinity 在真实多块商用 Samsung SmartSSD 服务器上无缝集成 PyTorch（开源代码 AIS-SNU/smart-infinity），评测混合精度大模型训练对比 ZeRO-Infinity。",
        "Cambricon-LLM 实现 70B 端侧推理 3.44 tokens/s、7B 达 36.34 tokens/s（较现有闪存卸载方案快 22–45×）。Smart-Infinity 在真实硬件上实现混合精度 LLM 训练最高 2.11× 端到端加速，且对模型层数/头数完全架构无关。",
    ),
    *paper_deep_dive(
        "8.2.5 FlashAccel / HBF（arXiv:2607.10186，Wang et al.，中科院计算所）[26]、LoomKV（arXiv:2611.32954，Zhu et al.）[27] 与 AITurbo（FAST '26）[27]",
        "三项 2026 前沿研究分别从封装级高带宽闪存、无损位级压缩与云存储 API 攻克带宽与放大壁垒：（1）FlashAccel 揭示 HBF 落地的三大障碍：读延迟 tR = 4 µs 较 HBM（100 ns）高 40×；欲匹配 H200 的 4.8 TB/s 带宽需 4,916 个 Plane 并发（超页 Hyper Page ≈ 19 MB），但随机 KV 放置构成“球入箱（Balls-into-Bins）”问题，100 GB KV 分布在 4,916 Plane 上使最大 Plane 负载超均值 52%，直接白白损失 52% 有效带宽；（2）LoomKV 剖析 BF16 KV 比特熵分布：高字节（符号位 + 7 位指数）的 Top-7 高频值占 94%、Top-14 占 99.81%，而低字节几乎不可压缩（Top-14 仅 8.21%）。",
        "（a）FlashAccel 软硬协同：基于 XL-FLASH 构建 8-Die × 96-Plane SLC HBF 栈（单 Die 192 Gb、tR = 4 µs、tPROG = 75 µs、单栈 768 GB/s 与 192 GB 容量），每栈配置 SRAM ≥ 2 × Peak_BW × tR（每 Plane 32 KB + Base Die 8 MB = 32 MB）支撑双缓冲 SramPrefetch 隐藏 4 µs 延迟；静态权重按执行序轮转跨 Plane 映射（NandMmap，降最大负载 33%）；动态 KV 采用 256 KB 块 + 超页 GroupWrite + 选择性卸载超载 Plane 至 HBM（GroupArrange，零额外 HBF 写磨损），并利用 Append-Only 特性彻底取消传统 FTL；（b）LoomKV：基于按头校准的两级 3-bit 高字节无损编码，将 BF16 KV 压缩至 70.9%（FP8 压至 85.4%–87.3%），Tier 模式通过 TileStream 直接解压回散落 GPU 页（带宽高达 1,182 GB/s，远超 nvCOMP ANS 的 182 GB/s 与 SplitZip 的 671 GB/s）并把长度回读移出关键路径，Pool 模式用 FragPack + 融合解码 Attention 内核直接原位读压；（c）AITurbo（FAST '26）：面向云端 AI Checkpoint 读写与 KV 加载提出分组 I/O API 与透明聚合层。",
        "FlashAccel 基于扩展 LLMCompass + ScaleSim，对标 8× NVIDIA H200（6 栈 HBM3e，141 GB，4.8 TB/s）构建 CSI（6 HBF + 6 减层 HBM）与 CLI（5 HBF + 1 HBM）架构，评测 Qwen3-235B/480B、LLaMA3.1-405B、DeepSeek-V3-671B（LongProc 8.1K/2.5K 与 Agentic 15K/6K，50ms/100ms SLO）。LoomKV 在未修改的 vLLM + LMCache 上评测 Qwen3-8B/32B/30B-A3B、Qwen2.5-72B、Llama-3-8B 及 AgentX / AI IDE 轨迹。",
        "FlashAccel（6 栈 HBF）在 100 ms SLO 下实现单 GPU 吞吐均值提升 2.54×（8×CSI 在 50/100ms 下均达 2.15×，且 8 卡 HBF 吞吐反超 16 卡 RDMA 互连 HBM 节点）、能效提升 1.93×；LoomKV 使 880 GB 外部 DRAM+SSD 达成 1,231 GB 原始容量吞吐，在 LMCache LRU 悬崖处提供 2.7–3.6× Goodput 与 1.9–3.1× TTFT 降低（且 Tier 模式输出比特级完全无损，富裕容量下开销 ≤ 2.2%）。",
    ),
    h3("8.3 横向对比与研究洞察"),
    p("表 11 总结了大模型负载下突破 NAND 读写带宽墙与治理 I/O 放大的代表性研究路线：", space_below=6),
    std_table([
        ["代表论文与来源", "攻克的放大/带宽瓶颈", "核心公式 / 算法机制", "复现硬件与模型配置", "核心量化成效"],
        ["LLM in a Flash\n(Apple · ACL '24)", "权重随机小读放大、外部带宽受限", "闪存代价模型 + 低秩预测（r=128/1024）+ Windowing + 行列捆绑 2× 读块", "M1 Max (CPU/Metal) & GPU；OPT-6.7B / Falcon-7B @ 50% DRAM", "2× 超内存下 CPU 4×、Metal 7×、NVIDIA GPU 20× 提速"],
        ["PowerInfer-2\n(SOSP '24 / arXiv)", "移动 UFS 细粒度读放大、NPU 无稀疏算力", "Z3 代价规划 + 5 级神经元簇流水线 + 4KB+4KB 两步读 + Prefill 顺序预取", "OnePlus 12 (24GB) / Ace 2；Mixtral-47B / Qwen2-7B @ 50% 卸载", "47B 达 11.68 tok/s；I/O 占比 76.7%→13.7%；快 LLMFlash 3.84×"],
        ["InstInfer\n(arXiv '24 / HPCA)", "解码 Attention KV 扫描打爆 PCIe（占 98.9%）", "SparF 算法（Top-r 隐维 + Top-k Token）+ 双索引 KV-FTL + P2PDMA", "Daisyplus OpenSSD + NVMeVirt (Zynq7045 8ch) + A6000；OPT-13B", "PCIe 搬运降 94.0%（s/2），较 FlexGen 吞吐最高提升 11.1×"],
        ["Cambricon-LLM / Smart-Infinity\n(MICRO '24 / HPCA '24)", "端侧单 Batch AI=2 带宽墙；训练 6M+2M 跨 PCIe 墙", "两步硬件分块 + 片上 ECC；SmartUpdate 盘内 Adam + SmartComp 梯度压缩", "SSDsim（OPT/LLaMA2 70B）；真实多块 SmartSSD + PyTorch", "70B 端侧 3.44 tok/s（22–45×）；混合精度训练真实提速 2.11×"],
        ["FlashAccel / LoomKV / AITurbo\n(FAST '26 / arXiv '26)", "HBF Plane 倾斜（−52%）；BF16 KV 体积；云 Checkpoint 放大", "96-Plane HBF + 2×BW×tR SRAM 预取 + GroupArrange；BF16 高字节 3-bit 无损码", "LLMCompass 8×H200 (235B–671B)；vLLM+LMCache AgentX", "FlashAccel 吞吐 2.54×/能效 1.93×；LoomKV 1,182 GB/s 解压、Goodput 2.7–3.6×"],
    ]),
    callout(
        "第 8 节研究洞察（从“软件拼块凑整”迈向“算存融合与 TSV 扩宽”）：",
        "学术界治理大模型 NAND 带宽瓶颈已清晰分化为两代范式：第一代（LLM in a Flash、PowerInfer-2、LoomKV）在不改硬件的前提下，通过物理布局重组、4KB+4KB 两步读与 BF16 高字节无损压缩消除读/写放大，把 PCIe/UFS 接口利用率推向物理上限；第二代（InstInfer、Cambricon-LLM、Smart-Infinity、FlashAccel/HBF）则正视“接口永远慢于阵列内部”的剪刀差（呼应第 1.2 节），要么把 Attention/Adam 下沉到 SSD/NAND 芯片内部，要么通过 HBF 的 96-Plane + TSV 垂直堆叠与超页均衡算法直接重构 GPU 显存扩展层。",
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
    h3("9.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        "9.2.1 Gandalf —— Flash Shall Not Die!（arXiv:2610.30791，Irawan, Du, Gunawi, Jiang et al.，芝加哥大学 & Samsung，2026 年 10 月）[28]",
        "首次在生产轨迹上量化“KV 卸载杀盘”数学边界：SSD 寿命服从式 (1) T_SSD = E_TBW / (WAF × E_workload)（其中 E_TBW = C × D × 365 × Y），对比 HDD 读写同计寿命 T_HDD = E_HDD / [(1 + h)·W_host] 证明当 KV 复用次数 h ≥ 3× 时同 TCO 预算下 SSD 优于 HDD。但对 Claude Code 生产轨迹（Qwen3.5-27B 日写 81–98 TB，Kimi-K3 日写 199–240 TB，峰值活跃集 8.6 TB）实测表明：常规 1 DWPD 盘寿命仅剩 0.2–0.4 年（1TB 盘需 34–579 DWPD！）。关键洞察来自混合注意力架构的复用异构性：全注意力（Full-Attention）KV 在后续 N 轮被反复复用，而线性注意力（Linear State，单态体积相当于 2K–16K Token 全注意 KV）或滑动窗口状态仅在紧邻下一轮被复用 1 次即被覆盖。设 s 个会话的理论延寿倍率为式 (3)：I_type-aware = [s(F + L) − C] / [s(F + p·L)]（p ∈ [0,1] 为溢出至 SSD 的线性状态比例）。",
        "从离线 Oracle 推导在线容量感知准入算法：（a）离线 Oracle 目标（式 4–5）——最大化净收益 max C_r(H − H_left) − C_w·W ⇔ max (H − H_left) − λ·W（λ = C_w/C_r 为每字节写磨损与 GPU 重算成本比值），仅当新对象未来命中收益超过写成本与被驱逐项替换损失（H_i − λ·s_i > H_left）时写入 SSD；（b）在线门控准入（式 6–8）——所有新 KV 先入零磨损 DRAM；DRAM 满时比较丢弃代价与迁移至 SSD 代价：drop_cost_j / move_cost_j > α 则写 SSD 否则直接丢弃。其中单字节·单请求归一化丢弃代价 h_d = (H_d · v_d · C_r) / (s_d · a_d)（H_d 由空闲等待 a_d 的历史回访率估计，线性态直接标定为 0 或 1），迁移代价 move_cost → (t_L · C_w)/a_j + min_{e∈E_j} h_e（t_L 为锚定目标年限 T_target 的动态写预算调节乘子）；（c）O(1) 惰性最小堆优化——仅允许前缀树叶节点被丢弃、仅根节点侧 DRAM 对象可迁 SSD，按线性/全注意大小类分桶维护惰性最小堆，单次决策只需查堆顶。",
        "复现链路：先在 vLLM + LMCache（RawBlock 模式）回放 Claude Code 轨迹并用 eBPF 录制块层 I/O，在 FEMU 仿真器（1 TB @ 0.3 DWPD 5 年配置）验证真实盘磨损寿命，再校准轨迹仿真器展开大规模扫参（主实验 100 GB DRAM + 1 TB/4 TB @ 1 DWPD 5 年 SSD，WAF 保守取 1）。模型以 Kimi-K3（72% 线性注意层）与 Qwen3.5-27B 为主；三大真实轨迹：阿里云百炼 Qwen Trace A（46.4% 多轮）、Claude Code WEKA SemiAnalysis 轨迹、AIPerf（40 万请求 × 100 轮）；全面对比 6 大基线（LRU、Marconi、Workload-Aware、MeritKV、HotPrefix、LRU-K）。",
        "跨全部轨迹与容量梯度，Gandalf 在几乎零命中率损失前提下将 SSD 寿命平均延长 7.3×，且可无缝推广至 HBF 架构。局限性：仿真假设 WAF = 1（未建模内部 GC 波动，实际生产下降低主机写量还会连带降低 WAF，使真实延寿收益进一步放大）；对纯稠密全注意力模型（无线性层），语义分流红利收窄。",
    ),
    *paper_deep_dive(
        "9.2.2 HiFC（2025/2026）[29] 与 KiF（IEEE CAL '26）[30]",
        "两项工作从云端与端侧分别直击 KV 写入磨损的物理层根源：HiFC 在持续长上下文服务中实测 KV 写入量高达 1.98 TiB/天，而同级 1 TB 常规 TLC SSD 额定耐久仅 750 TBW（约 1 年即告报废）；KiF 进一步在 RTX 3050（8 GB 显存 + 8 GB DRAM + 512 GB SSD）FlexGen 环境下剖面分析 OPT-6.7B，发现 Batch 从 1 增至 20 时 KV I/O 占比从 15% 暴涨至 85%，且每生成 1K Token 会触发多达 32K 次细粒度写追加，在 16KB NAND 物理页粒度下引发灾难性写放大与读干扰。",
        "HiFC 提出绕过主机 DRAM 的 GPU-Direct Storage（GDS）块级直换架构，与 vLLM 块分配器无缝集成，核心耐久策略是将全部高频 KV 交换流量严格隔离在盘内划定的 200 GiB 高耐久 pSLC 分区（总耐久达 6,000 TiB TBW，较 TLC 提升 8×），避免高频随机写污染主 TLC 区。KiF 则提出面向动态 KV 的存内处理（IFP）方案：用可靠 pSLC 写管理吸收动态 KV 追加，并在芯片内集成页对齐专用 GEMV_logit 与 GEMV_attend 加速器解决 V 矩阵访问错配（同时将高开销非线性 Softmax 保留在主机端）。",
        "HiFC 集成于 vLLM 配合支持 GDS 与 pSLC 隔离区的企业级快盘，评估 3 年 TCO 与长上下文扩展吞吐；KiF 在边缘端配置下评估 OPT-2.7B/6.7B 低 Batch 推理对比 FlexGen SSD 卸载。",
        "HiFC 实现 3 年总体拥有成本（TCO）降低最高 4.5×，确保多年耐久运行；KiF 较传统 SSD 卸载实现最高 4.1× 吞吐提升。局限性：HiFC 的多 GPU 横向扩展尚未充分验证；KiF 在 GQA/MLA 压缩 KV 体积后相对优势有所收窄，但只要 KV 访问位于关键路径仍具显著收益。",
    ),
    *paper_deep_dive(
        "9.2.3 KVNAND（arXiv:2512.03608）[31] 与 LLM Inference in a Flash!（arXiv:2609.16161，Zhao, Gholami, Keutzer et al.，UC Berkeley，2026）[32]",
        "KVNAND 建立无 DRAM 端侧 3D NAND 存内推理的寿命模型：65B 模型以 3 tokens/s 持续解码 5 年将累计产生 143 TB KV 写入，且写入量随吞吐线性膨胀。UC Berkeley 论文则提出颠覆性思路——不靠闪存硬扛动态写，而是用“闪存常驻静态过完备字典 D ∈ ℝ^{m×n} + 极轻量稀疏系数 γ（‖γ‖₀ ≤ K）”将写密集 KV 转化为读密集查表！同时构建包含计算时间 t_comp = N_op/P、传输时间 t_xfer = t_ℓ + t_o + Bytes/B 及并行重叠 overlap(t_1, t_2) = max(t_1, t_2) + (1−ρ)·min(t_1, t_2)（式 2–4，CIM-SSD 取 ρ = 0.9）的完整解析能耗与时延模型。",
        "两大算法支柱：（a）全整数无浮点推理流水线——采用 SmoothQuant + 组大小 g = 128 的 W8A8 量化，对 Softmax、RMSNorm、IntSiLU 用二阶整数多项式与牛顿-拉夫逊整数开方替代浮点；关键消融发现直接用组量化跑整数非线性会因动态范围过大溢出 NaN，必须对 Softmax/RMSNorm 输入实施 Token 级 INT16 重定量化与移位防溢出；（b）算法 1（无最小二乘投影稀疏编码）+ 查询感知分层稀疏（式 1）——摒弃高算力开销的 OMP，仅靠线性投影 c = D^⊤ r、选最大相关原子 j★ = argmax_{j∉I} |c_j| 并更新残差 r ← r − c_{j★}·d_{j★} 迭代 K 步，完美适配 Flash CIM；每当本地全精度滑窗（W = 128 Token）满时批量压缩最旧 U = 32 Token；注意力阶段不物化完整 KV，直接在字典域算 Q·D_K^⊤，先用 K_low = 3 粗算代理得分 Score(i) = Q · (∑_{j=1}^{K_low} γ_{i,j}·d_{idx_{i,j}})，仅对 Top-10% 关键 Token 精化至 K_high = 16。",
        "评测模型：Llama-3.1-8B（GQA: L=32, H_Q=32, H_KV=8, d=128）与 Qwen-2.5-7B；在 Pile 验证集校准并训练每层独立的 M = 32,768 原子 INT8 字典；精度评测采用 WikiText-2 困惑度与 LongBench 全部 6 大长上下文任务；系统级建模对比 DDR5 NPU（B1/B2）与 PCIe Gen4×4（8 GB/s）/ 16 GB/s 内总线 CIM-SSD（S1 系数放片上 SRAM，S2 系数放 DRAM），上下文跨度 1K–256K。",
        "全整数流水线 WikiText-2 困惑度仅 7.5803（对比 FP16 7.5454，仅差 0.0349）；稀疏字典 + 分层稀疏将动态 KV 写/读流量压降 15×，在 Llama-3.1-8B（43.65 vs 44.07）与 Qwen-2.5-7B（44.23 vs 44.44）上保留 99% LongBench 精度；S2 配置下短上下文（1K）实现 3.1× 时延 / 2.7× 能效优化，长上下文（256K）达 4.4× 时延 / 6.8× 能效优化。",
    ),
    *paper_deep_dive(
        "9.2.4 商用 NVMe FDP 实盘表征（arXiv:2610.02676，Lan et al.，Penn State & Samsung，2026）与短保持期协同 [12]",
        "针对商用 NVMe FDP（Flexible Data Placement）消除设备内写放大（Device WAF）的真实边界，论文系统量化了多流并发、RUH 共享比例、冷热预填充比（Prefill Ratio 50%–99%）与 Zipf 偏斜度（skew = 1.4）下的物理 WAF 与 QoS 退化曲线。",
        "（a）零侵入文件系统提示映射——在 RocksDB 仅改动 13 行代码，将 WAL、L0–L3、L4、≥L5 分别映射至 SHORT / MEDIUM / LONG / EXTREME 四档生命周期写提示（对应不同 Reclaim Unit Handle, RUH），跨 XFS/EXT4/Btrfs/F2FS 通用；（b）旁路文件系统路径（TorFS）——用 4K 行 C++ 基于 xNVMe 与 Linux io_uring_cmd 直传 Placement ID（PID），绕开 VFS/块层进一步榨干尾时延；（c）六条工程放置准则——按失效率分组而非按文件盲分、将热随机写隔离在独立 RUH 以独享盘内 OP 空间、并结合短生命周期数据松弛保持期（Relaxed Retention）进一步释放 10–50× 物理 P/E 潜力。",
        "实盘测试采用 3 块商用企业级 Samsung PM9D3a FDP NVMe SSD（容量覆盖 2 TB–8 TB，主文详报 3.84 TB），逐项对比开启 FDP 与关闭 FDP（Conv 基线）；每轮 FIO 微基准连续运行 8 小时（8 路并发顺序 8S、不均匀分区 2%–23% 步进 3%、4S4R、8R 全随机），并通过厂商特定 NVMe/OCP 日志页读取精确物理 WAF；端到端评测涵盖 RocksDB（YCSB-A/E、db_bench）与 MySQL。",
        "不均匀 8S 并发写下，FDP 将物理 WAF 从 ~3.0 压至 ~1.0，平均写时延降 70%（42 ms vs 145 ms）、P99–P99.99 尾时延降 77%、IOPS 提升 3.3×；4S4R 混合下 WAF 从 3.49 降至 1.59（−54%）；90% 冷数据预填下 FDP 维持 WAF ≈ 1.0（对比 Conv 1.81，降 44%）。边界条件：当 8 路全为均匀随机写（8R）且超出盘内 OP 吸收上限时，FDP 优势收敛至 ~9%（WAF 3.60 vs 3.95）。",
    ),
    h3("9.3 横向对比与研究洞察"),
    p("表 12 系统对比了治理大模型 NAND 写寿命耗竭的四条代表性学术技术路线：", space_below=6),
    std_table([
        ["代表论文与来源", "揭示的写入磨损痛点", "核心公式 / 算法机制", "复现平台与测试轨迹", "核心量化成效"],
        ["Gandalf\n(arXiv Oct 2026)", "Claude Code 日写 81–240 TB KV，1 DWPD 盘寿命仅 0.2–0.4 年", "I_type-aware 式 (3) + 在线门控 h_d / move_cost > α + 惰性最小堆", "vLLM+LMCache+FEMU；Kimi-K3 (72% 线性)；Claude/Bailian/AIPerf", "SSD 寿命平均延长 7.3×，缓存命中率几乎零损失"],
        ["HiFC / KiF\n(2025 / IEEE CAL '26)", "持续长上下文日写 1.98 TiB；1K Token 触发 32K 碎片小写", "GDS 直换隔离至 200 GiB pSLC（6,000 TiB TBW）；片内 pSLC + GEMV", "vLLM + GDS 企业盘；RTX 3050 + FlexGen (OPT-6.7B)", "3 年 TCO 降最高 4.5×；KiF 吞吐较 SSD 卸载提升 4.1×"],
        ["KVNAND / Dict-KV\n(arXiv '25 / '26)", "65B @ 3 tok/s 5 年写 143 TB；CIM 缺浮点与低写耐久", "W8A8+INT16 全整数 + 无最小二乘投影稀疏编码（M=32768）+ 分层 K=3→16", "Llama-3.1-8B / Qwen-2.5-7B；WikiText-2 & LongBench；1K–256K 建模", "动态 KV 流量降 15×（保 99% 精度）；256K 时延降 4.4×、能效 6.8×"],
        ["NVMe FDP 实测\n(PSU/Samsung '26)", "高利用率多流混写致 GC 写放大与尾时延恶化", "RUH 按失效率隔离（13 行 RocksDB 改动 + TorFS io_uring_cmd）+ 松弛保持期", "3× Samsung PM9D3a FDP（3.84TB）；8h FIO + RocksDB/MySQL", "90% 预填 WAF→~1.0（−44%）；不均匀流 P99.99 −77%、IOPS 3.3×"],
    ]),
    callout(
        "第 9 节研究洞察（大模型写寿命治理的四道防线）：",
        "公式“实际磨损 = 主机写入量 × 设备 WAF ÷ 物理 P/E”精准刻画了学术界的四道防线：（1）注意力语义门控减主机写（Gandalf 延寿 7.3×）；（2）稀疏字典与无损压缩消源头写（Dict-KV 降 15× / LoomKV 降 ~30%）；（3）物理隔离压低 WAF（NVMe FDP 在 90% 利用率下压至 WAF≈1 / HiFC pSLC 分区）；（4）高耐久介质或短保持期抬升物理 P/E（XL-FLASH 50–60 DWPD / Relaxed Retention 10–50×）。这同时警示架构师：绝对不可直接用 1 DWPD 读密集 TLC 盘（如第 11.2 节的 3.84TB 华为盘）无过滤地承接高频 KV Cache 卸载！",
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
    h3("10.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        "10.2.1 现代商用 SSD 读干扰系统级实证（ACM POMACS / SIGMETRICS '26，Park, Mutlu, Lee et al.，POSTECH & ETH Zurich）[33] 与 3D CT 治理 [34]",
        "首次系统性填补“芯片级读干扰机理 → 系统级整盘性能雪崩”的认知空白：现代高密 3D QLC 单 Block 已含高达 2,816 页，单次多阶梯感应施加的高压 VPASS（~6V）持续更久且波及更多非目标页，一旦块读次数逼近 ~400K 阈值，控制器在硬判决 ECC → Read Retry → 软判决 → Read Reclaim 阶梯间升级，带来剧烈带宽抖动与隐式内部写磨损。",
        "论文构建严格的三步预处理复现范式（规避 SLC 写缓存与热节流干扰）：① 全盘 TRIM；② 从 LBA 0 顺序写入 90% 容量（450 GB）强制数据落入真实 TLC/QLC 块；③ 静置 30 分钟等待后台 SLC 刷盘与 GC 完毕，随后仅读取中间 LBA 区间（如 200 GB 偏移处）并加装散热片将盘温严控在 40–75°C。基于实测表现将商用盘划分为两类固件策略：Type-1（激进读回收型，短时剧烈掉速但长期维持峰值）与 Type-2（延迟回收/重度依赖 Read Retry 型，导致弱字线局部区域永久性掉速）。同时给出 6 大软硬改进方向（结合 TCAD [34] 的多档低 VPASS 读压模式、快慢页热读定向迁移与前瞻平滑读回收）。",
        "实测 10 家主流厂商的 15 款现代 PCIe 4.0 M.2 NVMe SSD（500–512 GB，涵盖 96L–232L 3D TLC 与 QLC、含 DRAM 与 DRAM-less 盘）；测试机为 8 台 Intel i9-14900K + 64 GB DDR4 Linux 主机；采用 FIO libaio Direct I/O 每 100 ms 采样，连续压测 30,000 秒（极稳盘延至 1,000,000 秒），涵盖顺序读（1 MiB, QD32, 1 线程）与随机读（4 KiB, QD128, 16 线程）、读范围 64 MB–50 GB、寿命阶段 0%/50%/80% PEC。",
        "颠覆性发现：① 顺序读受读干扰冲击反而比随机读更惨烈（峰谷差均值 59.8% vs 随机读 46.5%），实测平均读带宽较峰值掉速 22.1%（最差 SSD-N 暴跌 83.8%，从 1,741 跌至 282 MB/s），SSD-A 更周期性跌至 ~1 MB/s 造成整秒级读卡死；② Type-1 盘（SSD-E/J）在纯读零用户写下，因读回收竟悄悄产生高达 516 GB 内部闪存写并消耗 1% 寿命；Type-2 盘（SSD-M）半数 32 MB 区域出现 49.05% 持续性带宽劣化；③ 论文还成功演示了“纯顺序读侧信道性能攻击”——低权限租户仅读自身 LBA 即可拖垮同盘其他应用尾时延；前瞻式读回收方案 [34] 可削减 73% 管理开销。",
    ),
    *paper_deep_dive(
        "10.2.2 NVLLM（arXiv:2604.25699v2，Hao, Shan et al.，东南大学，2026）[35]",
        "针对端侧单 Batch 交互式推理（分析 610 万轮 ShareGPT/UltraChat/OASST1 对话显示“短 Prompt、长生成”主导，70B 模型 3 tok/s 仅需 0.42 TOPS 算力却受限于内存墙），论文解耦部署：占参数 ~70%、规律流式访问的 FFN 留在晶圆键合（W2W）3D NAND 存内执行，动态不规则的 Attention 与 KV Cache 留在 DRAM+NPU。直击两大芯片级死结：① 原始 NAND 读 RBER 会显著推高 LLM 困惑度并拉低精度；② 阵列下方 CMOS 逻辑面积严格受限，无法塞入庞大同步 ECC。",
        "两大核心算法：（a）算法 1（OoO-ECDP 乱序容错点积引擎）——将权重列按段因子 d 切分并与校验位拼接 v = Concat(w_d, p_{n−d})，每条 PE 通道内置轻量检测器 Checker(v, L(n, d))；无错直接做混合精度 BF16/INT8 MAC 累加 s ← s + w_d·a；一旦检错则非阻塞记入共享计分板 B ← B ∪ {ptr}，利用双缓冲与飞权重寄存器（Fly-Weight Register）立刻旁路切换至下一健康权重段，由共享多周期纠错器异步纠正回填，实现满周期 MAC 零停顿且零精度损失；（b）算法 2（KV 感知动态调度）——随上下文增长监控 NPU 周期增量 ΔC，计算阈值 C_th = ⌊P/u⌋·C_NPU，当 ΔC > C_th 时令 k = ⌈ΔC / C_th⌉ 并更新簇级位图 B^(n) ∈ {0,1}^{1×H}，动态把部分 Q/K/V/O 投影列迁回 NAND 侧执行以维持恒定吞吐。",
        "仿真与综合链路：3D-FPIM 建模平面级 3D NAND（32/48/64 Plane，2×2 簇，16 KiB 页缓冲，单 Plane 面积 3.07 mm²，tR = 5.12 µs，内部聚合带宽达 100 GB/s，总容 128 GiB）+ Ramulator2/DRAMPower 建模 LPDDR5X + 周期精确 C++ 模拟器；NPU 与 NAND CMOS 用 Verilog 在 TSMC 28 nm 下经 Synopsys Design Compiler 综合（NPU 0.46 mm² / 240 mW @ 500 MHz；NAND CMOS 逻辑 2.69 mm² / 896 mW @ 350 MHz，解耦 ECC 较整体 ECC 省 2.0× 面积、1.3× 功耗）。评测 INT8 OPT-1.3B–30B 与 LLaMA2-7B（注入随机 RBER 位翻转），对比 A800 80GB FlexGen（GPU-DRAM/SSD）、Cambricon-LLM 与 ISCA '25 AiF。",
        "仅付出 2.7% NAND CMOS 额外面积，在非零 RBER 下维持零精度损失：较 A800 GPU-SSD 吞吐提速 16.7–37.9×（22.4–37.9× on OPT）、端到端时延降最高 28.2×；较 Cambricon-LLM（3.6 tok/s）提速 4.7×、数据搬运能耗降 5.63×；较 ISCA '25 AiF（13.1 tok/s）提速 1.3×。局限性：属架构综合与仿真验证，依赖未来 W2W 晶圆键合定制化流片。",
    ),
    *paper_deep_dive(
        "10.2.3 权重闪存原生编码与低错运算 —— WISER（DATE '21）[36]、ECC-DNN（arXiv:2602.00076）[37] 与 MCFlash（arXiv:2605.05119）[38]",
        "三项工作从器件编码与数学约束层面绕开传统重型 ECC 开销：（1）WISER 利用神经网络权重集中在零值附近的偏态分布与 MLC/TLC 非对称电压态掉电误差规律；（2）实数域 ECC-DNN（2026）打破“存储错与计算通路错分治”的传统，在权重空间直接植入实数域纠错子空间；（3）MCFlash（2026）解决商用现货 3D NAND 执行片内批量按位运算（Bulk Bitwise）时高磨损误码率飙升的难题。",
        "（a）WISER（Samsung & SKKU）：对权重位实施条件翻转（Weight-bit Inversion），把高位敏感比特映射至电荷最稳定的擦除/低态电压区间，以极简反转标志位替代冗余校验位；（b）实数域 ECC-DNN：在训练期对权重矩阵与中间输出施加结构化实数线性奇偶约束（零额外参数量增长），推理期借助低复杂度线性规划（LP）与稀疏恢复联合定位并纠正内存位翻转与算术通路错误；（c）MCFlash：完全基于商用 3D NAND 标准用户态指令，结合 MLC 多态编码与随磨损动态调优的读参考电压 V_REF，直接在芯片阵列内执行无错按位逻辑运算。",
        "WISER 在 16K P/E 磨损的 MLC NAND 上评测 8-bit/16-bit VGG-16 精度；ECC-DNN 在 256×784 权重层上开展 10 次独立随机错误注入测试（多达 210 个并发权重/通路错误）；MCFlash 在跨代际、涵盖浮栅（FG）与电荷俘获（CT）的多种商用现货（COTS）3D NAND 颗粒上开展超 10 亿次片内按位操作与 10,000 次 P/E 实测。",
        "WISER 在 16K P/E 磨损下无需重型 ECC 即大幅稳住推理精度；ECC-DNN 在单层多达 210 个并发错误下仍保持与无错基线近乎一致的测试准确率；MCFlash 在新块上达成超 10 亿次零误码片内运算，且在 10,000 次 P/E 磨损后仍将误码率压在 0.015% 以下。",
    ),
    *paper_deep_dive(
        "10.2.4 大规模推理集群的分级 SDC 校验与“丢弃重算代纠错”工程实践 [39]",
        "面向云端大规模 LLM 推理集群（如 NVIDIA CMX G3.5 分布式 KV 层与权重分发），系统将存储对象按语义严格划分为“不可再生持久化权重”与“可低成本重算的派生 KV 状态”，打破传统块存储对所有 LBA 强制同等毫秒级重型纠错的僵化假设。",
        "（a）模型权重强端到端校验——推理实例启动或热切换加载权重前，强制逐张量核验端到端校验和，彻底阻断单个 FP16/BF16 指数位静默翻转（SDC）导致的永久性模型幻觉/精度崩塌；（b）KV Cache 轻量块校验 + 快速失败重算——写入 CMX/SSD 层的每个 KV 块附带轻量每块校验和；读取时一旦发生校验不匹配，或底层 SSD 触发耗时的软判决 LDPC/RAIN 重建（结合 NVMe Read Recovery Level 快速失败模式），立即向调度层报错并由 GPU 直接丢弃重算对应 Prefix，用确定性低开销算力置换毫秒级存储长尾。",
        "适用于多节点云端推理引擎（vLLM / SGLang / Dynamo）配合支持 NVMe RRL（Read Recovery Level）与端到端数据保护（PI / Metadata Checksum）的企业级 NVMe SSD 集群。",
        "在零额外重型 ECC 硬件改动下，既杜绝了权重静默损坏风险，又把老化 SSD 的软判决读重试长尾从推理 P99.9 曲线中彻底剔除。边界条件：仅适用于重算代价低于超时违约惩罚的派生 KV 块（对超长 100K+ 上下文整块丢弃重算代价较高，需细化校验块粒度至 128–1K Token）。",
    ),
    h3("10.3 横向对比与研究洞察"),
    p("表 13 汇总了大模型负载下治理 NAND 读干扰、存内 RBER 与静默数据损坏（SDC）的代表性学术与工程方案：", space_below=6),
    std_table([
        ["代表论文与实践", "面对的可靠性威胁", "核心公式 / 容错机制", "复现平台与测试规模", "核心量化成效"],
        ["Read Disturb 实证 & 3D CT 治理\n(POMACS '26 / TCAD)", "热权重/RAG 循环读引爆读干扰、Read Retry 与读回收雪崩", "3 步去 SLC 缓存预处理 + 识别 Type-1/2 固件；低 VPASS + 前瞻读回收", "10 厂 15 款 Gen4 TLC/QLC SSD（96–232L），30,000s FIO 压测", "顺序读均值掉速 22.1%（最差 83.8%，跌至 1 MB/s）；前瞻治理降开销 73%"],
        ["NVLLM (OoO-ECDP)\n(arXiv 2026)", "W2W 3D NAND 存内 FFN 面积受限 + RBER 拉高困惑度", "算法 1 检错/纠错解耦乱序点积旁路 + 算法 2 位图动态 KV 调度", "3D-FPIM + TSMC 28nm 综合（64 Plane, 100GB/s）；INT8 OPT-30B", "仅 2.7% CMOS 面积零精度损失；加速 16.7–37.9×，能耗降 5.63×"],
        ["WISER / ECC-DNN / MCFlash\n(DATE / arXiv '26)", "高磨损状态漂移、存储/通路联合错、片内运算误码", "权重位翻转避高错态；实数域线性约束 LP 纠错；动态 VREF 片内运算", "16K P/E MLC；256×784 注入 210 错；COTS 3D FG/CT 10K P/E", "16K P/E 稳保精度；210 错零掉点；MCFlash 10K P/E 误码 <0.015%"],
        ["大规模推理分级 SDC 防护\n(云端/CMX 实践)", "权重指数位静默腐败（永久幻觉）与 KV 重试拖垮尾时延", "权重强端到端校验和；派生 KV 轻量块校验 + RRL 快速失败丢弃重算", "vLLM/SGLang + CMX G3.5 / 企业级 NVMe SSD 集群", "杜绝静默精度崩塌，同时消除毫秒级软判决重试长尾"],
    ]),
    callout(
        "第 10 节研究洞察（从“统一 10⁻¹⁸ 强纠错”迈向“大模型语义分级可靠性”）：",
        "传统块存储将每一字节视为同等不可容错的金融账本，付出巨大 LDPC 面积、Read Retry 尾时延与 Read Reclaim 写放大代价（如 POMACS '26 实测纯读竟悄悄触发 516 GB 内部写与整秒级卡死）。而大模型工作负载天然具备鲜明的语义分层：静态权重与向量图拓扑极怕高位比特静默翻转和热读干扰（需要低读压/前瞻读回收、端到端校验或 NVLLM 式 2.7% 面积乱序无损纠错）；动态 KV Cache 则是短寿命派生数据，最适合“轻量检错 + 快速失败丢弃重算 + 松弛保持期”的软硬协同契约。这一范式转变正在重塑下一代 AI-Native SSD 与 HBF 的纠错电路设计。",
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
    ref_item("[18]", "He et al. (SJTU & Infrawaves), \"Janus: Efficient Agentic LLM Serving over SSD-based Sparse KV Storage,\" arXiv:2609.36938, Sep 2026."),
    ref_item("[19]", "Qin et al. (Moonshot AI & Tsinghua), \"Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving,\" USENIX FAST '25 (Best Paper)."),
    ref_item("[20]", "Guo & Lu, \"PipeANN / OdinANN: Low-Latency Graph-Based Vector Search on SSD,\" OSDI '25/'26; Zhuang et al., \"ConStore: Search-Overlapped Prefetch and Co-Retrieval-Aware Content Storage for Disk-Based ANNS,\" arXiv:2610.21676, Oct 2026."),
    ref_item("[21]", "Alizadeh et al. (Apple), \"LLM in a Flash: Efficient Large Language Model Inference with Limited Memory,\" ACL '24."),
    ref_item("[22]", "Xue et al. (SJTU IPADS), \"PowerInfer-2: Fast Large Language Model Inference on a Smartphone,\" SOSP '24 / arXiv:2406.06282."),
    ref_item("[23]", "Pan et al., \"InstInfer: In-Storage Attention Offloading for Cost-Effective Long-Context LLM Inference,\" arXiv:2409.04992 / HPCA."),
    ref_item("[24]", "Yu et al., \"Cambricon-LLM: A Chiplet-Based Hybrid Architecture for On-Device Inference of 70B LLM,\" IEEE/ACM MICRO '24."),
    ref_item("[25]", "Jang et al., \"Smart-Infinity: Fast Large Language Model Training using Near-Storage Processing on a Real System,\" IEEE HPCA '24."),
    ref_item("[26]", "Wang et al. (ICT CAS), \"FlashAccel: Leveraging High-Bandwidth Flash for High-Throughput LLM Inference,\" arXiv:2607.10186, Jul 2026."),
    ref_item("[27]", "Zhu et al. (ECNU & ZTE), \"LoomKV: Lossless KV Cache Compression from GPU Memory to SSD for LLM Serving,\" arXiv:2611.32954, Nov 2026; Hao et al., \"AITurbo: Fast Cloud Storage for AI Jobs via Grouped I/O API,\" USENIX FAST '26."),
    ref_item("[28]", "Irawan, Du, Gunawi, Jiang et al. (UChicago / TensorMesh / Samsung), \"Gandalf: Flash Shall Not Die! Increasing Flash Storage Lifetime for KV Cache Offloading,\" arXiv:2610.30791, Oct 2026."),
    ref_item("[29]", "HiFC Authors, \"HiFC: High-efficiency Flash-based KV Cache Swapping for Scaling Long-Context LLM Serving,\" 2025/2026."),
    ref_item("[30]", "KiF Authors, \"KiF: Accelerating Low-Batch LLM Inference Using In-Flash KV Cache,\" IEEE Computer Architecture Letters (CAL), 2026."),
    ref_item("[31]", "Deng et al., \"KVNAND: Efficient On-Device Large Language Model Inference Using DRAM-Free In-Flash Computing,\" arXiv:2512.03608, Dec 2025."),
    ref_item("[32]", "Zhao, Gholami, Keutzer et al. (UC Berkeley), \"LLM Inference in a Flash! (Sparse Dictionary KV Coding & Compute-in-Flash),\" arXiv:2609.16161, Sep 2026."),
    ref_item("[33]", "Park, Mutlu, Lee et al. (POSTECH & ETH Zurich), \"Experimental Study on System-Level Performance Impact of Read Disturbance in Modern SSDs,\" ACM POMACS / SIGMETRICS '26 (arXiv:2608.14073, Aug 2026)."),
    ref_item("[34]", "Chun et al. / Ha et al., \"Read Disturb and Reliability: The Complete Story for 3D CT NAND Flash\" & Retention-Correlated Read Disturb Mitigation, IEEE TCAD / Storage Systems."),
    ref_item("[35]", "Hao, Shan et al. (Southeast University), \"NVLLM: A 3D NAND-Centric Architecture Enabling Edge on-Device LLM Inference (OoO-ECDP),\" arXiv:2604.25699v2, Apr/Aug 2026."),
    ref_item("[36]", "Jang & Ko (Samsung Electronics & SKKU), \"WISER: Deep Neural Network Weight-bit Inversion for State Error Reduction in MLC NAND Flash,\" DATE '21."),
    ref_item("[37]", "\"Real-Numbered Error Correction Code for Neural Network (ECC-DNN),\" arXiv:2602.00076, Oct 2026."),
    ref_item("[38]", "\"MCFlash: Bulk Bitwise Processing in 3D NAND with Dynamic Reference Voltage Tuning,\" arXiv:2605.05119, May 2026."),
    ref_item("[39]", "Industry SDC & AI Storage Reliability Guidelines (Model Weight Load Checksum & CMX G3.5 KV Tier Per-Block Integrity Verification), 2026."),

    {"op": "horizontal-rule"},
    {
        "op": "append",
        "text": "超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v11）  •  含 17 篇 LLM-on-NAND 论文公式/算法/实验复现级剖析（2026 年 12 月）",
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
