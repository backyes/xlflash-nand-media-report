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
    "huawei_300p": "Huawei OceanDisk 300P Series NVMe 2.0 Gen5 TLC SSD (HWE72P453T8L007N, VID 0x19e5, 3.84 TB, 512B/4KB LBA, No Volatile Write Cache), 2026.",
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
    "cxl_suite": "Samsung LLM KV Cache Storage Using CXL Memory (IEEE Computer '26); Adaptive CXL KV Scheduling (INFOCOM '26); Composable CXL Memory (arXiv:2609.10790, 2026).",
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
    # Format consecutive ranges cleanly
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
# Google Docs Styling Helpers (Clean Survey/Whitepaper Theme)
# ==============================================================================
def h1(text):
    return {
        "op": "heading",
        "text": text,
        "level": "1",
        "font_family": "Roboto",
        "font_size": 19,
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
        "font_size": 14.5,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 14,
        "space_below": 6,
    }

def h3(text):
    return {
        "op": "heading",
        "text": text,
        "level": "3",
        "font_family": "Roboto",
        "font_size": 12,
        "bold": True,
        "text_color": "#1a73e8",
        "space_above": 10,
        "space_below": 4,
    }

def p(text, space_below=6, **kw):
    d = {"op": "append", "text": text, "space_below": space_below}
    d.update(kw)
    return d

def callout(label, body, bg="#e8f0fe", label_color="#065A82", font_size=10):
    return {
        "op": "rich-text",
        "paragraph_bg_color": bg,
        "font_size": font_size,
        "space_above": 5,
        "space_below": 9,
        "runs": [
            {"text": label, "bold": True, "text_color": label_color, "font_family": "Roboto"},
            {"text": body, "bold": False, "text_color": "#202124", "font_family": "Roboto"},
        ],
    }

def bullet(lead, body, space_below=3.5):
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

def fig_caption(text):
    return {
        "op": "append",
        "text": text,
        "font_size": 9.5,
        "italic": True,
        "text_color": "#5f6368",
        "space_above": 4,
        "space_below": 8,
    }

def tbl_title(text):
    return {
        "op": "append",
        "text": text,
        "font_size": 10.5,
        "bold": True,
        "text_color": "#065A82",
        "space_above": 8,
        "space_below": 3,
    }

def table(rows, header_bg="#065A82", header_fg="#FFFFFF"):
    return {
        "op": "insert-table",
        "table_data": rows,
        "header_bg_color": header_bg,
        "header_text_color": header_fg,
        "font_size": 8.8,
        "border_color": "#DADCE0",
    }

def hr():
    return {"op": "horizontal-rule"}

def ref_item(tag, text):
    return {
        "op": "rich-text",
        "font_size": 9.2,
        "space_above": 1,
        "space_below": 2,
        "runs": [
            {"text": tag + " ", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": text, "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    }

# ==============================================================================
# Build Whitepaper Body
# ==============================================================================
body_ops = [
    h1("下一代 AI-Native SSD 演进白皮书：系统新思维、核心技术指标重构与全栈改进路线图（2027–2030）"),
    p(
        "面向存储系统架构师、SSD 控制器研发团队与 AI 基础设施规划者的顶层演进建议  •  综合基线：Survey v12（51 页 / 56 篇文献 / 商用盘实案）  •  2026 年 12 月",
        font_size=9.5,
        italic=True,
        text_color="#5f6368",
        space_below=8,
    ),
    hr(),

    # Abstract / Executive Summary
    h2("摘要（Executive Summary）"),
    p(
        f"过去十五年，固态硬盘（SSD）沿着“堆叠层数增长 → 接口带宽翻倍 → 单比特成本下降”的经典路线完成了对机械硬盘的替代 {C('survey_v12')}。然而，在大模型推理（KV Cache 卸载、Prefix 共享、MoE 专家按需加载、百万 Token 冷上下文检索、Agent 文件系统记忆与 Engram 稀疏查表）以及金融/数据库超低时延交易负载的双重冲击下，传统以“峰值顺序带宽、纯读满队列 IOPS、空盘均值时延、刚性 DWPD 与静态 $/GB”为核心的通用 SSD 评估与设计范式正面临结构性失效。"
    ),
    p(
        f"本文综合前期《超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12）》的底层物理剖析（Kioxia 3 µs 第三代 XL-FLASH、Samsung Z-NAND、HBF 高带宽闪存）{C('kioxia_xl3')}、企业级 PCIe 5.0 商用盘实测痛点（如华为 HWE72P453T8L007N 无易失写缓存与混合负载长尾）{C('huawei_300p')} 以及 56 篇学术前沿成果，跳出单一器件微调的局部视角，提出重构下一代 AI-Native SSD 的五大“系统新思维”，系统定义 8 大类 24 项面向未来的核心技术指标体系，给出 L1 介质物理层至 L5 跨介质编排层的全栈指标改进思路，并规划 2027–2030 年三分化产品形态（AI-SCM 超低时延盘、HBF 高带宽内存盘、AI-Capacity 确定性大容量盘）的量化演进与工程落地路线。"
    ),
    callout(
        "核心战略判断：",
        "下一代 SSD 不再是挂载在 PCIe 末端、被动响应 4KB LBA 读写的“慢速块外设”，而必须演进为“语义可感知、粒度可伸缩、长尾确定性、支持近存过滤且与 HBM/CXL 深度融合的 AI 内存层级核心成员”。未来四年，“一颗通用 TLC SSD 打天下”的时代将终结，系统架构的胜负取决于跨介质-控制器-协议-AI 算法的五层协同效率。",
        bg="#e8f0fe",
        label_color="#065A82",
    ),

    # ==========================================================================
    # Section 1
    # ==========================================================================
    h2("1. 困局诊断：传统 SSD 范式为何在 AI 与超低时延时代结构性失效？"),

    h3("1.1 五大“旧指标幻觉”与规格口径失真"),
    p(
        f"前期基线调研揭示了一个尖锐的行业悖论：过去十年 SSD 顺序带宽跃升超 25 倍（从 SATA 0.55 GB/s 至 PCIe 5.0 14+ GB/s），但主流 TLC 介质的裸读时延 tR 仅维持在 45–65 µs，且在真实 AI 与混合事务负载下，系统有效带宽利用率与 P99.9 尾时延远逊于规格书标称 {C('survey_v12')}。根源在于行业长期沿用的五大传统指标存在严重“口径幻觉”："
    ),
    bullet("幻觉一：以“纯读 QD1 均值时延”掩盖混合负载长尾崩塌。", f"主流 Gen5 TLC 商用盘规格书常标注 65–80 µs 均值读时延，但在真实 70/30 读写混合负载与高队列深度下，受写入编程（tPROG 600–900 µs）、块擦除（tBERS 3–10 ms）与后台垃圾回收（GC）阻断，P99.9 尾时延普遍劣化至 600–3,000+ µs，抖动超过 10–40 倍 {C('survey_v12','gandalf')}。"),
    bullet("幻觉二：以“PCIe 总线标称带宽”掩盖内部 Plane 倾斜损失。", f"即便堆砌至 14–28 GB/s 总线带宽或 HBF 级 768 GB/s–4.8 TB/s 理论核心带宽，FlashAccel 实证表明，动态 KV Cache 随机放置引发的“球入箱（Balls-into-Bins）”倾斜效应会令最大负载 Plane 超出均值 52%，白白吞噬一半以上有效并发带宽 {C('flashaccel_loom')}。"),
    bullet("幻觉三：以“4KB 满队列 IOPS”掩盖 64B–2KB 细粒度读放大。", f"传统 NAND 物理页已膨胀至 16 KB，逻辑扇区止步于 4 KB（部分 512B 仅靠控制器读改写模拟）。面对 DeepSeek Engram 64B–2KB 稀疏行查表、MoE 神经元激活或 AgentFS 小文件元数据读取，单次有效载荷引发 4×–32× 读放大（RAF），总线带宽瞬间被无效字节填满 {C('llm_flash','agent_fs','engram_strata')}。"),
    bullet("幻觉四：以“统一 1–3 DWPD 与 10 年数据保持期”错配 AI 极化读写模式。", f"大模型负载呈现极端两极分化：一边是推理集群 KV Cache 日写入量动辄数十至数百 TB（瞬态数据仅需留存数分钟至数小时，却被迫承担 10 年保持期的高电压编程磨损与高 WAF“杀盘”）{C('hifc_hotcold')}；另一边是共享 Prefix、热点 MoE 专家与 Engram 高频词表几乎只读不写，却承受 10⁸–10⁹ 次超高频热读，引爆读干扰（Read Disturb）雪崩与 Read Retry 时延毛刺 {C('read_disturb')}。"),
    bullet("幻觉五：以“静态 $/GB”掩盖系统级 AI 服务 TCO。", f"仅看单位容量采购价，QLC/TLC 看似碾压 XL-FLASH 与 CXL 内存；但一旦计入 GPU 因等待 KV 卸载导致的算力空转（H200/B200 每秒空转成本远超闪存折旧），以及全量搬运冷 KV 耗尽 PCIe 通道的隐性代价，缺乏确定性时延与近存过滤能力的“廉价盘”反而推高单位 Token 生成成本（$/1k Tokens）{C('survey_v12','instattn')}。"),

    h3("1.2 从商用盘实案与学术前沿提炼的六大底层硬瓶颈"),
    p(
        f"对照商业落地的具体硬件样本——例如华为 PCIe 5.0 3.84 TB 企业级 TLC 盘（HWE72P453T8L007N，NVMe 2.0，9 档 25W–9W 功耗，无易失写缓存，默认 512B 逻辑块）{C('huawei_300p')} 与 Kioxia XL-FLASH {C('kioxia_xl3')}，叠加 56 篇学术研究，可精准锁定阻碍下一代 SSD 跨越代际门槛的六大硬瓶颈："
    ),
    tbl_title("表 1：传统通用 SSD 指标口径与 AI/超低时延系统真实瓶颈的六维错配对照表"),
    table([
        ["错配维度", "传统 SSD 设计假设与标称口径", "AI / 超低时延真实系统瓶颈（Survey v12 实证）", "对上层业务的直接杀伤"],
        ["时延确定性", "关注 QD1 纯读平均时延（~70 µs）；后台 GC 与写入无硬隔离", "混合负载下 tPROG/tBERS 阻断读；无易失写缓存盘（如 HWE72P453T8L007N）小随机写同步落盘诱发 P99.9 飙升", "LLM 逐 Token 解码卡顿（TPOT 违约）；多路查询木桶效应放大至毫秒级"],
        ["并行与带宽", "标称大块顺序峰值（14 GB/s）与满队随机 IOPS", "随机 KV 与稀疏加载触发 Plane 倾斜（损失 ~52% 有效带宽）；512B LBA 模拟读写放大控制器开销", "GPU 计算单元“饿死”；集群有效吞吐远低于硬件理论上限"],
        ["访问粒度", "物理页 16 KB、最小感应 4 KB、擦除块 16–64 MB", "Engram 稀疏表按行读取（0.5–2 KB）、AgentFS 小文件版本更新承受 4×–32× 读写放大", "PCIe 链路与内部通道被无效填充数据占满，功耗白白浪费"],
        ["写寿命与写放大", "默认静态冷热比例与 10 年数据保持期，依赖设备端盲目 GC", "KV Cache 持续高频落盘叠加冷热混写，WAF 飙升至 2.5–4.0×，标准 1 DWPD 盘数月内耗尽寿命", "高频率换盘推高运维 TCO，且寿命末期写时延剧烈恶化"],
        ["读干扰与纠错", "假设读频远低于写频，依赖 Read Retry + LDPC 软判决兜底", "热门模型权重、Prefix 与 Engram 头承受 10⁸+ 次热读引爆读干扰；单次 Read Retry 令时延暴涨 5×–20×", "触发突发 P99.99 尖刺，且高精度重读对低位宽 AI 尾数毫无必要"],
        ["主机协议与搬运", "CPU 驱动内核块栈（NVMe/POSIX）中转拷贝，存储纯被动搬运", "内核中断、Host DRAM 拷贝与非抢占 GPU I/O 核吞噬 30%–50% 端到端时延；冷 KV 全量回传浪费 >90% 带宽", "单机无法突破 20–50 µs 端到端红线，PCIe 成为多卡集群死锁点"],
    ]),

    # ==========================================================================
    # Section 2
    # ==========================================================================
    h2("2. 系统新思维：重构下一代 SSD 的五大架构范式跃迁"),
    p(
        "解决上述六大硬瓶颈，绝不能停留在“将 3D NAND 从 300 层堆到 500 层”或“把 PCIe 5.0 换成 PCIe 6.0”的线性惯性思维。必须从系统工程全局出发，完成从“孤立块设备（Block Device）”到“AI-Native 协同内存层级（AI-Native Memory Tier）”的五大架构范式跃迁："
    ),
    bullet("新思维一：从“固定块黑盒”走向“对象语义化与多粒度可寻址内存层”。", f"彻底打破 FTL 层的语义黑墙。让上层 AI 框架直接向 SSD 传递对象类型（权重、活跃 KV、共享 Prefix、Agent 日志、Engram 词表）与生命周期提示（Retention Hint），配合 NVMe FDP 硬件流隔离 {C('nvme_fdp')} 与 Sub-Page（512B/1KB/2KB）细粒度感应，实现“大块流式吞吐”与“小粒度按行直读”双轨原生支持。"),
    bullet("新思维二：从“均值标称竞赛”走向“混合负载确定性长尾一等公民”。", f"把 70/30 混合负载下的 P99.9 / P99.99 尾时延与抖动比（P99.9/P50）确立为芯片流片与固件验收的最高优先级硬指标。通过读绝对抢占、亚微秒级写/擦除挂起恢复（P/E Suspend/Resume）、轻量非易失写缓冲（消除无易失写缓存盘同步刷盘抖动）与 GPU 硬件隔离提交环（gio_uring）{C('solidattn')}，将长尾消除在物理与微架构源头。"),
    bullet("新思维三：从“标称总线峰值”走向“无倾斜 Plane 并发与预取隐藏效率”。", f"以有效并发利用率（Effective Plane Efficiency）替代空洞的理论带宽。介质侧向 32–96 Plane 演进，控制器侧配置满足 SRAM ≥ 2 × Peak_BW × tR 的双缓冲预取池，并以轮转跨 Plane 映射（NandMmap）与组写（GroupWrite）从数学上消除 Balls-into-Bins 倾斜，将有效带宽利用率从不足 50% 拉升至 85% 以上 {C('flashaccel_loom')}。"),
    bullet("新思维四：从“刚性统一可靠性”走向“读写极化弹性寿命 + AI 位级容错协同”。", f"放弃“所有数据同等对待”的保守冗余。在物理与固件层划分“瞬态高写区”（主动将保持期从 10 年放宽至天/周级，换取低编程电压、低 tPROG 与 3×–5× P/E 寿命增益）与“超高频只读区”（专用低读干扰偏压、防电荷耦合读架构）；同时引入 AI 数值感知非对称 ECC——对浮点符号位与指数位（MSB）施加满血强 LDPC，对低熵尾数位（LSB）允许旁路高时延软判决重读 {C('read_disturb')}。"),
    bullet("新思维五：从“被动搬运外设”走向“近存过滤 + CXL/GPU 零拷贝直连协同”。", f"遵循“算力向数据靠拢、只搬运高价值比特”原则。在 SSD 控制器/HBF 逻辑底座中嵌入轻量级近存算子（指数位无损压缩、粗粒度向量内积 Top-K 过滤、N-gram 硬件哈希聚包），并经由 PCIe P2P / GPUDirect Load-Store / CXL.mem 绕过 CPU 直连 GPU HBM，将无效搬运流量压低 5×–10× {C('instattn','beluga_cxl','engram_strata')}。"),

    fig_caption("图 1 凝练了从传统通用块存储范式向下一代 AI-Native 存储系统范式跃迁的五大核心维度及关键量化指标变化。"),

    # ==========================================================================
    # Section 3
    # ==========================================================================
    h2("3. 下一代 SSD 核心技术指标体系重构（8 大类 24 项新指标）"),
    p(
        "评估指标是指挥棒。若采购评测与芯片定义仍仅围绕“顺序 GB/s、随机 4KB IOPS、DWPD、$/GB”四项老指标，厂商就永远缺乏动力在控制器确定性、子页感应、抗读干扰与近存算子上投入硅片面积。为此，本文提出一套面向 2027–2030 下一代 SSD 的“8 大类 24 项”全栈新指标体系，并强制约定所有时延与带宽测试必须在稳态（Steady-State）与真实混合读写负载下度量："
    ),

    tbl_title("表 2：下一代 SSD 8 大类 24 项核心技术指标定义、2026 基准水位与 2028–2030 改进目标全景表"),
    table([
        ["指标大类", "核心指标项与量化口径", "2026 主流基准（TLC / XL-FLASH）", "2028–2030 下一代目标", "核心改进攻关方向"],
        ["1. 时延与确定性", "① 裸读时延 tR\n② 70/30 混合 P99.9\n③ 抖动比 J = P99.9/P50\n④ 最大写阻断 T_stall_max", "TLC: 45–65 µs / 600–2500 µs / 10–35× / >1 ms\nXL-FLASH: 3–5 µs / 80–120 µs / ~3–5× / ~50 µs", "AI-SCM: 1.5–2 µs / ≤20–35 µs / ≤1.8× / ≤5 µs\nGen6 TLC: 25–35 µs / ≤100–200 µs / ≤2.5× / ≤15 µs", "超短位线双边驱动；硬件级亚微秒 P/E 挂起恢复；读绝对抢占；无 GC 抖动隔离"],
        ["2. 有效带宽与并发", "⑤ 稳态随机有效带宽 BW_eff\n⑥ Plane 负载均衡度 η_plane\n⑦ 带宽密度（TB/s per U/Stack）", "Gen5 TLC: 8–14 GB/s / ~55% / 0.3 TB/s/U\n早期 HBF: 0.5–0.8 TB/s / ~48% / 0.8 TB/s/Stack", "Gen6/7 SSD: 28–56 GB/s / ≥85% / 1.5+ TB/s/U\nHBF Stack: 1.6–2.4 TB/s / ≥85% / 2.0 TB/s/Stack", "32–96 Plane 物理并发；双缓冲预取 SRAM ≥ 2×BW×tR；NandMmap 跨 Plane 轮转与 GroupWrite"],
        ["3. 粒度与放大控制", "⑧ 最小物理感应粒度 G_sense\n⑨ 细粒度读放大 RAF（1KB 请求）\n⑩ 设备端写放大 WAF_dev", "物理页 16 KB（最小感应 4 KB）\nRAF: 4×–16×\nWAF_dev: 2.5–4.0×（无隔离）", "AI-SCM/Row-SSD: 512B–1KB 子页感应\nRAF ≤ 1.1–1.5×\nWAF_dev ≤ 1.05–1.15×", "子页字线/位线局部充电感应；NVMe Row-Read 命令；硬件强制 FDP 对象流隔离"],
        ["4. 寿命与抗读干扰", "⑪ 弹性保持期 P/E 增益\n⑫ 读干扰上限 R_disturb_max\n⑬ 稳态 Read Retry 触发率", "刚性 10 年保持期（无增益）\nTLC 约 10⁶–10⁷ 次热读触发刷新\nRetry 率 10⁻⁴–10⁻³（寿命后期）", "短保持期写区 P/E 提升 3×–5×\n热读区 R_disturb ≥ 10⁸–10⁹ 次\nRetry 率 < 10⁻⁶", "保持期可编程写电压档位；低耦合防干扰读偏压；AI 位级非对称 ECC 旁路低位重读"],
        ["5. 协议与零拷贝", "⑭ 协议栈开销占比 O_proto\n⑮ CXL.mem 热命中时延\n⑯ GPU P2P 直通带宽效率", "传统内核 NVMe: 30%–50%\n早期 CXL-SSD: 350–600 ns\nCPU 中转拷贝损耗 ~35%", "O_proto < 15%（端到端零拷贝）\nCXL.mem 热命中 ≤ 180–250 ns\nGPU P2P 直通效率 ≥ 92%", "PCIe 6/7 + CXL 3.1/4.0 双模；GPUDirect Load-Store；HBM 内无锁 gio_uring 与 Green Context"],
        ["6. 多租户语义隔离", "⑰ 邻居干扰尾延退化 NNI_tail\n⑱ 对象级 QoS 达标率", "混部写流导致读邻居 P99.9 退化 200%–800%\n无硬件对象 QoS 保障", "NNI_tail < 5%（强写干扰下）\n多对象 SLA 达标率 ≥ 99.99%", "硬件级 FDP Placement ID + 独立 Plane/Die 池划分；写带宽整形与信用令牌调度"],
        ["7. 近存算子与压缩", "⑲ 近存过滤流量缩减比 F_filter\n⑳ AI 浮点无损压缩比 CR\n㉑ 压缩/解压附加时延 L_decomp", "通用 LZ4/Zstd 对 BF16 KV 压缩率仅 ~1.05×，且高时延\n无片上 Top-K 过滤能力", "冷 KV 过滤缩减 5×–10× 搬运流量\n指数位无损压缩 1.35×–1.60×\n流式解压附加时延 < 1 µs", "控制器集成 LoomKV 指数位熵压引擎；片上轻量内积/Top-K 过滤核；Engram 硬件哈希聚包"],
        ["8. 能效与 AI TCO", "㉒ 每瓦有效读带宽 GB/s/W\n㉓ 有效带宽单价 $/(TB/s)\n㉔ AI 服务存储分摊 $/(1k Tokens)", "Gen5 TLC (25W): ~0.55 GB/s/W\nHBM3E: ~$12,000–$18,000/TB\n缺乏 Token 级存储成本核算", "Gen6 SSD: ≥ 1.8–2.5 GB/s/W\nHBF Stack: ≥ 35–50 GB/s/W\n综合 AI 存储 TCO 下降 40%–65%", "子页局部感应降读能耗；精细电源态联动；以 HBF+SCM+TLC 阶梯替代昂贵 HBM/DRAM 扩容"],
    ]),

    # ==========================================================================
    # Section 4
    # ==========================================================================
    h2("4. 全栈指标改进思路与关键技术攻关方向（L1–L5 五层协同）"),
    p(
        "要将表 2 中的 24 项指标从愿景变为可量产芯片与系统，必须在介质物理（L1）、控制器与 FTL 微架构（L2）、片上近存算子（L3）、主机互联协议栈（L4）以及跨介质系统编排（L5）五个层面同步实施深度协同重构。"
    ),
    fig_caption("图 2 展示了下一代 AI-Native SSD 从 L1 介质物理层到 L5 六大 AI 对象跨介质编排的全栈协同架构与语义透传通路。"),

    h3("4.1 L1 介质与 Die 物理层：突破 3 µs 底线、解耦子页感应与物理分区化"),
    bullet("方向 1.1：向 1.5–2.0 µs 读时延迈进的超短位线与高速字线斜坡技术。", f"Kioxia 第三代 XL-FLASH 已将裸介质 tR 压低至 3 µs 级别 {C('kioxia_xl3')}。进一步下探的物理路径包括：采用更短的子区块位线（Short Bit-Line）进一步削减寄生电容 RC 延迟、引入字线双边协同驱动（Dual-Side WL Driver）与自适应高压斜坡预充，将字线建立（WL Ramp-up）与位线感应（BL Sensing）总耗时压缩至 1.5–2.0 µs 区间，同时避免高电压冲击引发的早期氧化层退化。"),
    bullet("方向 1.2：32–96 Plane 超高并发架构与 Sub-Page（512B/1KB/2KB）局部感应解耦。", f"彻底解耦“16 KB 物理写入页”与“最小物理读取感应粒度”。借助 CBA（CMOS directly Bonded to Array）混合键合释放的 Die 底部逻辑面积，将独立 Plane 数量从 4–16 个扩展至 32–96 个 {C('kioxia_xl3','flashaccel_loom')}，并在每个 Plane 内支持按 512B/1KB/2KB 子阵列分段开启感测放大器（Sub-Page Selective Sensing）。这不仅能把 Engram 行查表与 AgentFS 小文件读放大（RAF）从 16× 降至 1.2×，还可削减 50%–70% 的位线充放电动态功耗。"),
    bullet("方向 1.3：HBF 3D 堆叠与硅中介层近封装集成。", f"面向万亿参数模型权重与百万 Token 冷 KV，借鉴 HBM 封装范式发展高带宽闪存（HBF）：将 8–16 颗多 Plane 低时延 NAND Die 通过 TSV 与逻辑底座芯片垂直堆叠，直接通过硅中介层（Interposer）或高速近封装互联挂载于 GPU/AI 加速器旁，单栈提供 1–2 TB 容量与 1.6–2.4 TB/s 有效带宽，以 1/8–1/15 的单位容量成本补齐 HBM 容量墙 {C('flashaccel_loom','flint_hbf')}。"),
    bullet("方向 1.4：物理特性分区——“弹性保持期瞬态写区”与“10⁹ 次抗读干扰热读区”。", f"打破单一单元参数配置：支持固件按分区下发物理工作模式指令。（a）面向瞬态 KV Cache 写区，采用低步进脉冲增量（Reduced ISPP）与宽松数据保持期（从 10 年降至 7–30 天），显著减轻隧穿氧化层损伤，换取 tPROG 降低 30%–40% 与 P/E 寿命 3×–5× 跃升；（b）面向静态权重、共享 Prefix 与 Engram 高频表，启用优化的通过电压（Vpass）自适应降压与防干扰读偏压配置，将读干扰阈值提升至 10⁸–10⁹ 次热读零错误 {C('read_disturb','hifc_hotcold')}。"),

    h3("4.2 L2 控制器微架构与 FTL 固件层：消除长尾源头、Plane 倾斜与无缓存抖动"),
    bullet("方向 2.1：硬件级读绝对抢占与 ≤ 5–10 µs 亚微秒级 P/E 挂起恢复（Suspend/Resume）。", f"传统 SSD 混合负载 P99.9 失控的首要根因是 600–900 µs 的编程与数毫秒级擦除不可中断 {C('survey_v12')}。下一代控制器与 NAND Die 必须联合支持微秒级原子挂起（Program/Erase Suspend & Resume），并设置“最大连续挂起次数防饥饿计数器”，确保任意高优先级读请求在进入控制器后 ≤ 5–10 µs 内必然获得通道与 Die 执行权，将混合负载 P99.9 强行锁死在理论下界。"),
    bullet("方向 2.2：片上双缓冲预取 SRAM 与跨 Plane 无倾斜调度（NandMmap + GroupWrite）。", f"严格遵循片上缓冲容量法则 SRAM ≥ 2 × Peak_BW × tR（如 768 GB/s 与 4 µs 对应 ≥ 32 MB 级双缓冲），用硬件预取流水线完全隐藏介质感应时延；同时将软件验证有效的静态轮转跨 Plane 映射（NandMmap）与 256 KB 动态组写（GroupWrite）固化至控制器地址映射硬件引擎，将随机访问下的 Plane 有效带宽利用率由 ~48% 推高至 ≥ 85% {C('flashaccel_loom')}。"),
    bullet("方向 2.3：硬件强制 FDP 对象隔离 + 标配 PLP 轻量非易失写缓冲。", f"针对当前商用盘（如华为 HWE72P453T8L007N）因“无易失写缓存（Volatile Write Cache Not Present）”在 512B/4KB 小随机同步写下易产生高尾延的工程现实 {C('huawei_300p')}，下一代企业级 SSD 应标配掉电保护电容（PLP）叠加轻量级片上非易失写日志（MRAM / SLC 专属写缓冲池），既杜绝掉电丢数风险，又把同步随机写确认时延稳定在 10–25 µs；配合原生 NVMe FDP 多流硬件隔离，将权重、活跃 KV、Agent 日志严格分入独立 Reclaim Unit，把 WAF_dev 压低至 1.05–1.15×，彻底消除后台 GC 尾延风暴 {C('nvme_fdp')}。"),
    bullet("方向 2.4：AI 数值感知非对称 ECC 与 Read Retry 旁路机制。", f"针对大模型张量（BF16/FP8/INT4）对高位极其敏感、对最低有效位天然具备统计容错的特征，控制器 ECC 引擎应支持“按位面分层纠错（Bit-Plane Asymmetric ECC）”：将符号位与指数位（MSB）存入强 LDPC 保护页并启用多电压精确读取；对尾数低位（LSB）若硬判决失败且处于推理 SLA 红线内，直接允许旁路耗时数百微秒的软判决 Read Retry 或执行硬件掩码纠偏，在不损模型困惑度（PPL）的前提下根除 P99.99 纠错尖刺 {C('read_disturb')}。"),

    h3("4.3 L3 片上近存算子与压缩引擎层：拒绝无效比特上总线"),
    bullet("方向 3.1：流式指数位熵感知无损压缩引擎（LoomKV 硬件化）。", f"传统通用压缩算法（LZ4/Deflate）面对高随机尾数的浮点张量几乎失效。LoomKV 揭示 BF16 KV 缓存的高字节（符号+7位指数）Top-14 高频值覆盖率高达 99.81% {C('flashaccel_loom')}。下一代 SSD 控制器前端应内置硬件级位面拆解（Bit-Plane Shuffling）与定长查表熵编码流水线，在 < 1 µs 附加时延内对模型权重与 KV Cache 实现 1.35×–1.60× 确定性无损压缩，等效将单盘容量、有效带宽与写寿命同步放大约 1.5 倍。"),
    bullet("方向 3.2：通道级近存向量内积与 Top-K 注意力粗筛核。", f"借鉴 InstInfer / InstAttention 与 CXL-PNM 思想 {C('instattn','beluga_cxl')}，在 SSD 控制器各 NAND 通道汇聚点集成极轻量的 INT8/FP8 点积 MAC 阵列（面积开销 < 5% 控制器 Die）。对于百万 Token 冷 KV 检索，Host 仅下发 Query 向量与 Top-K 阈值，控制器在本地扫描 Key 摘要并仅将命中的前 5%–15% 高分 KV 块回传至 GPU，使 PCIe/CXL 搬运流量骤降 5×–10×。"),
    bullet("方向 3.3：Engram 硬件哈希行聚包与 AgentFS 元数据卸载引擎。", f"面向 DeepSeek Engram 与 Strata 揭示的“单步推理需并发读取多路稀疏 N-gram 嵌入行”模式 {C('engram_strata')}，控制器内置轻量哈希偏移计算与 Scatter-Gather 行聚包硬件，把数十个分散的 512B/1KB 小读合并为一次总线事务；面向 AgentFS 与 SMFS {C('agent_fs')}，片上提供小容量目录树/KV 索引缓存与增量追加日志合并引擎，将 POSIX 小文件写入放大从 4×–10× 降至 1.2× 以内。"),

    h3("4.4 L4 主机互联、协议栈与 GPU 直连层：斩断 CPU 中转与内核锁链"),
    bullet("方向 4.1：PCIe 6.0/7.0 + CXL 3.1/4.0 物理双模统一接口。", f"同一硬件平台支持按需协商两种数据面：面向权重与 Checkpoint 吞吐走 PCIe 6.0/7.0 NVMe 块流（单盘 28–56 GB/s）；面向活跃 KV 热区、Prefix 共享池与 Engram 高频索引走 CXL.mem 64B 缓存行直访（热命中 ≤ 180–250 ns），并经由 CXL Switch 支持跨多 GPU 节点零拷贝共享内存池化，消除多副本冗余 {C('beluga_cxl','cxl_suite')}。"),
    bullet("方向 4.2：GPUDirect Storage / Load-Store 与 HBM 内无锁 gio_uring。", f"借鉴 Beluga 与 SolidAttention 架构 {C('beluga_cxl','solidattn')}，将 SSD 提交/完成队列（SQ/CQ）与 Doorbell 直接映射至 GPU HBM，配合 GPU 硬件计算/I/O 域隔离（如 Green Context），使 GPU 推理核无需唤醒 Host CPU 即可直接发起异步非阻塞读写与预取，彻底消除操作系统中断、内核态上下文切换与主机内存二次拷贝，将协议栈开销占比压至 15% 以下。"),
    bullet("方向 4.3：NVMe 2.x+ AI 语义扩展命令集标准化。", f"推动 NVMe 协议新增四类标准化扩展：（1）Sub-4KB Row-Read 变长行读取命令（512B/1KB/2KB 对齐）；（2）Object-Aware FDP 增强标签（携带保持期等级 Retention Tier 与容错等级 ECC Tier）；（3）Near-Data Filter 轻量算子下推标准接口；（4）实时介质健康与读干扰计数遥测（Read-Disturb & Retry Telemetry），供上层调度器提前主动迁移热点页。"),

    h3("4.5 L5 系统软件与跨介质异构分层协同：打破“单盘孤岛”"),
    p(
        f"最后一层系统新思维是“去单盘化”。下一代 AI 基础设施不应孤立看待某块 SSD 的性能，而应将 GPU HBM → CXL DRAM 池 → AI-SCM（XL-FLASH/CXL-SSD）→ HBF 高带宽闪存 → AI-Capacity（FDP Gen6 TLC/QLC）编排为统一可观测、可迁移的五级异构内存/存储连续体 {C('flint_hbf','hifc_hotcold')}。借助异步计算-通信重叠预取（如 Engram 预取前层隐藏、Tutti 跨层解码调度与 MiniMax MFlashKV 混合检索）{C('tutti','minimax_m4','engram_strata')}，让每一类字节都自动停留在“满足时延 SLA 下成本最低”的精准层级。"
    ),

    # ==========================================================================
    # Section 5
    # ==========================================================================
    h2("5. 面向六大 AI 存储对象的下一代 SSD 特性精准映射"),
    p(
        "不同大模型存储对象的物理访问特征截然相反。强行用同一种 SSD 架构同时服务“高写频瞬态 KV”与“只读超高频热读 Engram 表”，必然导致严重的过设计与性能塌陷。图 3 与表 3 基于 Survey v12 的六大对象实证，给出了各对象与下一代 SSD 硬件改进方向的精准匹配矩阵。"
    ),
    fig_caption("图 3 以热力矩阵呈现六大 AI 存储对象对下一代 SSD 八大硬件能力的需求优先级，清晰揭示“高频写对象”与“超高频热读对象”的结构性分化。"),

    tbl_title("表 3：六大 AI 存储对象专属的下一代 SSD 规格建议、必选改进组合与系统收益预估"),
    table([
        ["AI 存储对象", "典型特征与核心痛点", "首选下一代 SSD 形态", "必选硬件改进组合（P0 级）", "预期系统级收益"],
        ["① 模型权重 / MoE 专家\n(ZeRO / FlexGen / FLINT)", "大块顺序或按专家突发加载；几乎只读但热点专家读频极高；受限于总线带宽", "形态 B：HBF 高带宽盘\n（或 Gen6/7 多盘直通）", "多 Plane 高并发 + 双缓冲 SRAM 预取 + 抗 10⁹ 读干扰偏压 + GPU 直通 + 指数位无损压缩", "单卡可承载 8×–16× 参数量，MoE 专家换入时延完全隐藏于计算窗口"],
        ["② 活跃 KV Cache\n(Beluga / CXL-PNM / NVLLM)", "读写高频并发、日写入百 TB 易杀盘、逐 Token 解码对 P99.9 极度敏感", "形态 A：AI-SCM / CXL-SSD\n（接续 HBM 热尾）", "亚微秒 P/E 挂起 + 弹性短保持期高 P/E 区 + FDP 零 GC 隔离 + gio_uring / CXL.mem + 指数位压缩", "混合 P99.9 ≤ 35 µs；实际写寿命提升 3×–5×；有效容量扩大 1.5×"],
        ["③ Prefix Cache / 共享 KV\n(SolidAttention / MiniMax-M4)", "跨多租户与长会话高频复用；直接决定 TTFT；公共前缀承受海量并发热读", "形态 A（热前缀）+\n形态 C（冷前缀 FDP TLC）", "CXL 跨节点池化共享 + 抗 10⁸–10⁹ 读干扰 + AI 非对称 ECC 防 Retry 尖刺 + FDP 冷热分离", "TTFT 降低 60%–85%；彻底消除热点前缀读干扰引发的尾延雪崩"],
        ["④ 冷 KV / Attention 状态\n(Tutti / InstAttention / HiFC)", "百万 Token 级超长上下文，90%+ 历史 Token 权重极低，全量回传堵死 PCIe", "形态 B：HBF 盘 +\n形态 C：带近存过滤 SSD", "通道级近存向量内积与 Top-K 粗筛引擎 + NandMmap 无倾斜并发读 + 位级无损压缩", "总线有效搬运流量缩减 5×–10×，长上下文解码吞吐提升 3×–6×"],
        ["⑤ Agent 文件系统记忆\n(AgentFS / SMFS)", "海量小文件、版本化记忆追加与目录检索；传统 4KB/POSIX 导致极高写放大", "形态 A（元数据/WAL）+\n形态 C（FDP/ZNS 长期记忆）", "512B/1KB Sub-Page 细粒度读写 + PLP 非易失写日志 + 片上目录索引卸载 + FDP 版本隔离", "元数据/小文件 WAF 从 4–10× 降至 ≤ 1.2×；多步工具调用尾延降低 70%"],
        ["⑥ N-gram / Engram 稀疏表\n(DeepSeek Engram / Strata)", "十至百 GB 静态表，单步随机按行读取 64B–2KB 嵌入；必须在异步预取窗口内返回", "形态 A（高频词表）+\n形态 B/Row-SSD（全量表）", "512B–1KB Sub-Page 按行直读 + 1.5–2 µs 超低 tR + 片上多哈希聚包 + 抗 10⁹ 读干扰 + PCIe/CXL 异步预取", "读放大 RAF 从 16× 降至 ≤ 1.5×；单机即可零降速挂载百 GB 条件记忆表"],
    ]),

    # ==========================================================================
    # Section 6
    # ==========================================================================
    h2("6. 下一代 SSD 的三分化产品形态与 2027–2030 量化演进路线图"),
    p(
        "受物理面积税（超短位线与多 Plane 必然拉低比特密度）、热功耗墙（25W E1.S / 70W AIC / 硅中介层封装）与单位容量成本的刚性制约，未来 4 年 SSD 市场将彻底告别“通用企业级 TLC 盘通吃一切”的格局，沿着“极致时延、极致带宽、确定性容量”三条正交轴分化为三大专用产品形态。"
    ),
    fig_caption("图 4 量化对比了 2026 年主流基准盘与 2030 年下一代三大分化形态 SSD 在时延、有效带宽、粒度、写放大及能效维度的演进跨度。"),

    h3("6.1 形态 A：AI-SCM 超低时延内存缓存盘（XL-FLASH Gen3+ / Z-NAND / CXL 3.1+）"),
    p(
        f"定位为 HBM/DRAM 与大容量闪存之间的“微秒级确定性护城河”。核心演进思路是不追求 60+ TB 单盘容量，而是将全部硅片预算投入极端低时延与高耐久：通过 1.5–2.0 µs 超短位线 SLC、512B/1KB Sub-Page 感应、CXL.mem + NVMe 双模接口与硬件级 P/E 亚微秒挂起，把 70/30 混合负载 P99.9 压低至 20–35 µs，提供 60–100 DWPD 持续写能力与 10⁹ 次抗读干扰保障，以约 1/8–1/12 DDR5 的单位容量成本承接活跃 KV、热点 Prefix、Engram 高频表与 AgentFS 元数据 {C('kioxia_xl3','beluga_cxl')}。"
    ),

    h3("6.2 形态 B：HBF 高带宽 AI 内存扩展盘（3D 堆叠 + 硅中介层/近 GPU 互联）"),
    p(
        f"定位为破解 GPU HBM 容量墙的“高带宽准内存池”。核心演进思路是用 8–16 Die × 64–96 Plane 垂直堆叠与逻辑底座近封装互联替代传统 PCIe 电缆，单栈实现 1–2 TB 容量与 1.6–2.4 TB/s 有效带宽；底座原生固化 32–64 MB 双缓冲 SRAM、NandMmap 无倾斜调度与 Top-K 注意力过滤/指数位解压引擎，能耗比跃升至 35–50 GB/s/W，成为万亿参数 MoE 专家库、百万 Token 冷 KV 与全量 Engram 条件记忆的标准承载层 {C('flashaccel_loom','flint_hbf')}。"
    ),

    h3("6.3 形态 C：AI-Capacity 确定性大容量盘（针对华为 HWE72P453T8L007N 等 Gen5 盘的六项升级清单）"),
    p(
        f"以 Survey v12 剖析的华为 3.84 TB Gen5 TLC 商用盘（HWE72P453T8L007N：NVMe 2.0、512B/4KB LBA、25W–9W 9 档功耗、83°C/85°C 温控、无易失写缓存）{C('huawei_300p')} 为典型 2026 企业级基准，下一代 AI-Capacity 确定性大容量盘（PCIe 6.0/7.0 FDP TLC/QLC）必须完成六项针对性架构升级，方能满足大规模 AI 数据湖、冷 Prefix 归档与 Checkpoint 高并发需求："
    ),
    bullet("升级 1：补齐 PLP 掉电保护 + 轻量非易失写缓冲（根治无写缓存同步写尾延）。", "改变无易失写缓存盘必须强制直穿 TLC 刷盘的局面，引入电容 PLP 保护的 SLC/MRAM 确定性写日志，在保持掉电零丢失承诺的同时将 4KB 同步写 P99.9 压降 5×–10×。"),
    bullet("升级 2：默认原生 4KB/16KB 对齐 + 硬件强制 NVMe FDP 多流隔离。", "淘汰历史遗留的 512B 默认格式化导致的控制器读改写开销，通过 FDP 将训练 Checkpoint、冷 KV 归档与 Agent 长期记忆隔离至独立擦除组，将 WAF_dev 从 2.5–4.0× 降至 ≤ 1.1×。"),
    bullet("升级 3：引入硬件级写/擦除挂起恢复，将混合负载 P99.9 锁入 100–200 µs SLA。", "哪怕采用高密度 3D TLC/QLC，也通过读绝对抢占与独立写平面隔离，使 70/30 混合 P99.9 告别 1–3 ms 泥潭，进入 100–200 µs 确定性区间。"),
    bullet("升级 4：片上集成指数位无损压缩 + 可选近存过滤协处理器。", "无需更改容量密度即可对 AI 浮点存储对象提供 1.4×–1.5× 有效带宽与容量增益，配合轻量过滤降低多盘聚合时的主机 PCIe Switch 拥塞。"),
    bullet("升级 5：温控/功耗档位与 AI QoS 联动（替代粗放的 83°C 断崖降频）。", "将现有 9 档（25W–9W）静态功耗状态演进为“读保底、写限速”的细粒度热节流策略——临近 80°C 时优先限流后台写/GC，死守前台读 P99.9 SLA 不崩盘。"),
    bullet("升级 6：支持弹性短保持期写分区，为高写频 AI 缓存延长 3× 实际寿命。", "允许云厂商将大容量 TLC/QLC 盘中 20%–30% 的空间声明为“7 天瞬态 KV 缓存区”，放宽保持期换取更高耐写度与更低编程时延。"),

    tbl_title("表 4：2026 基准产品 vs. 2028–2030 下一代三大分化形态 SSD 量化规格对标矩阵"),
    table([
        ["核心规格维度", "2026 基准盘（Gen5 TLC / 如华为 300P）", "形态 A：AI-SCM 超低时延盘（2028–2030）", "形态 B：HBF 高带宽内存盘（2028–2030）", "形态 C：AI-Capacity 确定性盘（2028–2030）"],
        ["介质与堆叠形态", "200–300L 3D TLC（4–8 Plane）", "XL-FLASH Gen3+ / Z-NAND SLC（32–64 Plane）", "8–16 Die 3D 堆叠 SLC/MLC（64–96 Plane）", "350–500L+ 3D TLC/QLC（16–32 Plane）"],
        ["主机接口与协议", "PCIe 5.0 x4 NVMe 2.0", "PCIe 6/7 + CXL 3.1/4.0 双模 + gio_uring", "硅中介层直连 / 近封装高速互联（近 GPU）", "PCIe 6.0/7.0 x4/x8 NVMe 2.1+（FDP+Row-Read）"],
        ["裸读 tR / 混合 P99.9", "45–65 µs / 600–2,500+ µs", "1.5–2.0 µs / ≤ 20–35 µs（抖动 ≤ 1.8×）", "3–5 µs / 预取隐藏后等效亚微秒级吞吐", "25–35 µs / ≤ 100–200 µs（抖动 ≤ 2.5×）"],
        ["有效读带宽（单盘/栈）", "10–14 GB/s（顺序）", "24–40 GB/s（高随机并发）", "1,600–2,400 GB/s（单栈，利用率 ≥ 85%）", "28–56 GB/s（持续稳态）"],
        ["最小感应粒度 / RAF", "4 KB（物理页 16 KB）/ 4–16×", "512B–1KB 子页感应 / ≤ 1.2×", "2–4 KB（块组预取 256 KB）/ ~1.05×", "2–4 KB 感应 + 4KB/16KB 对齐 / ≤ 1.5×"],
        ["写缓存与 WAF_dev", "部分盘无易失写缓存 / WAF 2.5–4.0×", "PLP + MRAM/SLC 写日志 / WAF ≤ 1.05×", "写旁路双缓冲 SRAM / GroupWrite ≤ 1.1×", "标配 PLP + 非易失日志 + FDP / WAF ≤ 1.15×"],
        ["寿命与抗读干扰", "1–3 DWPD / ~10⁶–10⁷ 读干扰", "60–100 DWPD / ≥ 10⁹ 次热读零重试", "弹性保持期高 P/E / ≥ 10⁹ 次权重热读", "弹性分区 3× 增益 / ≥ 10⁸ 次 Prefix 热读"],
        ["片上算子与能效", "无近存算子 / ~0.55 GB/s/W", "哈希行聚包 + 指数位压缩 / ≥ 1.5 GB/s/W", "Top-K 过滤 + 位面解压 / 35–50 GB/s/W", "流式熵压缩 + 可选过滤 / ≥ 1.8–2.5 GB/s/W"],
    ]),

    # ==========================================================================
    # Section 7
    # ==========================================================================
    h2("7. 工程落地权衡（Trade-offs）与分阶段演进里程碑（2027–2030）"),

    h3("7.1 必须直面的四大现实工程权衡"),
    bullet("权衡一：多 Plane / Sub-Page 面积税 vs. 单位容量成本。", "将 Plane 增至 32–96 个并支持子页感应会增加 15%–30% 的感测放大器与外围解码电路开销。破局之道在于充分借助 CBA 混合键合将外围逻辑全部叠放在存储阵列下方，并严格只在形态 A（AI-SCM）与形态 B（HBF）上追求极致 Plane 密度，而形态 C（大容量盘）控制在 16–32 Plane 以守住成本优势。"),
    bullet("权衡二：超高并发带宽 vs. 25W/70W 散热墙。", "在 E1.S/U.2 25W 功耗约束下同时拉满 PCIe 6.0/7.0、64 Plane 并发与片上近存算子极易撞上 83°C–85°C 温控红线。必须三管齐下：子页局部感应削减无用位线充电能耗、近存算子限定为极低功耗定长流水线（< 2–3W 预算），以及固件实现“热降频保读不保写”的 SLA 优先策略。"),
    bullet("权衡三：AI 非对称 ECC / 近存近似过滤 vs. 模型精度红线。", "跳过 LSB 软判决重读或片上 Top-K 粗筛若缺乏严格边界，可能在代码生成、数学推理等高精度任务上引发输出漂移。工程上必须将非对称 ECC 与近存过滤设计为“软件按命名空间/命令动态开关 + 精度回退护栏”，对敏感权重或校验和元数据自动回切标准强纠错。"),
    bullet("权衡四：垂直深度协同 vs. 避免私有生态锁定。", "若每家原厂各自封闭定义 Row-Read、近存算子或 CXL 内存池语义，将极大推高大模型推理框架（vLLM、SGLang、DeepSeek/Strata 运行时）的适配成本。唯有将对象 Hint、FDP 流隔离、Sub-Page 读与读干扰遥测推入 NVMe 与 CXL 开放标准，才能换取规模化量产红利。"),

    h3("7.2 分三阶段工程落地里程碑（Phase 1–3）"),
    p(
        "面向存储原厂、主控芯片企业与头部 AI 云厂商，建议采取“先软件与固件快赢、再主控与互联跃迁、终局介质与封装重构”的三阶段务实推进路线："
    ),
    tbl_title("表 5：2027–2030 下一代 SSD 分阶段工程落地里程碑与量化验收基准（Benchmark KPI）"),
    table([
        ["演进阶段", "核心攻关聚焦（无需等待下一代光刻即可落地 vs. 芯片迭代）", "重点交付特性", "核心验收 KPI 基准"],
        ["Phase 1（2027）\n固件、FDP 与零拷贝快赢", "基于现有 Gen5 TLC 与 XL-FLASH Gen2/3 硬件，率先打通软件栈与固件确定性", "原生 FDP 对象分流落地 vLLM/SGLang；固件读抢占与热降频保读；GPUDirect Storage 与 HBM gio_uring 接入；Strata 式行聚包软件预取", "现有 Gen5 TLC 混载 P99.9 压降 40%–60%；WAF_dev ≤ 1.25×；协议栈时延占比 < 20%"],
        ["Phase 2（2028–2029）\nGen6/CXL 3.1 主控与片上算子代际跃迁", "新一代 3–5 nm 主控芯片流片，整合硬件隔离、双模接口与轻量近存算子", "PCIe 6.0 + CXL 3.1 双模商用；硬件 ≤ 10 µs P/E 挂起恢复；PLP 非易失写日志标配；片上 LoomKV 指数位压缩与轻量 Top-K 过滤引擎；AI 非对称 ECC", "AI-SCM 混载 P99.9 ≤ 35 µs；Gen6 TLC 混载 P99.9 ≤ 150 µs；无损压缩 ≥ 1.4×；冷 KV 流量缩减 ≥ 5×"],
        ["Phase 3（2029–2030+）\n介质微缩、Sub-Page 与 HBF 封装重构", "NAND Die 物理重构与 3D 堆叠近 GPU 封装规模化量产", "1.5–2.0 µs Sub-Page（512B/1KB）XL-FLASH 量产；8–16 Die × 64–96 Plane HBF 栈集成至 AI 加速器封装；弹性保持期物理分区与 10⁹ 次抗读干扰普及", "HBF 单栈有效带宽 ≥ 1.6–2.4 TB/s（利用率 ≥ 85%）；小粒度 RAF ≤ 1.2×；AI 推理综合存储 TCO 降 40%–65%"],
    ]),

    # ==========================================================================
    # Section 8
    # ==========================================================================
    h2("8. 结语与基线文献衔接"),
    p(
        f"从 2008 年初代 SATA SSD 到 2026 年 3 µs 第三代 XL-FLASH、PCIe 5.0 商用盘与 HBF 雏形，闪存产业已完成“容量与带宽替代磁盘”的历史使命 {C('survey_v12')}。站在 2027–2030 年的门槛上，大模型推理与超低时延智能体系统正在重新定义存储的本质：下一代 SSD 的真正护城河，不再是孤立纸面参数的堆砌，而是以“五大系统新思维”为牵引、以“8 大类 24 项新指标”为标尺，在物理颗粒度、确定性长尾、无倾斜并发、弹性可靠性和近存算力五个战场实现全栈协同。本文所有量化基准与学术论据均与《超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12）》严格衔接，可供存储芯片定义（PRD）、系统架构选型及前沿研究立项直接参考。"
    ),
]

# ==============================================================================
# Build Section 9: References (Strictly 1:1 Aligned with Body Citations)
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
        "text": f"下一代 AI-Native SSD 演进白皮书（2027–2030）  •  基于 Survey v12 综合重构  •  5 张架构/规格表 + 4 张全景图 + {total_refs} 项对齐文献（2026 年 12 月）",
        "alignment": "CENTER",
        "font_size": 8.2,
        "text_color": "#9aa0a6",
        "italic": True,
        "space_above": 4,
    },
])

ops = body_ops + refs_ops

# ==============================================================================
# Automated Audits (Tables, 1:1 Citations, Zero Stray Markdown)
# ==============================================================================
tables = [o for o in ops if o["op"] == "insert-table"]
assert len(tables) == 5, f"Expected 5 tables, got {len(tables)}"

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
    assert "**" not in t and "`" not in t, f"Stray Markdown token found: {t[:120]}"

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ops, f, ensure_ascii=False, indent=2)

print(f"SUCCESS: Wrote {len(ops)} ops ({len(tables)} tables, {total_refs} strictly aligned refs) to {OUT_JSON}")
for o in ops:
    if o.get("op") == "heading" and o.get("level") == "2":
        print("  H2:", o["text"])
