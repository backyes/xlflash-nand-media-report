import json
import os
import re

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
OUT_JSON = os.path.join(SCRATCH, "nextgen_ssd_batch.json")

# ==============================================================================
# Strict 1:1 Citation Registry (Order-of-First-Appearance)
# ==============================================================================
REF_DB = {
    "survey_v12": "基线综述：超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12，51 页，56 篇全量对齐参考文献，2026 年 12 月）。",
    "kioxia_xl3": "Kioxia Corporation, 3rd-Gen XL-FLASH (3 µs tR) & BiCS FLASH Gen 10 CBA Architecture, KIOXIA Forum / FMS 2025–2026.",
    "huawei_300p": "Huawei OceanDisk 300P Series NVMe 2.0 Gen5 TLC SSD (HWE72P453T8L007N, VID 0x19e5, 3.84 TB, 512B/4KB LBA, 9 Power States 25W–9W, 83°C/85°C Thermal Thresholds, No Volatile Write Cache), 2026.",
    "gandalf": "Gandalf: Bounding Tail Latency of Large-Scale LLM KV Cache Offloading on Commodity NVMe SSDs, 2026.",
    "tutti": "Tutti: Tiered & Tail-Bounded Attention State Offloading for Long-Context LLM Serving, arXiv:2605.03375, 2026.",
    "solidattn": "SolidAttention: Eliminating GPU-Storage I/O Contention via HBM-Resident gio_uring and Green Context Isolation, 2026.",
    "minimax_m4": "MiniMax-M4: Multi-Scale Sparse Attention (MSA2) and MFlashKV Flash-Resident Prefix Tiering, arXiv:2612.11484, 2026.",
    "nvllm": "NVLLM: Co-Designing NVMe Storage Paths for High-Throughput LLM Inference, 2025–2026.",
    "zero_flexgen": "Aminabadi et al., ZeRO-Inference (SC '22); Sheng et al., FlexGen: High-Throughput Generative Inference of LLMs with a Single GPU (ICML '23).",
    "llm_flash": "Alizadeh et al. (Apple), LLM in a Flash: Efficient Large Language Model Inference with Limited Memory, ACL 2024.",
    "instattn": "InstInfer / InstAttention: In-Storage Attention Offloading for Long-Context LLM Inference, IEEE HPCA 2025.",
    "flashaccel_loom": "FlashAccel (HBF Skew Mitigation via NandMmap & GroupWrite), LoomKV (BF16 Exponent Entropy Lossless Compression), AITurbo (USENIX FAST '26), 2026.",
    "flint_hbf": "FLINT: Flash-Integrated Tensor Execution (arXiv:2608.25062, 2026); Park et al., HBM-HBF-Centric Memory Pooling, IEEE CAL 2026.",
    "hifc_hotcold": "HiFC: Fine-Grained Wear-Aware Flash Caching for LLM Serving (2025); Hot–Cold Tiering of HBM and HBF (arXiv:2609.25782 / IEEE CAL 2026).",
    "nvme_fdp": "NVM Express Base Specification 2.0/2.1 — Flexible Data Placement (FDP) & Zoned Namespaces (ZNS), NVMe Consortium, 2024–2026.",
    "read_disturb": "Cai et al., Read Disturb Errors in MLC/3D NAND Flash Memory; plus 2025–2026 AI Hot-Weight Read-Disturb & Asymmetric Bit-Level ECC Studies.",
    "beluga_cxl": "Beluga: GPUDirect Load/Store over CXL Shared Memory for LLM KV Cache (ACM SIGMOD '26 / arXiv:2511.20172); CXL-PNM (arXiv:2511.00321, 2025).",
    "cxl_suite": "Samsung LLM KV Cache Storage Using CXL Memory (IEEE Computer '26); Evaluating CXL Memory Pooling (IEEE HiPCW '25); Adaptive CXL KV Scheduling (INFOCOM '26); Composable CXL Memory (arXiv:2609.10790, 2026).",
    "agent_fs": "Filesystem-Based Memory for LLM Agents (arXiv:2607.26637, 2026); SMFS: Supermemory Filesystem Architecture (May 2026).",
    "engram_strata": "DeepSeek-AI & PKU, Engram: Conditional Memory via Scalable Lookup (arXiv:2601.07372v2, 2026); Strata Open-Source Row-Read SSD Runtime (GitHub Niko1221/Strata, 2026).",
}

ref_order = []
ref_map = {}

def C(*keys):
    nums = []
    for k in keys:
        assert k in REF_DB, f"Unknown ref key: {k}"
        if k not in ref_map:
            ref_order.append(k)
            ref_map[k] = len(ref_order)
        nums.append(ref_map[k])
    nums = sorted(set(nums))
    parts = []
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f"{nums[i]}–{nums[j]}")
        elif j - i == 1:
            parts.append(f"{nums[i]},{nums[j]}")
        else:
            parts.append(str(nums[i]))
        i = j + 1
    return "[" + ",".join(parts) + "]"

# ==============================================================================
# Google Docs Styling Helpers (Matches Survey v12 Polished Visual Grammar)
# ==============================================================================
def h1(text):
    return {
        "op": "heading",
        "text": text,
        "level": "1",
        "font_family": "Roboto",
        "font_size": 18.5,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 4,
        "space_below": 6,
    }

def h2(text):
    return {
        "op": "heading",
        "text": text,
        "level": "2",
        "font_family": "Roboto",
        "font_size": 14,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 13,
        "space_below": 5,
    }

def h3(text):
    return {
        "op": "heading",
        "text": text,
        "level": "3",
        "font_family": "Roboto",
        "font_size": 11.5,
        "bold": True,
        "text_color": "#1a73e8",
        "space_above": 9,
        "space_below": 3.5,
    }

def p(text, space_below=5.5, **kw):
    d = {"op": "append", "text": text, "space_below": space_below}
    d.update(kw)
    return d

def callout(label, body, bg="#e8f0fe", label_color="#065A82", font_size=9.8):
    return {
        "op": "rich-text",
        "paragraph_bg_color": bg,
        "font_size": font_size,
        "space_above": 5,
        "space_below": 8,
        "runs": [
            {"text": label, "bold": True, "text_color": label_color, "font_family": "Roboto"},
            {"text": body, "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    }

def bullet(lead, body, space_below=3):
    return {
        "op": "rich-text",
        "bullet_preset": "BULLET_DISC_CIRCLE_SQUARE",
        "space_above": 1.8,
        "space_below": space_below,
        "runs": [
            {"text": lead, "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": body, "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    }

def fig_caption(text):
    return {
        "op": "append",
        "text": text,
        "font_size": 9.3,
        "italic": True,
        "text_color": "#5f6368",
        "space_above": 4,
        "space_below": 7,
    }

def tbl_title(text):
    return {
        "op": "append",
        "text": text,
        "font_size": 10.2,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 7,
        "space_below": 3,
    }

def std_table(rows, font_size=8.3):
    return {
        "op": "insert-table",
        "table_data": rows,
        "table_header_bg_color": "#e8f0fe",
        "table_header_text_color": "#065A82",
        "table_header_bold": True,
        "table_font_family": "Roboto",
        "table_font_size": font_size,
        "table_border_color": "#dadce0",
        "table_border_width": 0.5,
    }

def hr():
    return {"op": "horizontal-rule"}

def ref_item(tag, text):
    return {
        "op": "rich-text",
        "font_size": 9.0,
        "space_above": 1,
        "space_below": 1.8,
        "runs": [
            {"text": tag + " ", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": text, "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    }

# ==============================================================================
# Whitepaper v2 Body: Deductive Chain
# 5 Challenges (BW/Endurance/Tail/Stability/Pooling) x 6 AI Workload DNA
#   -> 4 Media Requirement Classes -> 5 Paradigm Shifts & 24 Metrics
#   -> L1-L5 Improvements -> 6 AI Objects & 2027-2030 Roadmap
# ==============================================================================
body_ops = [
    h1("下一代 AI-Native SSD 演进白皮书：从五大挑战与 AI 负载特征推导介质需求、系统新思维与全栈指标重构（2027–2030）"),
    p(
        "面向存储系统架构师、NAND/控制器芯片定义团队与 AI 基础设施规划者的第一性原理演进蓝图（含初学者介质理论入门专题）  •  综合基线：Survey v12（51 页 / 56 篇文献 / 商用盘实案）  •  v2.1（2026 年 12 月）",
        font_size=9.3,
        italic=True,
        text_color="#5f6368",
        space_below=7,
    ),
    hr(),

    # Executive Summary
    h2("摘要（Executive Summary）"),
    p(
        f"大模型推理与智能体（Agent）工作负载正在从底层重塑计算集群的存储层级。前期《超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12）》的系统调研表明 {C('survey_v12')}，传统沿着“层数堆叠 + 总线升代 + 单盘 4KB 块接口”演进的通用 SSD，在面对 AI-Native 场景时已全面撞上五道结构性壁垒——带宽有效并发墙、高频写寿命与放大墙、混合负载长尾时延墙、极端热读/热稳态可靠性墙以及跨节点共享池化墙。"
    ),
    p(
        "本白皮书遵循严密的第一性原理工程推导链：首先，紧扣基线综述中关于带宽、寿命、长尾时延、稳定性与池化的五大现实挑战；其次，深度抽象大模型负载的六大本质运行特征（读写极化、粒度双峰撕裂、强同步门控、稀疏可过滤与浮点熵结构、跨节点高频共享、脉冲混合稳态）；第三，将“五大挑战 × AI 六大特点”正交交叉，揭示单一 NAND 介质无法通吃的物理冲突边界，从而严谨推导出下一代存储架构的四类核心介质需求类别（AI-SCM 内存级超低时延介质、HBF 近算力高带宽介质、FDP 确定性大容量稳态介质、CXL/Fabric 可组合池化共享介质层）及其物理/系统特征；第四，以此为锚点升华出五大系统新思维、重构 8 大类 24 项核心技术指标并给出 L1–L5 全栈改进路径；第五，单设面向初学者的第 6 章专题，从物理理论基础出发系统拆解 QLC、TLC、SLC 与 XL-FLASH 进一步降低时延与细化访存颗粒度的底层电路、阵列与纠错设计；最后落位至六大 AI 对象与 2027–2030 三阶段工程路线图。"
    ),
    callout(
        "核心推导结论：",
        "下一代 SSD 的设计起点不再是“介质工艺能做到什么参数，就推给系统什么盘”，而是由“AI 负载五大挑战 × 六大行为 DNA”反向定义介质需求类别。物理定律决定了未来四年必然形成“超低延细粒度写/读、近算力极高带宽抗热读、流隔离热稳态大容量、跨节点零拷贝池化”四类正交介质与形态的协同生态。",
        bg="#e8f0fe",
        label_color="#065A82",
    ),

    # ==========================================================================
    # Chapter 1: Five Core Challenges Anchored to Survey v12
    # ==========================================================================
    h2("1. AI-Native SSD 面临的五大核心挑战（锚定 Survey v12 实证）"),
    p(
        f"回归基线综述的一手行业实测（覆盖 Kioxia 3 µs 第三代 XL-FLASH {C('kioxia_xl3')}、华为 PCIe 5.0 3.84 TB 企业级 TLC 盘 HWE72P453T8L007N {C('huawei_300p')}、早期 HBF 样片与 CXL 内存池原型）以及 56 篇学术前沿文献，传统 SSD 在切入 AI 核心数据面时集中暴露出五大相互耦合的硬挑战："
    ),

    h3("1.1 挑战一：带宽挑战——从总线标称虚高到内部 Plane 倾斜与细粒度读放大"),
    p(
        f"尽管接口带宽已从 SATA 0.55 GB/s 跃升至 PCIe 5.0 14+ GB/s，但 AI 场景下的“有效载荷带宽（Goodput）”却遭遇三重折损：（1）Plane 并发倾斜：FlashAccel 实证表明，即便在理论带宽高达 768 GB/s–4.8 TB/s 的多 Plane HBF 架构上，随机 KV Cache 放置引发的“球入箱（Balls-into-Bins）”效应会令最忙 Plane 负载超出均值 52%，直接损失超过一半有效并发带宽 {C('flashaccel_loom')}；（2）16 KB 物理页读放大：面对 DeepSeek Engram/Strata 的 64B–2KB 按行查表或 Apple LLM in a Flash 的稀疏神经元读取，传统 4KB–16KB 感应粒度产生 4×–32× 读放大（RAF），有效数据仅占总线传输的零头 {C('llm_flash','engram_strata')}；（3）搬运冗余与 512B 模拟税：冷 KV 全量回传 GPU 令 >90% 带宽浪费在低分 Token {C('instattn')}，而如华为 HWE72P453T8L007N 默认启用的 512B 逻辑块则进一步加大了控制器内部读改写与元数据开销 {C('huawei_300p')}。"
    ),

    h3("1.2 挑战二：寿命挑战——打破“AI 只读不写”幻觉，高频瞬态写与 WAF 加速杀盘"),
    p(
        f"业界曾误判大模型推理是纯读负载，但 HiFC、Hot–Cold Tiering 与大规模服务实测彻底打破了这一幻觉 {C('hifc_hotcold')}：在多轮对话与长上下文推理集群中，KV Cache 换出、Prefix 动态更新、Agent 文件系统版本化小写入 {C('agent_fs')} 以及训练周期性 Checkpoint 写入，令单节点日写入量动辄达到数十至数百 TB。当这些生命周期仅数分钟至数小时的瞬态写流量与长寿命冷数据混写入同一擦除块时，设备端写放大（WAF_dev）迅速飙升至 2.5–4.0×；加之传统 NAND 必须为 10 年数据保持期（Data Retention）施加高阶编程电压脉冲，标准 1 DWPD 企业级 TLC 盘在重载推理节点上往往数月即耗尽 P/E 寿命，并在磨损后期触发写时延急剧劣化 {C('survey_v12','nvme_fdp')}。"
    ),

    h3("1.3 挑战三：长尾时延挑战——混合负载下 P99.9 飙升十倍与多层级阻断"),
    p(
        f"商用 Gen5 TLC 规格书常以“QD1 纯读均值 65–80 µs”示人，但真实 70/30 读写混合稳态负载下，P99.9 尾时延普遍劣化至 600–3,000+ µs，抖动比高达 10–40× {C('survey_v12','gandalf')}。长尾源于四重叠加阻断：（1）介质物理不对称：单次 TLC 编程（tPROG 600–900 µs）与块擦除（tBERS 3–10 ms）若不可中断，直接将后续读请求卡死在毫秒级；（2）写缓存缺失代价：如华为 HWE72P453T8L007N 明确报告“无易失写缓存（Volatile Write Cache Not Present）”{C('huawei_300p')}，保障掉电一致性的同时令同步小随机写被迫直穿 NAND 刷盘，极易引爆尾延；（3）后台 GC 抢占：冷热混写诱发的高强度垃圾回收与前台读争抢通道；（4）主机/GPU 栈锁竞争：Linux 内核中断、Host DRAM 拷贝以及 GPU 非抢占 I/O 核饥饿吞噬 30%–50% 端到端时延 {C('solidattn','nvllm')}。"
    ),

    h3("1.4 挑战四：稳定性与可靠性挑战——高频热读干扰雪崩、邻居串扰与温控断崖"),
    p(
        f"除单点性能指标外，7×24 小时大规模生产集群更致命的痛点是“稳态一致性崩溃”：（1）读干扰雪崩（Read Disturb Avalanche）：热门模型权重、共享 Prefix 与 Engram 高频词表几乎只读不写，单页承受 10⁸–10⁹ 次超高频热读，频繁通过电压（Vpass）引发邻近单元阈值电压漂移，一旦触发多轮 Read Retry 与 LDPC 软判决，单次读时延瞬间暴涨 5×–20× {C('read_disturb')}；（2）多租户邻居干扰（Noisy Neighbor）：同一块盘或控制器上并发的写流（Checkpoint/KV 驱逐）可令同盘读业务的 P99.9 退化 200%–800% {C('gandalf','nvme_fdp')}；（3）功耗墙与热节流断崖：如华为 HWE72P453T8L007N 定义 9 档电源态（25W 至 9W）、警告温度 83°C 与临界温度 85°C {C('huawei_300p')}，传统粗放式热节流在撞墙后同步压降读写频率，导致集群推理吞吐出现周期性锯齿跌落。"
    ),

    h3("1.5 挑战五：池化与跨节点共享挑战——孤岛冗余、跨跳时延与一致性开销"),
    p(
        f"单机本地 NVMe SSD 与 GPU 强绑定的传统架构在大模型集群中暴露出严重的“池化断层”：一方面，数百张 GPU 节点各自缓存相同的系统提示词 Prefix、公共 RAG 索引或 MoE 权重切片，造成极高的容量与写带宽冗余；另一方面，转向跨节点存储池化（CXL 3.x Switch 内存池化、NVMe-oF 或 HBM-HBF 跨机柜池化）时，立即面临新的系统瓶颈——Evaluating CXL、Beluga、Composable CXL 与 Adaptive CXL 等研究实证指出 {C('beluga_cxl','cxl_suite','flint_hbf')}，CXL 交换机多跳转发会带来 150–400 ns 级额外协议时延，多主机并发访问共享 KV 池易触发缓存一致性抖动与端口带宽争抢，且缺乏硬件级多租户带宽/时延隔离机制。"
    ),

    tbl_title("表 1：AI-Native SSD 五大核心挑战的底层物理成因、Survey v12 量化实证与业务杀伤全景表"),
    std_table([
        ["挑战维度", "底层物理与系统根因", "Survey v12 实证量化水位", "对 AI 推理与训练的致命杀伤"],
        ["① 带宽挑战", "总线墙 + 16KB 物理页读放大 + 随机访问 Plane 倾斜 + 冷数据无效回传", "FlashAccel Plane 倾斜损 52% 带宽；小粒度 RAF 4–32×；冷 KV 无效搬运 >90%", "GPU 计算单元严重“饿死”，有效算力利用率跌破 30%–40%"],
        ["② 寿命挑战", "KV 日写百 TB + 冷热混写盲目 GC + 刚性 10 年数据保持期高电压编程", "混写 WAF_dev 2.5–4.0×；1 DWPD TLC 重载推理节点数月耗尽寿命", "频繁换盘推高运维 TCO，寿命后期写时延剧烈漂移"],
        ["③ 长尾时延", "tPROG/tBERS 不可中断 + 无易失写缓存同步刷盘 + GC 抢占 + CPU/GPU 锁竞争", "Gen5 TLC 70/30 混载 P99.9 600–3,000+ µs（抖动 10–40×）；协议栈占 30–50%", "逐 Token 解码卡顿（TPOT 违约），多路同步木桶放大至毫秒级"],
        ["④ 稳定性与可靠性", "超高频热读 Vpass 累积致读干扰 + Read Retry + 邻居写干扰 + 83–85°C 粗放热降频", "10⁶–10⁷ 热读即触刷新；Retry 令时延暴涨 5–20×；邻居写致尾延退化 200–800%", "生产集群出现不可预测的周期性抖动与 P99.99 尖刺，SLA 崩盘"],
        ["⑤ 池化与共享", "单机本地盘容量/带宽孤岛；跨节点 CXL/NVMe-oF 多跳时延与共享一致性争抢", "多机重复缓存冗余 4–16×；早期 CXL 池化访问 350–600 ns 且缺硬 QoS 隔离", "难以弹性扩展百万 Token 共享池，集群总体存储 TCO 居高不下"],
    ]),

    # ==========================================================================
    # Chapter 2: Six Essential AI Workload DNA Traits
    # ==========================================================================
    h2("2. AI 负载的六大本质运行特点（Workload DNA）"),
    p(
        f"挑战本身只是表象，决定下一代介质必须“长成什么样”的根本驱动力，是大模型六类核心存储对象（模型权重/MoE、活跃 KV Cache、Prefix 共享 KV、冷 KV/Attention 状态、Agent 文件系统记忆、N-gram/Engram 条件记忆表）所呈现出的六大区别于传统 IT 负载的本质行为 DNA {C('survey_v12','zero_flexgen','engram_strata')}："
    ),
    bullet("特点 A · 读写极端极化与生命周期分层（Read/Write Polarization & Ephemeral Lifetimes）：", f"权重、全量 Engram 表与热 Prefix 呈现 99.9%+ 超高频只读特征，要求极高抗读干扰而非高写耐久；相反，活跃 KV Cache 与中间激活值写入强度极高，但生命周期极短（数分钟至数天），完全不需要 10 年静态断电数据保持期 {C('hifc_hotcold','engram_strata')}。"),
    bullet("特点 B · 访问粒度双峰撕裂（Bimodal Access Granularity）：", f"同一 AI 节点同时存在两个极端粒度——左侧是 256 KB–16 MB 的连续大块流式访问（Dense 权重加载、训练 Checkpoint）；右侧是 64 B–2 KB 的超细粒度随机行读取与元数据微更新（DeepSeek Engram / Strata 稀疏查表、MoE 神经元激活、AgentFS/SMFS 小文件版本树）{C('llm_flash','agent_fs','engram_strata')}。"),
    bullet("特点 C · 强计算–I/O 同步门控与长尾木桶效应（Synchronous Compute-Gated Straggler Sensitivity）：", f"LLM Prefill（TTFT）与逐 Token Decode（TPOT）具有严格层间同步屏障。单次解码需并发拉取多路 KV 块或专家权重，只要任意一块盘的 1 个请求触发 P99.99 尖刺，整批 GPU 张量核就必须停机等待最慢尾包 {C('gandalf','tutti','solidattn')}。"),
    bullet("特点 D · 极高空间稀疏性与浮点信息熵可利用性（Sparsity, Filterability & Bit-Entropy Structure）：", f"百万 Token 冷上下文中，超过 90% 的历史 KV 对当前 Query 贡献趋近于零，天然适合在存储近端先过滤再回传 {C('instattn','minimax_m4')}；同时 BF16/FP8 张量呈现独特的位级统计结构——高位指数极度集中（LoomKV 证实 Top-14 占 99.81% 可高效无损压缩）{C('flashaccel_loom')}，而最低尾数位（LSB）对少量比特翻转具备算法级统计容错 {C('read_disturb')}。"),
    bullet("特点 E · 跨请求/跨节点高频共享与扇出复用（Cross-Request & Cross-Node Fan-Out Sharing）：", f"企业级推理中，系统 Prompt、长文档知识库 Prefix Cache、共享工具轨迹与公共基础模型权重被数十上百张 GPU 并发扇出读取，其天然属性是“一写多读、跨节点共享”，而非单机独占 {C('beluga_cxl','cxl_suite','minimax_m4')}。"),
    bullet("特点 F · 持续热读叠加周期性脉冲刷盘的稳态考验（Continuous Hot-Read + Bursty Write Pulse）：", f"真实 AI 集群既不是纯随机小 I/O，也不是稳态顺序流，而是“7×24 小时高并发推理热读”叠加“高峰期 KV 批量驱逐、Agent 日志追加与训练 Checkpoint 脉冲式海啸写”的复合稳态，对 SSD 的长期热稳定性、写缓冲抗冲击能力与读保底 QoS 提出极端要求 {C('huawei_300p','nvme_fdp')}。"),

    # ==========================================================================
    # Chapter 3: CORE DEDUCTION HUB (5 Challenges x 6 AI DNA -> 4 Media Classes)
    # ==========================================================================
    h2("3. 第一性原理推导：从“五大挑战 × AI 负载六大特点”推导四类介质需求与核心特征"),
    p(
        "将第 1 章的五大硬挑战与第 2 章的六大 AI 负载特点正交相乘，即可从底层物理规律出发，严格推导出下一代 AI-Native SSD 对存储介质与架构形态的真实需求类别，而不再凭经验拍脑袋堆参数。"
    ),

    h3("3.1 物理约束冲突：为什么单一介质物理上不可能通吃全部 AI 需求？"),
    p(
        "在 3D NAND 晶体管物理、封装互联与经济性约束下，AI 负载的需求直接撞上四对不可调和的物理互斥边界："
    ),
    bullet("物理互斥 1（超低 tR / 多 Plane / 子页感应 vs. 比特密度与 $/GB 成本）：", f"将 tR 压低至 1.5–3 µs 并将并发扩展至 32–96 Plane、支持 512B/1KB 子页感应，必须采用超短位线、SLC 1-bit 单元与密集外围感测放大器，必然带来 4×–8× 的硅片面积税与单位容量成本跃升 {C('survey_v12','kioxia_xl3')}，不可能用于承载 PB 级冷语料与 Checkpoint。"),
    bullet("物理互斥 2（高频短保持期高写耐久 vs. 10⁹ 次超高频抗读干扰）：", "高频瞬态写（KV Cache）需要低压浅编程、快速擦除与高频垃圾回收隔离；而超高频热读（权重/Engram）需要极窄的阈值电压分布、抗 Vpass 耦合偏压与极低读干扰退化率，二者在单元电压策略与物理块管理上存在明显分化。"),
    bullet("物理互斥 3（近 GPU 硅中介层 TB/s 带宽 vs. 跨机柜 PB 级池化共享距离）：", f"突破单栈 1.6–2.4 TB/s 的 HBF 带宽必须依赖硅中介层微凸点（Micro-bump）毫米级近封装互联 {C('flint_hbf')}，物理上无法直接拉远至跨机柜几十张 GPU 共享；而跨节点共享池化必须借助 CXL 3.x Switch 或高速织网，引入百纳秒级跳数与一致性域管理 {C('cxl_suite')}。"),
    bullet("物理互斥 4（纯被动高密度存储阵列 vs. 25W 功耗墙下的片上近存算力）：", "在 25W E1.S 散热红线内，既要拉满 PCIe 6/7 高速 SerDes 又要塞入大算力通用核是不现实的；近存计算必须根据对象稀疏特征高度专精化（仅在通道/底座嵌入 < 2–3W 的指数位解压与 INT8/FP8 内积粗筛流式微核）。"),

    callout(
        "推导公理：",
        "正是上述四对物理互斥边界，决定了“一颗通用 TLC SSD 统治 AI 数据中心”在物理与经济上彻底破产。下一代 AI-Native 存储层级必须沿“时延/粒度、带宽/抗热读、稳态/容量、池化/共享”四条正交轴，明确分化出四类核心介质需求类别。",
        bg="#fef7e0",
        label_color="#b06000",
    ),

    fig_caption("图 1 完整呈现第一性原理因果推导链：由 AI-Native SSD 五大现实挑战与 AI 负载六大特点正交交叉，经由物理冲突解耦，推导出四类下一代介质需求类别及各自本质特征。"),

    h3("3.2 四类核心介质需求类别与物理/系统特征定义"),
    bullet("需求类别 I · 内存级超低时延与细粒度高耐久介质（Ultra-Low-Latency Sub-Page SCM Media）：", f"由“长尾时延③ + 寿命② × 粒度双峰撕裂 B + 强同步门控 C + 高频瞬态写 A”推导得出。核心特征是极致响应与细粒度写/读并重：裸读 tR 降至 1.5–2.0 µs、支持 512B/1KB Sub-Page 独立局部感应（RAF ≤ 1.2×）、32–64 Plane 并发、60–100 DWPD 高写耐久（辅以弹性短保持期模式）、硬件级 ≤ 5–10 µs 写/擦除挂起保障 70/30 混载 P99.9 ≤ 20–35 µs，并支持 CXL.mem 64B 缓存行与 GPU HBM gio_uring 直访 {C('kioxia_xl3','solidattn','engram_strata')}。典型承载：活跃 KV 热尾、高频共享 Prefix、Engram 热词表、AgentFS 元数据与 WAL 日志。"),
    bullet("需求类别 II · 近算力超高带宽与强抗读干扰扩展介质（High-Bandwidth Read-Centric HBF Media）：", f"由“带宽与 Plane 倾斜① + 稳定性/读干扰④ × 静态热读 A + 稀疏可过滤与浮点熵 D”推导得出。核心特征是极致并发带宽、超高抗热读与底座近存计算：采用 8–16 Die × 64–96 Plane 3D 垂直堆叠与 CBA 混合键合近 GPU 封装，单栈提供 1–2 TB 容量与 1.6–2.4 TB/s 有效带宽；底座集成 ≥ 32–64 MB 双缓冲 SRAM + NandMmap 无倾斜调度（带宽利用率 ≥ 85%）；物理单元采用低 Vpass 抗 10⁹ 次热读偏压与 AI 位级非对称 ECC；底座内嵌 LoomKV 指数位流式解压与 Top-K 注意力粗筛核 {C('flashaccel_loom','flint_hbf','instattn')}。典型承载：万亿参数 MoE/Dense 权重库、百万 Token 冷 KV 池、全量 Engram 表。"),
    bullet("需求类别 III · 流隔离与热稳态确定性大容量介质（Deterministic High-Density Capacity Media）：", f"由“寿命与写放大② + 长尾时延③ + 热稳态与邻居干扰④ × 脉冲混合稳态 F + PB 级 TCO 约束”推导得出。核心特征是在守住高密度 350–500L+ 3D TLC/QLC 成本优势的前提下，彻底根治商用盘长尾与稳态缺陷：标配 PLP 电容 + 轻量非易失写日志（MRAM/SLC，根治无易失写缓存盘同步写抖动 {C('huawei_300p')}）、硬件强制 NVMe FDP 对象流隔离（WAF_dev ≤ 1.15× {C('nvme_fdp')}）、硬件 P/E 挂起将 70/30 混载 P99.9 锁入 100–200 µs、支持弹性短保持期写分区（3× 实际寿命增益），以及“保读限写”精细热节流策略取代 83°C 粗放断崖降频。典型承载：训练 Checkpoint、冷 Prefix 归档、PB 级 RAG 语料库与 Agent 长期记忆。"),
    bullet("需求类别 IV · 可组合跨节点池化与零拷贝共享介质层（Composable Pooled & Shared Fabric Media）：", f"由“池化与共享⑤ + 多租户稳定性④ × 跨节点高频共享 E + 弹性容量/带宽解耦”推导得出。超越单盘物理形态，以 CXL 3.1/4.0 Switch 内存池化与高速 PCIe/NVMe-oF/HBF-Pooling 织网将上述介质抽象为跨多 GPU 节点的共享弹性池：支持多主机对共享只读页（Prefix/权重/公共记忆）零拷贝扇出映射、Beluga 式 GPUDirect Load/Store 绕过 CPU 中转 {C('beluga_cxl','cxl_suite')}、硬件强制多租户带宽/时延隔离（强写干扰下邻居尾延退化 NNI_tail < 5%），并具备集群级热点读干扰均衡迁移与按需热插拔切片能力。"),

    tbl_title("表 2：从“五大挑战 × AI 负载六大特点”到“四类介质需求与本质特征”的正交推导矩阵"),
    std_table([
        ["推导出的介质需求类别", "主导挑战来源（第 1 章）", "主导 AI 负载特点（第 2 章）", "推导出的核心物理与系统特点", "典型承载对象与定位"],
        ["类别 I：内存级超低时延介质\n(AI-SCM / Sub-Page)", "长尾时延③\n寿命与写放大②", "粒度双峰撕裂 B（64B–2KB）\n强同步门控 C\n高频短命写 A", "tR 1.5–2 µs；512B/1KB 子页感应（RAF≤1.2×）；32–64 Plane；60–100 DWPD + 弹性保持期；亚微秒 P/E 挂起；CXL.mem + gio_uring", "活跃 KV 热层、高频 Prefix、Engram 热词表、AgentFS 元数据/WAL"],
        ["类别 II：近算力高带宽介质\n(HBF / Read-Centric)", "带宽与 Plane 倾斜①\n稳定性/读干扰④", "静态超高频热读 A\n稀疏可过滤与浮点熵 D", "8–16 Die × 64–96 Plane 3D 堆叠近 GPU 封装；单栈 1.6–2.4 TB/s（利用率≥85%）；10⁹ 抗读干扰偏压 + 位级非对称 ECC；底座 SRAM + Top-K/熵压核", "MoE/Dense 模型权重、百万 Token 冷 KV 池、全量 Engram 条件记忆表"],
        ["类别 III：确定性大容量介质\n(FDP Gen6 TLC/QLC)", "寿命与 WAF ②\n长尾时延③\n热稳态与串扰④", "脉冲混合稳态 F（Checkpoint + 热读）\nPB 级 TCO 经济约束", "350–500L+ TLC/QLC；标配 PLP 非易失日志（消除无写缓存抖动）；原生 FDP（WAF≤1.15×）；混载 P99.9≤100–200 µs；弹性短保持期；保读限写热稳态", "训练 Checkpoint、冷 Prefix 归档、PB 级 RAG 语料、Agent 长期记忆池"],
        ["类别 IV：可组合池化共享层\n(CXL 3.x / Fabric Pool)", "池化与共享⑤\n多租户稳定性④", "跨节点高频共享 E\n算力与容量带宽解耦", "CXL 3.1/4.0 Switch 多主机共享只读页零拷贝；GPUDirect Load/Store 绕过 CPU；硬件多租户隔离（NNI<5%）；跨节点动态切片与读干扰均衡迁移", "集群共享 Prefix 池、跨 GPU 弹性 KV 池、公共基础模型权重池"],
    ]),

    # ==========================================================================
    # Chapter 4: Five Paradigm Shifts & 8x24 Metric Taxonomy
    # ==========================================================================
    h2("4. 由介质需求升华的五大系统新思维与 8 大类 24 项技术指标重构"),

    h3("4.1 五大系统新思维跃迁"),
    p(
        "上述四类介质需求的落地，要求芯片与系统团队彻底摆脱传统块设备惯性，建立五大“系统新思维”：一是从固定块黑盒跃迁为“对象语义化与多粒度内存层”；二是从纯读均值跃迁为“混合负载确定性长尾一等公民”；三是从标称总线带宽跃迁为“无倾斜 Plane 有效并发”；四是从刚性统一耐久跃迁为“读写极化弹性寿命、热稳态与 AI 位级容错”；五是从单机被动外设跃迁为“近存过滤 + 跨节点池化协同”。"
    ),
    fig_caption("图 2 凝练了由四类介质需求升华出的五大系统新思维跃迁（传统块设备范式 vs. AI-Native 存储系统范式）及关键量化收益。"),

    h3("4.2 下一代 SSD 8 大类 24 项核心技术指标体系重构"),
    p(
        "为把五大挑战（带宽、寿命、长尾时延、稳定性、池化）全部量化为可验收的芯片与产品规格，本白皮书定义 8 大类 24 项新指标体系——相比传统规格书，特别强化了稳态混合长尾、Plane 有效并发度、读干扰/热稳态保读能力以及跨节点池化共享效率四组决定性指标："
    ),

    tbl_title("表 3：下一代 SSD 8 大类 24 项核心技术指标体系、2026 基准水位与 2028–2030 改进目标全景表"),
    std_table([
        ["指标大类（对应挑战）", "核心指标项与稳态测量口径", "2026 主流基准（Gen5 TLC / XL-FLASH / CXL）", "2028–2030 下一代目标", "核心改进攻关方向"],
        ["1. 时延与确定性\n（长尾挑战③）", "① 裸读时延 tR\n② 70/30 混合 P99.9\n③ 抖动比 J = P99.9/P50\n④ 最大写阻断 T_stall_max", "TLC: 45–65 µs / 600–2500 µs / 10–35× / >1 ms\nXL-FLASH: 3–5 µs / 80–120 µs / 3–5× / ~50 µs", "AI-SCM: 1.5–2 µs / ≤20–35 µs / ≤1.8× / ≤5 µs\nGen6 TLC: 25–35 µs / ≤100–200 µs / ≤2.5× / ≤15 µs", "超短位线双边驱动；硬件亚微秒 P/E 挂起恢复；读绝对抢占；PLP 非易失日志"],
        ["2. 有效带宽与并发\n（带宽挑战①）", "⑤ 稳态随机有效带宽 BW_eff\n⑥ Plane 负载均衡度 η_plane\n⑦ 带宽密度（TB/s per U/Stack）", "Gen5 TLC: 8–14 GB/s / ~55% / 0.3 TB/s/U\n早期 HBF: 0.5–0.8 TB/s / ~48% / 0.8 TB/s/Stack", "Gen6/7 SSD: 28–56 GB/s / ≥85% / 1.5+ TB/s/U\nHBF Stack: 1.6–2.4 TB/s / ≥85% / 2.0 TB/s/Stack", "32–96 Plane 物理并发；双缓冲 SRAM ≥ 2×BW×tR；NandMmap 轮转与 GroupWrite"],
        ["3. 粒度与放大控制\n（带宽① / 寿命②）", "⑧ 最小物理感应粒度 G_sense\n⑨ 1KB 小读放大 RAF_subpage\n⑩ 设备端写放大 WAF_dev", "物理页 16 KB（最小感应 4 KB）\nRAF: 4×–16×\nWAF_dev: 2.5–4.0×（无隔离）", "AI-SCM/Row-SSD: 512B–1KB 子页感应\nRAF ≤ 1.1–1.5×\nWAF_dev ≤ 1.05–1.15×", "子页局部感测放大器开启；NVMe Row-Read 命令；硬件强制 FDP 对象流隔离"],
        ["4. 寿命与弹性保持期\n（寿命挑战②）", "⑪ 弹性短保持期 P/E 增益\n⑫ 稳态写时延漂移（BOL→EOL）", "刚性 10 年保持期（无增益）\n寿命末期（EOL）写尾延退化 3×–8×", "瞬态 KV 写区 P/E 提升 3×–5×\n全生命周期写尾延漂移 < 20%", "保持期可编程低步进电压档位（Reduced ISPP）；按对象生命周期独立擦除池"],
        ["5. 稳定性与极端可靠性\n（稳定性挑战④）", "⑬ 读干扰上限 R_disturb_max\n⑭ 稳态 Read Retry 触发率\n⑮ 80°C 热稳态读保底率\n⑯ 多租户邻居尾延退化 NNI_tail", "TLC 约 10⁶–10⁷ 热读触刷新；Retry 10⁻⁴–10⁻³\n83°C 粗放降频致读降速 40%+\n强写邻居致读 P99.9 退化 200%–800%", "热读区 R_disturb ≥ 10⁸–10⁹ 次\nRetry 率 < 10⁻⁶\n80°C+ 热稳态读 SLA 达标 ≥ 99.9%\nNNI_tail < 5%", "低 Vpass 抗热读偏压；AI 位级非对称 ECC；保读限写热节流；硬件 FDP+信用调度"],
        ["6. 协议、GPU 直连与池化\n（池化⑤ / 长尾③）", "⑰ 协议栈开销占比 O_proto\n⑱ CXL.mem 池化热命中时延\n⑲ 跨节点只读共享零拷贝率\n⑳ 池化有效带宽利用率", "内核 NVMe 协议占比 30%–50%\n早期 CXL 池化 350–600 ns\n多机私有副本零拷贝共享率 ≈ 0%", "O_proto < 15%（HBM gio_uring 直连）\nCXL.mem 池化热命中 ≤ 180–250 ns\n公共 Prefix/权重零拷贝共享 ≥ 95%\n池化有效带宽利用率 ≥ 80%", "PCIe 6/7 + CXL 3.1/4.0 双模；GPUDirect Load-Store；多主机共享只读页硬件一致性"],
        ["7. 近存算子与压缩\n（带宽① / 寿命②）", "㉑ 冷 KV 过滤流量缩减比 F_filter\n㉒ AI 浮点无损压缩比 CR\n㉓ 流式解压附加时延 L_decomp", "通用 LZ4 对 BF16 压缩率仅 ~1.05×\n无片上 Top-K 注意力过滤能力", "冷 KV 搬运流量缩减 5×–10×\n指数位无损压缩 1.35×–1.60×\n流式解压附加时延 < 1 µs", "控制器集成 LoomKV 指数位熵压核；通道级 INT8/FP8 内积粗筛；Engram 硬件哈希聚包"],
        ["8. 能效与 AI 业务 TCO\n（全局统筹）", "㉔ 每瓦有效读带宽 GB/s/W 与单位 Token 存储分摊成本", "Gen5 TLC (25W): ~0.55 GB/s/W\nHBM3E 扩容 ~$12k–$18k/TB", "Gen6 SSD ≥ 1.8–2.5 GB/s/W\nHBF Stack ≥ 35–50 GB/s/W\nAI 综合存储 TCO 下降 40%–65%", "子页局部感应降能耗；四类介质梯度组合替代盲目 HBM/DRAM 扩容"],
    ]),

    # ==========================================================================
    # Chapter 5: Full-Stack L1-L5 Improvement Paths
    # ==========================================================================
    h2("5. 面向五大挑战与四类介质需求的 L1–L5 全栈改进思路"),
    p(
        "围绕第 3 章推导出的四类介质需求与第 4 章的 24 项指标，必须在 L1 介质物理层、L2 控制器/FTL 确定性层、L3 片上近存算子层、L4 互联/GPU 直连与池化协议层、L5 跨介质统一编排层实施系统级协同攻关。"
    ),
    fig_caption("图 3 展示了支撑四类介质需求的 L1–L5 全栈协同重构架构与六大 AI 存储对象端到端语义透传通路。"),

    h3("5.1 L1 介质与 Die 物理层：攻克 tR 底线、子页感应、HBF 堆叠与物理特性分区"),
    bullet("超短位线与双边字线驱动（破长尾挑战）：", f"在 Kioxia 第三代 XL-FLASH 3 µs tR 基础上 {C('kioxia_xl3')}，进一步缩短子区块位线长度、采用双边字线协同驱动与自适应高压斜坡预充，将裸介质读时延压入 1.5–2.0 µs 区间。"),
    bullet("32–96 Plane 架构 + Sub-Page（512B/1KB/2KB）局部感应（破带宽与粒度挑战）：", f"借助 CBA 混合键合释放的阵列底部逻辑面积，扩展至 32–96 独立 Plane 并解耦“16 KB 物理页”与“最小感应颗粒”，按需仅开启目标 512B/1KB 子阵列的感测放大器，同时将 Engram/AgentFS 读放大降至 1.2× 以内并削减 50%–70% 读动态功耗 {C('kioxia_xl3','flashaccel_loom')}。"),
    bullet("HBF 3D 堆叠与物理工作模式分区（破寿命与热读稳定性挑战）：", f"面向需求类别 II 推进 8–16 Die HBF 垂直堆叠近 GPU 封装 {C('flint_hbf')}；并在 NAND Die 层支持固件按分区切换两种物理偏压模式——“短保持期（7–30 天）低步进脉冲高 P/E 写区”提升瞬态 KV 寿命 3×–5×，“低 Vpass 防耦合偏压热读区”支撑 10⁸–10⁹ 次权重/Prefix/Engram 零错误热读 {C('read_disturb','hifc_hotcold')}。"),

    h3("5.2 L2 控制器微架构与 FTL 层：锁定长尾、根治 Plane 倾斜、无缓存抖动与热稳态"),
    bullet("读绝对抢占 + 亚微秒级 P/E 挂起恢复（破长尾挑战）：", f"控制器与 NAND Die 协同支持 ≤ 5–10 µs 粒度的原子编程/擦除挂起恢复（Suspend/Resume）并设防饥饿上限，确保高优读请求永不被毫秒级写/擦除阻断 {C('survey_v12','gandalf')}。"),
    bullet("双缓冲预取 SRAM + NandMmap/GroupWrite 硬件化（破 Plane 倾斜带宽挑战）：", f"配足片上缓冲 SRAM ≥ 2 × Peak_BW × tR 隐藏感应时延，将轮转跨 Plane 映射（NandMmap）与 256 KB 组写（GroupWrite）固化至硬件地址引擎，把随机并发有效带宽利用率从 ~48% 提升至 ≥ 85% {C('flashaccel_loom')}。"),
    bullet("PLP 非易失写日志 + 原生 FDP 硬流隔离 + 保读限写热稳态（破寿命、无缓存与热稳定性挑战）：", f"针对华为 HWE72P453T8L007N 等无易失写缓存盘的同步小随机写痛点与 83°C/85°C 温控挑战 {C('huawei_300p')}，下一代企业盘标配 PLP 电容保护的 MRAM/SLC 确定性写日志，配合 NVMe FDP 硬件对象流隔离（WAF_dev ≤ 1.15×）{C('nvme_fdp')}；同时升级温控固件为“临近 80°C 优先限流后台写与 GC、死守前台读 P99.9 不降速”的保读稳态机制。"),
    bullet("AI 数值感知非对称 ECC 与 Read Retry 旁路（破读干扰长尾挑战）：", f"将 BF16/FP8 符号与指数位（MSB）置于强 LDPC 护航页，对具备统计容错的尾数低位（LSB）允许在推理 SLA 红线内旁路高时延软判决 Read Retry，根除 P99.99 尖刺 {C('read_disturb')}。"),

    h3("5.3 L3 片上近存算子与流式压缩引擎层：以算代传，倍增有效带宽与寿命"),
    bullet("LoomKV 指数位熵感知硬件无损压缩：", f"利用 BF16 高字节 Top-14 占 99.81% 的统计特征 {C('flashaccel_loom')}，在控制器前端集成 < 1 µs 延迟的位面拆解与查表压缩流水线，以零精度损失同步换取 1.35×–1.60× 有效容量、带宽与写寿命增益。"),
    bullet("通道级近存内积 Top-K 粗筛 + Engram 哈希聚包 + AgentFS 索引卸载：", f"借鉴 InstAttention / CXL-PNM {C('instattn','beluga_cxl')}，在各通道汇聚点嵌入轻量 INT8/FP8 点积核（功耗 < 2–3W），对冷 KV 先粗筛再回传，将总线流量压降 5×–10×；面向 Engram/Strata 与 AgentFS/SMFS 提供多哈希行聚包与增量目录日志合并卸载 {C('agent_fs','engram_strata')}。"),

    h3("5.4 L4 主机互联、GPU 直连与跨节点池化协议层：打通零拷贝与多机共享织网"),
    bullet("PCIe 6.0/7.0 + CXL 3.1/4.0 双模与多主机共享只读池化（破池化挑战）：", f"支持 NVMe 大块流（28–56 GB/s）与 CXL.mem 64B 缓存行直访（≤ 180–250 ns）双模运行；通过 CXL 3.1+ Switch 实现跨数十张 GPU 的共享只读页（Prefix/权重）零拷贝扇出映射与细粒度容量切片，搭配硬件信用令牌隔离将邻居干扰尾延退化压至 < 5% {C('beluga_cxl','cxl_suite')}。"),
    bullet("GPUDirect Load-Store + HBM 内无锁 gio_uring 与 NVMe AI 语义扩展（破协议墙挑战）：", f"借鉴 Beluga 与 SolidAttention {C('beluga_cxl','solidattn')}，将无锁 SQ/CQ 环直接驻留 GPU HBM 并借助 Green Context 硬件隔离计算与 I/O 域，彻底绕过 Host CPU 与页缓存拷贝（协议开销 < 15%）；推动 NVMe 2.x+ 标准化 Sub-4KB Row-Read、带保持期/容错标签的 FDP 以及读干扰遥测上报命令。"),

    h3("5.5 L5 跨介质异构分层与池化统一编排层"),
    p(
        f"将 GPU HBM → CXL 共享内存池（需求类别 IV）→ AI-SCM 超低延盘（需求类别 I）→ HBF 高带宽内存盘（需求类别 II）→ FDP 确定性大容量盘（需求类别 III）纳入统一编排平面，依托跨层异步预取与冷热动态迁移（Tutti / MiniMax MFlashKV / DeepSeek Engram / HBM-HBF-Centric）{C('tutti','minimax_m4','flint_hbf','engram_strata')}，让六类 AI 对象在任意时刻均驻留于“满足 SLA 且全局 TCO 最优”的精准介质层。"
    ),

    # ==========================================================================
    # Chapter 6 (NEW STANDALONE BEGINNER DEEP DIVE): QLC / TLC / SLC / XL-FLASH
    # ==========================================================================
    h2("6. 入门专题：QLC、TLC、SLC 与 XL-FLASH 降低时延与细化访存颗粒度的理论基础与技术设计分析"),
    p(
        "本章专为刚接触闪存芯片与 SSD 底层架构的工程师及初学者编写。前面五章从系统与 AI 负载视角提出了“降时延（压低 tR 与混载 P99.9）”和“细粒度（突破 16 KB/4 KB 迈向 512B–2KB）”两大核心目标，本章将下沉至晶体管物理、存储阵列电路与纠错编码（ECC）的理论原点，用通俗模型结合核心公式讲透两大问题：（1）闪存为什么天生“读得不如 DRAM 快”且“一次必须读一大块”？（2）针对 QLC、TLC、SLC 与 XL-FLASH 四类主流介质，如何因地制宜实施下一代降延与细粒度技术改造？"
    ),
    callout(
        "初学者阅读导引（先记住一个核心类比）：",
        "可以把一颗 NAND 闪存单元（Cell）想象成一只“装电子的微型水杯”，水杯里电子越多，晶体管导通所需的阈值电压（Vth）就越高。读数据就是“拿不同刻度的标尺去量水位”；而同一行几万只水杯被同一根水平金属管（字线 Wordline）串联在一起——传统设计一开闸就得同时量完一整行 16 KB 的所有水杯，这就是高时延与粗颗粒度的物理源头。",
        bg="#e0f2f1",
        label_color="#00695c",
    ),

    h3("6.1 物理理论基础：电荷水位、RC 延迟公式与“三层颗粒度锁死”机理"),
    bullet("理论一：每单元比特数决定“量水位次数（N_ref）”与抗噪声余量。", f"每只水杯里区分的档位越多，单比特成本越低，但读取越慢且越脆弱：（a）SLC 与 XL-FLASH（1 bit/cell）只有“空杯 1 / 满杯 0”2 档水位，只需用 1 个参考电压 Vref 比对 1 次即可出结果，水位间隔宽达数伏特；（b）TLC（3 bit/cell）需区分 2³ = 8 档水位，需设置 7 个参考电压门槛（通过 1-3-3 格雷码分页读取，不同页需比对 1 次或 3 次），典型 tR 升至 45–65 µs；（c）QLC（4 bit/cell）需区分 2⁴ = 16 档水位，需高达 15 个电压门槛（平均每页比对 3–4 次），相邻水位安全间隔缩窄至百毫伏级，稍受温度或读干扰影响就会误判并触发多轮重读（Read Retry），tR 达到 100–160 µs {C('survey_v12','read_disturb')}。"),
    bullet("理论二：一次读时延 tR 的四段物理耗时与 RC 平方律。", "即使只比对 1 次，电信号在微米级细长导线上的充放电也无法瞬间完成。一次完整的裸介质读操作 tR 由四个串行物理阶段组成：tR = t_WL斜坡 + t_BL预充 + N_ref × t_感测 + t_泄放传输。其中最耗时的字线建立（t_WL斜坡）与位线预充（t_BL预充）严格受制于分布式 RC 延迟定律：τ ∝ R_wire × C_wire ∝ L²（L 为导线长度）。导线越长、串联单元越多，电阻 R 与寄生电容 C 同比例放大，延迟按导线长度的平方飙升！这就是为何同样是 1-bit 读取，借用 TLC 长位线阵列的伪 SLC（pSLC）读时延卡在 15–25 µs，而专门截短位线的 Kioxia 第三代 XL-FLASH 能压进 3 µs 的根本物理原因。"),
    bullet("理论三：写/擦物理不对称为何制造长尾？", "写入数据不能一脚油门把电子灌满（容易过冲越界），必须采用“增量步进脉冲编程（ISPP）”——给一个小电压脉冲、校验一下水位、不够再加高一点脉冲再校验，循环十余次，因此 TLC 写一页（tPROG）耗时 600–900 µs，QLC 甚至超过 2–3 ms；而擦除必须给整个物理块（Block，包含数百页、总计 16–64 MB）统一施加 20V 级反向高压（tBERS 耗时 3–10 ms）。若控制器在写或擦期间无法打断，后到的微秒级读请求就只能干等数毫秒。"),
    bullet("理论四：访存颗粒度为何被死死锁在 16 KB（物理页）与 4 KB（最小有效读）？", "初学者常困惑：为什么主机只想从 Engram 表或 Agent 文件里读 512 字节，SSD 却白白搬运 4 KB 甚至 16 KB？这由三层刚性物理锁造成：（1）阵列锁（16 KB 物理页）：同一条字线横向穿过约 131,072 个存储单元（16 KB 数据 + 约 2 KB ECC 校验位），字线一加压整行全部导通，下方整排感测放大器同步采样；（2）纠错锁（2–4 KB ECC 码字）：TLC/QLC 原始误码率高，必须使用 2 KB 或 4 KB 长度的 LDPC 纠错码字才能保证 10⁻¹⁷ 级极低不可纠正误码率（UBER），少读 1 个字节就无法完成矩阵译码；（3）协议锁：传统 NVMe 块命令以 4 KB 扇区为核心优化（512B 模式仅靠控制器读出 4 KB 后在片内截断或读改写模拟）。"),

    h3("6.2 降低读/写时延的四大通用底层技术设计机制"),
    bullet("降延机制 1 · 阵列切片、短位线与双边字线驱动（按 L² 砍掉 RC 延迟）：", f"把原本贯通整块芯片的长字线/长位线切割为多个独立短子段，并在字线左右两端部署双边协同驱动器（Dual-Side WL Driver），等效将信号传播距离减半——依据 τ ∝ L² 定律，仅双边驱动一项即可令字线 RC 建立时间骤降约 75%；结合自适应高压斜坡预充，直接压榨 t_WL斜坡 与 t_BL预充 耗时 {C('kioxia_xl3')}。"),
    bullet("降延机制 2 · CBA 混合键合与 16–96 Plane 超细粒度独立并发：", f"传统 3D NAND 把外围译码与感测电路挤在阵列四周，Plane 越多芯片越贵。借助 CBA（CMOS directly Bonded to Array）晶圆级混合键合技术，把全部逻辑电路藏到存储阵列正下方，可无痛将每颗 Die 的独立 Plane 从 4 个扩展至 16–96 个 {C('kioxia_xl3','flashaccel_loom')}，既缩短单 Plane 内部走线（降单次 tR），又成倍提升多请求并发度（降排队等待时延）。"),
    bullet("降延机制 3 · 快页分级映射（Fast-Page Mapping）与亚微秒硬件 P/E 挂起恢复：", "对 TLC/QLC 多页共享同一批单元的特性，通过格雷码优化确保至少 1 个页面（如 Lower Page）只需 1 次 Vref 比对即可读出，固件可将热点索引、元数据优先落盘至快页；同时在 Die 与控制器状态机中固化 ≤ 5–10 µs 粒度的写/擦原子挂起恢复（Program/Erase Suspend & Resume），彻底根除写/擦阻断读的长尾。"),
    bullet("降延机制 4 · 弹性保持期短脉冲编程与 AI 位级非对称 ECC：", f"针对活跃 KV Cache 等短命数据主动放宽数据保持期（10 年 → 7–30 天），允许增大 ISPP 电压步长、减少校验循环次数，直接砍掉 30%–40% 的 tPROG 写时延并延长 3×–5× 寿命；读取 AI 浮点张量时，对低位尾数（LSB）允许旁路耗时数百微秒的 Read Retry 软判决重读，彻底抹平 P99.99 尾延尖刺 {C('read_disturb','hifc_hotcold')}。"),

    h3("6.3 细化访存颗粒度（16 KB → 512B–2KB）的四大核心设计机制"),
    bullet("细粒度机制 1 · 分段字线局部开关与选择性子页感测（Selective Sub-Page Sensing）：", "将一条 16 KB 物理字线借助局部传输门开关（Local Pass-Gate Switch）划分为 4–16 个独立子段（每段 1 KB–4 KB），同时将下方页缓冲器分组供电。主机发来 512B/1KB 小读时，仅闭合目标子段开关、仅预充对应位线并开启该段感测放大器，其余 85%–93% 子阵列保持休眠——同步实现“有效颗粒度细化 4×–16×”与“单次读动态功耗骤降 50%–75%”。"),
    bullet("细粒度机制 2 · 短码字与分层级联 ECC（Hierarchical Short-Codeword ECC）：", "打破 4 KB 大码字垄断：（a）在原始误码率极低的 SLC/XL-FLASH 上，直接使用 512B–1KB 轻量级 BCH 或极短块长 LDPC，实现“读 512B 即独立纠错、零额外搬运”；（b）在误码率较高的 TLC/QLC 上，设计“两级分层 ECC”——平时每个 2 KB 子块自带独立硬判决纠错码直接快速返回，仅在极少数寿命末期硬判决失败时，才触发跨全页的联合软判决兜底，兼顾高可靠性与细粒度低时延。"),
    bullet("细粒度机制 3 · 读写颗粒度物理与系统解耦（Write-Coalesced, Read-Fine-Grained）：", "闪存物理特性决定“写小块极其伤盘（高 WAF）、读小块只要阵列支持则很划算”。因此最佳设计范式是“读写解耦”：写路径在 PLP 非易失缓冲（MRAM/SLC）中凑齐 16 KB–256 KB 大块（GroupWrite）顺畅写盘，确保 WAF ≤ 1.1×；读路径则绕开大页枷锁，直接按 512B–2KB 子页精准抽读。"),
    bullet("细粒度机制 4 · 64B 缓存行底座 + NVMe Row-Read 变长行读协议：", f"为进一步对接 CPU/GPU 64B 缓存行与 Engram/AgentFS 多路离散小行读取，在 CBA 底座或控制器内嵌 64B–2KB 细粒度 SRAM 行缓存（支持 CXL.mem 64B 直访），并在 NVMe 协议层扩展变长行读与片上多哈希聚包命令（Scatter-Gather Row-Read），把数十次 512B 随机查表压成一次高效 PCIe/CXL 事务 {C('engram_strata','agent_fs')}。"),

    h3("6.4 四大介质形态（QLC / TLC / SLC / XL-FLASH）差异化改进路线全景拆解"),
    p(
        "不同介质的比特密度与物理余量差异巨大，绝不能“一刀切”照搬同一套改造方案。图 4 用直观物理图景串联了上述理论与四级介质演进阶梯，表 4 则给出 QLC、TLC、SLC 与 XL-FLASH 各自的理论边界、精准改造手段与 2030 年量化目标："
    ),
    fig_caption("图 4 面向初学者直观图解闪存读时延（Vth 水位比对 + RC 延迟公式）与细粒度感测原理，并给出 QLC → TLC → SLC → XL-FLASH 四级介质的差异化改造阶梯。"),

    bullet("① QLC（4-bit/cell）——守住 PB 级极致密度，以“快页分级 + 分层子块 ECC + 近存过滤”间接降延细粒度：", "QLC 的 16 档水位物理决定了其裸 tR 不可能压至几微秒，强行堆砌超短位线与 512B 短码 ECC 会彻底毁掉其低成本核心优势。正确改进路径是：（a）降延侧采用“快页分级映射（热索引进 Lower 快页）+ 动态读电压漂移校准（减少 Retry）+ 硬件 P/E 挂起 + 大容量 pSLC 写吸收层”，将裸 tR 由 100–160 µs 优化至 65–90 µs、混载 P99.9 压进 250–400 µs；（b）细粒度侧采用“2–4 KB 分层子块硬判决 ECC + 通道级近存 Top-K 过滤（只传命中 Token）”，无需牺牲比特密度即可把系统级有效 RAF 从 16× 降至 2×–4×。"),
    bullet("② TLC（3-bit/cell）——AI 确定性主力盘，主攻“100–200 µs 混载 SLA + 2 KB 子页感测”：", f"作为数据中心绝对主力，TLC 需在成本与确定性间取得黄金平衡：（a）降延侧依托 CBA 16–32 Plane 缩短字线并引入双边驱动，把裸 tR 从 45–65 µs 压至 25–35 µs；搭配弹性短保持期区（tPROG 降 35%）、标配 PLP 写日志（根治如华为 HWE72P453T8L007N 等无易失写缓存盘同步写尾延 {C('huawei_300p')}）与亚微秒 P/E 挂起，将 70/30 混载 P99.9 牢牢锁入 100–200 µs；（b）细粒度侧部署“2 KB 分段位线局部感测 + 2 KB 独立硬判决 LDPC 子码字”，彻底淘汰 512B 读改写模拟开销，将有效 RAF 压至 ≤ 1.5×。"),
    bullet("③ 标准 SLC（1-bit/cell）——摆脱 pSLC 寄生负担，打造“6–10 µs + 1 KB 子页”高并发基底：", "目前市面大量“SLC 盘”实为用 TLC 阵列只写 1 bit 的伪 SLC（pSLC），虽降至 1 次 Vref 比对，但仍背负 TLC 超长位线的高 RC 电容，裸 tR 徘徊在 15–25 µs。真正面向下一代的改进是设计独立中等短位线 SLC 阵列 + 16–32 Plane 并发 + 低 Vpass 抗 10⁹ 热读偏压，将裸 tR 压至 6–10 µs；并利用 1-bit 极低原生误码率直接匹配 1 KB 短码 BCH/LDPC 与 1 KB 子页局部感测，成为 HBF 3D 堆叠与企业盘 PLP 写日志池的最佳性价比基底。"),
    bullet("④ XL-FLASH（专用超低时延 SLC）——逼近 1.5–2.0 µs 物理极限与 512B 缓存行级直读：", f"Kioxia 第三代 XL-FLASH 已靠短位线、16 Plane 与 4 KB 小页将裸 tR 推至 3 µs 里程碑 {C('kioxia_xl3')}。下一代继续突破的瓶颈已转向字线斜坡建立、感测放大器判决速度与 ECC 译码延迟：通过 CBA 下置更密子区块双边驱动 + 超短位线 + 32–64 Plane 架构 + 单周期硬件短码译码，将裸 tR 下探至 1.5–2.0 µs 物理前沿；访存颗粒度进一步切分为 512B–1KB 原生 Sub-Page 局部感测并与 512B 极短码字 ECC 一一对应，叠加控制器片上 64B CXL.mem 缓存与 Engram 多哈希聚包引擎，达成热命中 ≤ 180–250 ns、未命中混载 P99.9 ≤ 20–35 µs 与小粒度 RAF ≈ 1.0–1.2× 的准内存级体验。"),

    tbl_title("表 4：QLC、TLC、SLC 与 XL-FLASH 降低时延与细化访存颗粒度的理论约束、设计方案与 2030 目标全景对比"),
    std_table([
        ["介质类型", "核心物理约束（初学者速览）", "降时延核心技术设计", "细化访存颗粒度设计", "2026 基准 → 2030 演进目标", "面积/成本代价与最优定位"],
        ["QLC\n(4-bit/cell)", "16 档水位、最多 15 次 Vref；间隔极窄易 Retry；强依赖长码 LDPC", "快页分级放置热索引；读电压动态校准防 Retry；硬件 P/E 挂起 + pSLC 写缓冲", "2–4 KB 分层子块硬判决 ECC + 全页软判决兜底；通道级近存过滤等效降 RAF", "tR: 100–160µs → 65–90µs\n混载 P99.9: 250–400µs\n有效粒度: 16KB → 2–4KB", "代价极低（<5% 面积增）；PB 级冷语料、冷 Prefix 归档、Checkpoint"],
        ["TLC\n(3-bit/cell)", "8 档水位（1-3-3 映射）；tPROG 长（600–900µs）；混写易爆 GC 长尾", "CBA 16–32 Plane 双边驱动；弹性短保持期降 tPROG 35%；PLP 非易失日志 + 亚微秒挂起", "2 KB 分段位线局部感测 + 2 KB 独立硬判决 LDPC 子码字；写侧 GroupWrite 解耦", "tR: 45–65µs → 25–35µs\n混载 P99.9 ≤ 100–200µs\n有效粒度: 4KB → 2KB（RAF≤1.5×）", "代价适中（~8–12% 面积增）；AI-Capacity 确定性主力盘"],
        ["标准 SLC\n(1-bit/cell)", "仅 2 档水位 1 次 Vref；但传统 pSLC 借用 TLC 长位线，RC 电容高", "独立短位线 SLC 阵列（摆脱 pSLC）；16–32 Plane；10⁹ 抗读干扰偏压；读绝对抢占", "利用低误码率原生配 1 KB 短码 BCH/LDPC + 1 KB 子页局部感测（省电 60%+）", "tR: 15–25µs → 6–10µs\n混载 P99.9 ≤ 50–80µs\n有效粒度: 4KB → 1KB 子页", "成本约为 TLC 3–4×；HBF 3D 堆叠基底、企业盘 PLP 写日志池"],
        ["XL-FLASH\n(超低延 SLC)", "Gen3 已达 3 µs；剩余瓶颈为字线斜坡建立、感测判决与 ECC 译码时间", "超短子区块位线 + CBA 32–64 Plane 双边驱动 + 单周期硬件短码译码 + CXL 64B 缓存", "512B–1KB 原生 Sub-Page 局部感测 + 512B 极短码 ECC 一一对应 + 片上哈希行聚包", "tR: 3–5µs → 1.5–2.0µs\n混载 P99.9 ≤ 20–35µs\n有效粒度: 4KB → 512B（RAF≤1.2×）", "成本约为 TLC 5–8×（仍远低于 DRAM）；AI-SCM、活跃 KV、Engram 热表"],
    ], font_size=7.9),

    # ==========================================================================
    # Chapter 7: 6 AI Objects Mapping & 2027-2030 Product Roadmap
    # ==========================================================================
    h2("7. 六大 AI 存储对象落位与 2027–2030 产品形态演进路线"),

    h3("7.1 六大 AI 存储对象与八大硬件改进特性精准映射"),
    p(
        "图 5 与表 5 将上述推导出的四类介质需求与 L1–L5 硬件特性映射回六大 AI 存储对象，明确每个场景的 P0 级必选改进组合与量化收益："
    ),
    fig_caption("图 5 以热力矩阵展示六大 AI 存储对象对下一代 SSD 八大硬件改进方向的优先级差异，清晰界定不同场景的 P0 瓶颈。"),

    tbl_title("表 5：六大 AI 存储对象专属的介质需求落位、P0 硬件组合与系统收益预估"),
    std_table([
        ["AI 存储对象", "主导挑战与负载特征", "首选介质需求类别", "必选硬件改进组合（P0 级）", "预期系统级收益"],
        ["① 模型权重 / MoE 专家\n(ZeRO / FlexGen / FLINT)", "带宽墙、Plane 倾斜、热点专家 10⁹ 读干扰", "类别 II（HBF 高带宽）+\n类别 IV（权重共享池）", "64–96 Plane 并发 + 双缓冲 SRAM + 抗 10⁹ 读干扰偏压 + GPU 直通 + 指数位无损压缩", "单卡承载 8×–16× 参数量，MoE 专家换入时延完全隐藏"],
        ["② 活跃 KV Cache\n(Beluga / CXL-PNM / NVLLM)", "日写百 TB 杀盘、混合 P99.9 违约、逐 Token 同步", "类别 I（AI-SCM）+\n类别 IV（CXL 弹性 KV 池）", "亚微秒 P/E 挂起 + 弹性短保持期高 P/E + FDP 零 GC + gio_uring/CXL.mem + 指数位压缩", "混载 P99.9 ≤ 35 µs；写寿命升 3×–5×；有效容量扩 1.5×"],
        ["③ Prefix Cache / 共享 KV\n(SolidAttention / MiniMax-M4)", "跨节点高冗余、TTFT 敏感、公共前缀热读干扰", "类别 IV（跨节点共享池）+\n类别 I/III 冷热分层", "CXL 3.1 多主机共享只读页零拷贝 + 抗 10⁹ 读干扰 + AI 非对称 ECC + FDP 冷热分离", "TTFT 降 60%–85%；消除多机副本冗余与读干扰尾延雪崩"],
        ["④ 冷 KV / Attention 状态\n(Tutti / InstAttention / HiFC)", "百万 Token 稀疏扫读、>90% 无效 Token 堵死总线", "类别 II（HBF 盘）+\n类别 III（带近存过滤 SSD）", "通道级近存向量内积 Top-K 粗筛 + NandMmap 无倾斜并发读 + 位级无损压缩", "无效搬运流量缩减 5×–10×，长上下文解码吞吐升 3×–6×"],
        ["⑤ Agent 文件系统记忆\n(AgentFS / SMFS)", "海量小文件版本写、POSIX 元数据 4–10× 写放大", "类别 I（元数据/WAL）+\n类别 III（FDP 长期记忆）", "512B/1KB Sub-Page 细粒度读写 + PLP 非易失日志 + 片上目录索引卸载 + FDP 版本隔离", "小文件/元数据 WAF 降至 ≤ 1.2×；多步调用尾延降 70%"],
        ["⑥ N-gram / Engram 表\n(DeepSeek Engram / Strata)", "64B–2KB 随机行读放大、高频词表热读、异步预取红线", "类别 I（高频词表）+\n类别 II/Row-SSD（全量表）", "512B–1KB Sub-Page 按行直读 + 1.5–2 µs 超低 tR + 片上哈希聚包 + 抗 10⁹ 读干扰", "读放大 RAF 从 16× 降至 ≤ 1.5×；单机零降速挂载百 GB 表"],
    ]),

    h3("7.2 三大盘形态 + 跨节点池化层演进路线（含华为 HWE72P453T8L007N 升级清单）"),
    p(
        f"落地至可采购硬件形态，四类介质需求在 2027–2030 年具体化为三大专用盘形态（图 6 与表 6）加跨节点 CXL 3.1/4.0 共享池化层。特别针对当前 2026 企业级代表——华为 3.84 TB PCIe 5.0 TLC 盘（HWE72P453T8L007N：无易失写缓存、默认 512B LBA、25W–9W 九档功耗、83°C/85°C 温控）{C('huawei_300p')}，下一代形态 C（AI-Capacity 确定性大容量盘）必须落实六项针对性升级：（1）标配 PLP 电容 + MRAM/SLC 非易失写日志根治无写缓存同步写尾延；（2）原生 4KB/16KB 对齐 + 硬件强制 FDP 多流隔离将 WAF_dev 压至 ≤ 1.15×；（3）硬件 P/E 挂起将 70/30 混载 P99.9 从 600–2,500+ µs 锁入 100–200 µs；（4）片上集成指数位无损压缩与可选过滤协处理器；（5）将静态 9 档功耗升级为 80°C+“保读限写”热稳态策略取代 83°C 断崖降频；（6）支持弹性短保持期写分区与 NVMe-oF/CXL 池化 QoS 隔离，为高写频 AI 缓存延寿 3×。"
    ),
    fig_caption("图 6 量化展示了 2026 基准盘向 2030 年下一代三大专用盘形态（协同跨节点池化层）在时延、有效带宽、粒度、写放大及能效维度的演进目标。"),

    tbl_title("表 6：2026 基准盘 vs. 2028–2030 下一代三大盘形态与池化共享层量化规格对标矩阵"),
    std_table([
        ["核心规格维度", "2026 基准盘\n（如华为 300P Gen5 TLC）", "形态 A：AI-SCM 超低时延盘\n（对应需求类别 I）", "形态 B：HBF 高带宽内存盘\n（对应需求类别 II）", "形态 C：AI-Capacity 确定性盘\n（对应需求类别 III）", "池化层：CXL/Fabric 共享池\n（对应需求类别 IV）"],
        ["介质与形态", "200–300L TLC（4–8 Plane）", "XL-FLASH Gen3+ / Z-NAND（32–64 Plane）", "8–16 Die 3D 堆叠 SLC/MLC（64–96 Plane）", "350–500L+ TLC/QLC（16–32 Plane）", "CXL 3.1/4.0 Switch + 异构介质切片池"],
        ["互联与协议", "PCIe 5.0 x4 NVMe 2.0", "PCIe 6/7 + CXL 3.1+ 双模 + gio_uring", "硅中介层直连 / 近 GPU 封装高速互联", "PCIe 6/7 NVMe 2.1+（FDP+Row-Read）", "CXL.mem 多主机共享 + GPUDirect Load-Store"],
        ["tR / 混载 P99.9", "45–65 µs / 600–2,500+ µs", "1.5–2.0 µs / ≤ 20–35 µs", "3–5 µs / 预取隐藏亚微秒等效吞吐", "25–35 µs / ≤ 100–200 µs", "池化热命中 ≤ 180–250 ns；零拷贝扇出"],
        ["有效带宽 / 利用率", "10–14 GB/s / ~55%", "24–40 GB/s / ≥ 85%", "1.6–2.4 TB/s 单栈 / ≥ 85%", "28–56 GB/s / ≥ 85%", "多节点聚合 TB/s 级 / 池化利用率 ≥ 80%"],
        ["粒度 / RAF / WAF", "4KB / 4–16× / WAF 2.5–4×", "512B–1KB / ≤1.2× / ≤1.05×", "2–4KB（256KB 组）/ ~1.05×", "2–4KB + FDP / ≤1.5× / ≤1.15×", "64B 缓存行 + 块切片 / 跨机零冗余"],
        ["寿命、稳定与热控", "1–3 DWPD / 10⁶ 读干扰 / 83°C 降频", "60–100 DWPD / ≥10⁹ 读干扰 / PLP 日志", "弹性高 P/E / ≥10⁹ 权重热读 / 非对称 ECC", "弹性分区 3× 增益 / ≥10⁸ 读干扰 / 保读限写", "硬件多租户隔离 NNI<5% + 跨机热点迁移"],
    ], font_size=7.9),

    # ==========================================================================
    # Chapter 8: Trade-offs, Phased Milestones & Conclusion
    # ==========================================================================
    h2("8. 工程落地权衡（Trade-offs）、分阶段里程碑与结语"),

    h3("8.1 四大现实工程权衡"),
    bullet("权衡一：多 Plane / Sub-Page 面积税 vs. 单位容量成本。", "将 Plane 扩展至 32–96 个与子页感应会增加 15%–30% 外围感测面积，需依托 CBA 混合键合下置外围电路，并严格收敛至形态 A/B，形态 C 控制在 16–32 Plane 以守住 PB 级成本底线。"),
    bullet("权衡二：高并发/近存算力 vs. 25W/70W 散热墙。", "在 25W E1.S 封装内需靠子页局部感应降能耗、近存算子限定 < 2–3W 极简流水线，以及“保读限写”热稳态固件取代粗放 83°C 断崖降频。"),
    bullet("权衡三：AI 非对称 ECC / 近存过滤 vs. 模型精度红线。", "必须设计为“命名空间/命令级动态开关 + 精度回退护栏”，对元数据校验和与代码/数学高精度任务自动回切标准满血 LDPC。"),
    bullet("权衡四：池化共享与深度协同 vs. 避免厂商锁定。", "坚持将 Sub-4KB Row-Read、Object-Aware FDP、Read-Disturb Telemetry 与 CXL 3.1+ 多主机只读共享推入开放标准，确保 vLLM、SGLang、Strata 等生态零锁定接入。"),

    h3("8.2 分三阶段落地里程碑（2027–2030）与结语"),
    tbl_title("表 7：2027–2030 下一代 AI-Native SSD 分阶段工程落地里程碑与核心验收 KPI"),
    std_table([
        ["演进阶段", "核心攻关聚焦", "重点交付特性", "核心验收 KPI 基准"],
        ["Phase 1（2027）\n软件/固件/FDP 稳态快赢", "基于现有 Gen5 TLC 与 XL-FLASH Gen2/3 硬件，率先补齐确定性与软件栈", "原生 FDP 对象分流落地推理引擎；固件读抢占与“保读限写”热控；GPUDirect Storage 与 HBM gio_uring；早期 CXL 2.0/3.0 共享 Prefix 试点", "现役 Gen5 TLC 混载 P99.9 降 40%–60%；WAF_dev ≤ 1.25×；协议栈占比 < 20%"],
        ["Phase 2（2028–2029）\nGen6/CXL 3.1 主控与池化跃迁", "新一代 3–5 nm 主控流片，落地双模互联、PLP 写日志、近存算子与多租户池化", "PCIe 6.0 + CXL 3.1 双模商用；硬件 ≤10 µs P/E 挂起；标配 PLP 非易失日志；片上 LoomKV 熵压与 Top-K 粗筛；AI 非对称 ECC；CXL Switch 多主机共享池", "AI-SCM 混载 P99.9 ≤ 35 µs；Gen6 TLC 混载 P99.9 ≤ 150 µs；NNI_tail < 5%；冷 KV 流量减 ≥ 5×"],
        ["Phase 3（2029–2030+）\nSub-Page 介质与 HBF 封装重构", "NAND Die 物理重构与 3D 堆叠近 GPU 封装规模化量产", "1.5–2.0 µs Sub-Page（512B/1KB）XL-FLASH 量产；8–16 Die × 64–96 Plane HBF 集成至 AI 加速器；弹性保持期分区与 10⁹ 抗读干扰普及", "HBF 单栈有效带宽 ≥ 1.6–2.4 TB/s（利用率 ≥ 85%）；小粒度 RAF ≤ 1.2×；AI 存储 TCO 降 40%–65%"],
    ]),

    p(
        f"综上所述，从带宽、寿命、长尾时延、稳定性与池化五大现实挑战出发，结合大模型负载的六大本质行为 DNA，可以清晰推导出下一代 AI-Native SSD 必然告别“单一通用块盘”，走向“四类介质需求正交分化 + L1–L5 全栈协同”的新时代；而第 6 章从电荷水位、RC 平方律到分段子页感测与短码分级 ECC 的理论拆解，则为 QLC、TLC、SLC 与 XL-FLASH 各自的演进划清了物理边界与工程落点。本文全部量化锚点均与《超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12）》严格衔接 {C('survey_v12')}，可直接作为下一代主控芯片 PRD、介质规划与团队入门培训的顶层参考。"
    ),
]

# ==============================================================================
# Chapter 9: Strictly 1:1 Aligned References
# ==============================================================================
total_refs = len(ref_order)
refs_ops = [
    hr(),
    h2(f"9. 核心基石文献与参考来源（共 {total_refs} 项，与正文 1:1 严格对齐）"),
]
for idx, key in enumerate(ref_order, 1):
    refs_ops.append(ref_item(f"[{idx}]", REF_DB[key]))

refs_ops.extend([
    hr(),
    {
        "op": "append",
        "text": f"下一代 AI-Native SSD 演进白皮书 v2.1（2027–2030）  •  含第 6 章 QLC/TLC/SLC/XL-FLASH 降延与细粒度理论设计专题  •  7 表 6 图 + {total_refs} 项严格对齐文献（2026 年 12 月）",
        "alignment": "CENTER",
        "font_size": 8.0,
        "text_color": "#9aa0a6",
        "italic": True,
        "space_above": 4,
    },
])

ops = body_ops + refs_ops

# ==============================================================================
# Strict Automated Audit Assertions
# ==============================================================================
tables = [o for o in ops if o["op"] == "insert-table"]
assert len(tables) == 7, f"Expected 7 tables, got {len(tables)}"

cited_nums = set()
for o in body_ops:
    txt = o.get("text", "")
    if "runs" in o:
        txt += "".join(r.get("text", "") for r in o["runs"])
    if o.get("op") == "insert-table":
        txt += " ".join(" ".join(row) for row in o["table_data"])
    for m in re.finditer(r"\[(\d+(?:[–,]\s*\d+)*)\]", txt):
        inner = m.group(1)
        for seg in inner.split(","):
            seg = seg.strip()
            if "–" in seg:
                a, b = [int(x) for x in seg.split("–")]
                for k in range(a, b + 1):
                    cited_nums.add(k)
            else:
                cited_nums.add(int(seg))

defined_nums = set(range(1, total_refs + 1))
assert cited_nums == defined_nums, (
    f"Citation mismatch! Missing: {sorted(defined_nums - cited_nums)}, Extra: {sorted(cited_nums - defined_nums)}"
)

for o in ops:
    t = o.get("text", "") + "".join(r.get("text", "") for r in o.get("runs", []))
    if o.get("op") == "insert-table":
        t += " ".join(" ".join(row) for row in o["table_data"])
    assert "**" not in t and "`" not in t, f"Stray Markdown found: {t[:120]}"

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ops, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: Wrote {len(ops)} ops ({len(tables)} tables, {total_refs} strictly aligned refs) to {OUT_JSON}")
for o in ops:
    if o.get("op") == "heading" and o.get("level") == "2":
        print("  H2:", o["text"])
