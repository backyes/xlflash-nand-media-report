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
        "本文系统综述了存储级内存（SCM）导向的超低时延 3D NAND 介质（Kioxia XL-FLASH、Samsung Z-NAND/zNAND-O）与传统独立 SLC、伪 SLC（pSLC）、主流 3D TLC 及高密 3D QLC 之间的本质差异。全文按照“历史演进 → 分类体系 → 底层物理 → 厂商格局 → 长尾 SLA → 成本经济性 → 选型框架”的综述脉络展开：（1）梳理 2008–2027 年 SSD 整盘/接口带宽剪刀差、读时延双轨分叉、IOPS 512B 拐点与物理擦除块 128 倍膨胀曲线；（2）从寿命、带宽、时延、颗粒度四维建立对比分类体系，并拆解 XL-FLASH 通过 16-Plane/4KB 短线版图、外置 12V VPP、电流模式基准、SLC 单阈值感应与第 3 代 CBA 晶圆键合逼近 3 µs 介质读时延（tR）的底层电路机理；（3）横评五大头部原厂技术路线与三大收敛趋势；（4）结合 2025–2026 商业企业盘实测与顶会研究，剖析实现 P99.9 ≤ 100–200 µs SLA 的六大硬壁垒及 L1–L4 全栈攻关方案；（5）在 2026 年底 AI 涨价周期基准下，量化对比 QLC 至 HBM4（含停产 DDR4 RDIMM）的单位成本与 TCO 边界。",
        space_below=6,
    ),
    {
        "op": "rich-text",
        "font_size": 10,
        "space_below": 6,
        "runs": [
            {"text": "关键词（Keywords）：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "XL-FLASH；Z-NAND；3D NAND；SLC / pSLC / TLC / QLC；CBA 晶圆键合；读时延 tR；长尾时延（P99.9）；NVMe FDP / IOD；2026 年底成本与 DDR4/DDR5/HBM 对比", "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    },
    # Key Verification callout (old #6)
    get(6),
    # Survey Roadmap box
    callout(
        "综述阅读导览（Structure）：",
        "第 1 节回顾 2008–2027 历史演进与核心矛盾（图 1–2，表 1）；第 2 节建立介质分类体系与四维工程指标（表 2–3）；第 3 节深入芯片物理层拆解 3 µs 降延机理，并横向剖析各介质单次 4KB 请求的基础时延组成与特长（图 3–4，表 4–5）；第 4 节横评全球五大原厂路线图（表 6）；第 5 节聚焦商业 SSD 长尾时延行业水位与 P99.9 ≤ 100–200 µs 全栈攻关（图 5，表 7–8）；第 6 节量化 2026 年底成本与 DDR4/DDR5/HBM 层级 TCO（图 6，表 9）；第 7 节给出架构选型指南、Kioxia XL-FLASH 与华为 PCIe 5.0 企业盘（HWE72P453T8L007N）实案对比（表 10）与开放挑战；第 8 节汇总参考文献与公开数据源。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 1: Introduction & Evolution =================
    h2("1. 引言与历史演进脉络（2008–2027）"),
    h3("1.1 研究背景、动机与核心问题界定"),
    get(5),   # Exec summary context para
    p(
        "本综述重点回答三个递进的工程问题：（Q1）XL-FLASH 与传统 SLC、pSLC、TLC 的本质区别是什么，其“3 µs 读时延”在芯片电路层如何实现？（Q2）在真实商业 SSD 产品中，为什么主流 TLC 难以在混合稳态下守住 P99.9 ≤ 100–200 µs 的 SLA，学术界与云厂商如何协同破局？（Q3）在 2026 年底存储超级涨价周期下，各类介质及 DDR4/DDR5/HBM 内存层级的成本与 TCO 边界位于何处？",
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

    # ================= SECTION 7: Synthesis, Selection & Open Challenges =================
    h2("7. 面向系统架构师的选型框架与开放挑战"),
    h3("7.1 三类典型场景的介质与协议栈匹配"),
    get(115), # Selection intro
    get(116), # Scenario A
    get(117), # Scenario B
    get(118), # Scenario C

    h3("7.2 典型商用盘实案对比：Kioxia XL-FLASH vs. 华为 HWE72P453T8L007N（3.84TB Gen5 TLC）"),
    p(
        "为将前文的介质分类、4KB 时延拆解与长尾 SLA 框架落地到具体硬件选型，本节选取一块实机识别到的华为企业级 NVMe SSD——VID/SSVID = 0x19e5、型号 HWE72P453T8L007N、固件 1073、NVMe 2.0、容量 3.84 TB（约 3.49 TiB）、当前命名空间 512B LBA（支持 4KB LBA）、9 档电源状态（25W–9W）、警告/临界温度 83°C/85°C、Volatile Write Cache Not Present——与 Kioxia XL-FLASH（FL6 商业盘与 Gen 3 / GP2 路线）进行逐项对标。依据华为企业盘编码规则（对照前代 PCIe 4.0 ES3500P V6 型号 HWE62P44...）及官方规格核验，HWE72P453T8L007N 属于华为第 7 代 PCIe 5.0 × 4 / NVMe 2.0 读密集型 3D TLC 企业盘（对应华为 OceanDisk 300P PCIe 5.0 3.84 TB 1 DWPD 规格族：工作温限 0–83°C、顺序读/写 14,800/8,200 MB/s、4K 随机读/写 3,000K/350K IOPS、QD1 读/写 58/7 µs）。",
        space_below=6,
    ),
    p(
        "表 10 从底层介质、接口协议、4KB 读写时延、长尾 SLA、寿命与成本六个维度系统对比两者的本质定位差异：",
        space_below=6,
    ),
    {
        "op": "insert-table",
        "table_data": [
            ["对比维度", "华为 HWE72P453T8L007N\n(OceanDisk 300P PCIe 5.0 级，3.84TB)", "Kioxia XL-FLASH（整盘与介质）\nFL6 (Gen1/PCIe 4.0) → GP2 (Gen3/PCIe 6.0)"],
            ["产品层级与核心定位", "高性能通用/读密集型 3D TLC 企业盘（1 DWPD，7% OP）；面向数据中心常规热温数据、高带宽读与数据库主存盘。", "存储级内存（SCM）专用超低时延闪存；面向 AI KV Cache、向量索引热层、金融/数据库 WAL 日志等严苛尾时延层。"],
            ["底层介质与物理颗粒度", "主流 3D TLC（3 bit/cell）；16KB 物理页、4–6 Plane、One-Shot 大页组合写、24–64 MB 大擦除块。", "专用 SLC（Gen 2 可选 MLC）；16-Plane 短线重构、原生 4KB 物理页（Gen 3 专项优化 512B）、1–4 MB 小擦除块。"],
            ["接口协议与功耗/温控", "PCIe 5.0 × 4 / NVMe 2.0；25W 峰值包络（平均 18W，<5W Idle），9 档电源（25W–9W）；警告 83°C / 临界 85°C。", "FL6：PCIe 4.0 × 4 / NVMe 1.4（14–19W）；GP2：PCIe 6.0 × 4 / NVMe 2.x（面向 GPU 直连高速链路）。"],
            ["4KB 随机读基础时延 (QD1)", "官方标称 58 µs（典型 Gen5 TLC 水平，其中介质 tR ~40 µs 占约 70%）。", "FL6 整盘 29 µs（Gen1 tR ~4 µs）；Gen 3 介质 tR 3 µs，整盘预期 ~10–15 µs（轮询）。读时延快 2–5×。"],
            ["4KB 写时延与 VWC=0 语义", "官方标称 7 µs（PLP 保护写缓存 ACK）；真实 3D TLC 后端落盘 tPROG 350–1,200 µs，稳态 4K 随机写 350K IOPS。", "FL6 标称 8 µs（PLP ACK）；真实介质 tPROG 仅 30–75 µs（4KB 原生页无合并），稳态写反压极轻。"],
            ["长尾时延 (P99.9 稳态)", "纯读低-中 QD 可守 ~120–200 µs；70/30 混合稳态下受 3.84TB 较小 Die 数与 7% OP 制约，P99.9 跃升至 0.9–2+ ms。", "依托宽窗口 SLC、几乎无 Read Retry 与 16-Plane 极低冲突，混合读写稳态 P99.9 可原生逼近/守住 100–200 µs。"],
            ["顺序带宽与峰值 IOPS", "14,800 MB/s 读 / 8,200 MB/s 写；4K 随机读 3.0M IOPS。顺序带宽显著强于旧代 PCIe 4.0 FL6。", "FL6：1.5M 读 / 400K 写 IOPS；未来 GP2（PCIe 6.0）：28 GB/s 与 18M+ IOPS（512B 细粒度）。"],
            ["寿命、容量与 2026 年底成本", "1 DWPD（5 年约 7 PBW）；容量 3.84TB（同族可达 30.72TB）；企业级 TLC 约 $220–$320/TB（单盘约 $850–$1,250）。", "50–60 DWPD（写耐久高 50–60×）；单盘多为 800GB–3.2TB；约 $1,000–$1,800/TB（每 TB 贵 4–6×，但按每 PB 写入成本仅 1/5–1/10）。"],
        ],
        "table_header_bg_color": "#e8f0fe",
        "table_header_text_color": "#1a73e8",
        "table_header_bold": True,
        "table_font_family": "Roboto",
        "table_font_size": 8.2,
        "table_border_color": "#dadce0",
        "table_border_width": 0.5,
    },
    callout(
        "针对 HWE72P453T8L007N 实机 NVMe 参数的三项关键工程解读：",
        "（1）“无易失写缓存（VWC Not Present）”并非没有写缓存——恰恰相反，该盘配备了企业级硬件掉电保护（PLP），板载 DRAM 写缓存在断电时可安全落盘，因此协议层声明为非易失（VWC = 0），主机无需频繁下发 NVMe Flush，这也是其 QD1 写时延低至 7 µs 的原因；（2）512B LBA vs. 4KB LBA 务必重格式化——当前命名空间运行在 512B 逻辑块下，对 16KB 物理页 / 4KB 映射粒度的 3D TLC 盘极易在非对齐小写入时诱发控制器内部 RMW（读-改-写），生产上线前建议优先执行 nvme format 切换至 4KB LBA（而 XL-FLASH Gen 3 才在物理层专门优化了 512B 读取）；（3）9 档电源（25W–9W）与 83°C/85°C 温控——PCIe 5.0 满载功耗高，9 档电源用于精细化功耗封顶与动态降频，高密机箱需保证风道充足，避免逼近 83°C 警告线触发热节流破坏尾时延；同时 3.84TB 1 DWPD 定位读密集，若需写密集或严苛混合 P99.9，应搭配 XL-FLASH 热层（或至少选用 3 DWPD 混合型大容量版）。",
        bg="#e6f4ea",
        label_color="#137333",
        font_size=9.5,
    ),

    h3("7.3 2027 年关键跟踪节点与开放挑战（Open Challenges）"),
    get(119), # 2027 tracking callout
    {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "space_above": 4,
        "space_below": 2,
        "runs": [
            {"text": "挑战一 — 细粒度与成本的长期博弈：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "如何通过 CBA 混合键合与规模效应将 SLC 型 SCM 介质成本稳定压至 TLC 的 2.5–3× 以内，决定其能否从利基缓存扩张为 AI 推理标配内存扩展层。", "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    },
    {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "space_above": 2,
        "space_below": 2,
        "runs": [
            {"text": "挑战二 — 跨层确定性 SLA 的生态碎片化：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "NVMe FDP、PLM、Read Recovery Level 与 OCP 遥测虽已标准化，但不同主控实现差异大，上层数据库与 AI 框架仍缺乏开箱即用的自适应尾时延治理接口。", "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    },
    {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "space_above": 2,
        "space_below": 8,
        "runs": [
            {"text": "挑战三 — 短保持期（Relaxed Retention）与可靠性协同：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "在 KV Cache 等小时/天级临时数据场景中，若能通过协议标准化显式传递数据寿命契约，可在不换介质的前提下大幅降低 TLC/SLC 编程应力与 Read Retry 尾时延。", "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    },

    # ================= SECTION 8: References =================
    h2("8. 参考文献与公开资料来源（References）"),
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

    {"op": "horizontal-rule"},
    {
        "op": "append",
        "text": "超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v9）  •  基于公开论文、原厂披露与实测数据整理（2026 年 12 月）",
        "alignment": "CENTER",
        "font_size": 8,
        "text_color": "#9aa0a6",
        "italic": True,
        "space_above": 4,
    },
]

# Sanity check: ensure all 10 tables are present
tables = [o for o in ops if o["op"] == "insert-table"]
assert len(tables) == 10, f"Expected 10 tables, got {len(tables)}"

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ops, f, ensure_ascii=False, indent=2)

print(f"Wrote {len(ops)} survey ops ({len(tables)} tables) to {OUT_JSON}")
