"""
Build the complete Survey Paper (v17) batch JSON for Google Docs with:
- ZERO content loss across all chapters (Ch 1–17 + Appendix A)
- Strict monotonic numbering of Sections (1–17 + 附录 A), Figures (图 1–13), Tables (表 1–21 + 表 A-1)
- Automatic 1-to-1 reference citation alignment in exact order of first appearance (zero orphan or broken refs)
- Full algorithm/equation/experiment reproduction deep dives for 27+ LLM storage & NAND/CXL/HBF/Agent/Engram papers
"""
import copy
import json
import os
import re

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"
SRC_JSON = os.path.join(SCRATCH, "nand_report_batch.json")
OUT_JSON = os.path.join(SCRATCH, "nand_survey_batch.json")

src = json.load(open(SRC_JSON, encoding="utf-8"))

# ==============================================================================
# Master Reference Registry (symbolic key -> full bibliographic entry)
# Citation numbers [1]..[N] are assigned automatically in order of first appearance!
# ==============================================================================
REF_DB = {
    # --- Core NAND / XL-FLASH / Z-NAND / Benchmarks / Pricing ---
    "kouchi2020": "Kouchi et al., \"A 128-Gb 1-b/cell 96-Word-Line-Layer 3-D Flash Memory to Improve Random Read Latency With tPROG = 75 µs and tR = 4 µs,\" IEEE ISSCC / JSSC, 2020.",
    "xlflash3_2026": "Kioxia Forum / Tom's Hardware, \"Kioxia's 3rd-gen XL-Flash hits Optane-class 3-microsecond read latency with 70% higher density (ahead of 18M IOPS GP2 SSDs),\" Nov 2026.",
    "znand2026": "Samsung Electronics, \"Z-SSD SZ985 Brochure (99.999% read QoS <90 µs / 150 µs mixed)\" & FMS 2025/2026 zNAND-O / V10 BV-NAND disclosures.",
    "suspend2012": "Wu et al., \"Reducing SSD Read Latency via NAND Flash Program and Erase Suspension,\" USENIX FAST '12.",
    "tailatstore2016": "Hao et al., \"The Tail at Store: A Revelation from Millions of Hours of Disk and SSD Deployments,\" USENIX FAST '16.",
    "tinytail2017": "Yan et al., \"Tiny-Tail Flash: Near-Perfect Elimination of Garbage Collection Tail Latencies in NAND SSDs,\" USENIX FAST '17.",
    "mittos2017": "Hao et al., \"MittOS: Supporting Millisecond Tail Tolerance with Fast Rejecting SLO-Aware OS Interface,\" ACM SOSP '17.",
    "ioda2021": "Li et al., \"IODA: A Host/Device Co-Design for Strong Predictability Contract on Modern Flash Storage,\" ACM SOSP '21.",
    "rail2022": "Skourtis et al. / Klimovic et al., \"RAIL: Predictable, Low Tail Latency for NVMe Flash,\" ACM Transactions on Storage (TOS), 2021–2022.",
    "readretry2021": "Kim et al. (Mutlu Group), \"Reducing Solid-State Drive Read Latency by Optimizing Read-Retry,\" ACM ASPLOS '21.",
    "aliyun2026": "Yang et al. (Alibaba Cloud), \"The Past, the Present and the Future of Local Storage in Cloud (RISTRETTO / LATTE),\" USENIX FAST '26.",
    "fdp2026": "Lan et al. (Penn State & Samsung), \"FDP: The Data Placement Promise of Modern NVMe SSDs,\" arXiv:2610.02676v3, Dec 2026.",
    "cola2026": "COLA: \"Enabling Low-latency Reads for Flash-based SSDs via Code-Level Optimization,\" DAC '26; Micron, \"Why latency in mainstream data center SSDs matters\" & \"FDP and Latency Monitor\" technical blogs, 2024.",
    "benchmarks2026": "Commercial Benchmarks & Specs: ServeTheHome (Kioxia CM9-R Oct 2026, XD8 Dec 2026, Phison Pascari X201P Dec 2026, DapuStor X2900P Aug 2023); Tom's Hardware (Kioxia CD9P-R Dec 2026); DapuStor X5900P / R5100; Intel Optane P5800X Brief; Solidigm D7-PS1010 / D5-P5336; Kioxia FL6.",
    "pricing2026": "Market & Pricing Trackers (2025–2026): TrendForce, MemoryIndex, Silicon Analysts (NAND 1Tb TLC / 2Tb QLC Die, DDR4 EOL spot/contract inversion, DDR5 RDIMM, HBM3E/HBM4 ASP guidance, Dec 2026).",
    "huawei2026": "Huawei Enterprise, \"OceanDisk 300P Superior-Performance SSD Specifications (PCIe 5.0 × 4, NVMe 2.0, 3D TLC, 3.84 TB 1 DWPD: 14,800/8,200 MB/s, 3,000K/350K IOPS, 58/7 µs QD1, 0–83°C),\" e.huawei.com, 2026.",

    # --- Chapter 7: Tail Latency / Prefix Cache / Cold KV ---
    "solidattn2026": "Zheng et al. (SJTU IPADS), \"SolidAttention: Low-Latency SSD-based Serving on Memory-Constrained PCs,\" USENIX FAST '26 (Feb 2026).",
    "tutti2026": "Qiu, Hu, Zhang et al. (Xiamen Univ. / SJTU / HKUST), \"Tutti: Making SSD-Backed KV Cache Practical for Long-Context LLM Serving,\" arXiv:2605.03375, May 2026.",
    "janus2026": "He et al. (SJTU & Infrawaves), \"Janus: Efficient Agentic LLM Serving over SSD-based Sparse KV Storage,\" arXiv:2609.36938, Sep 2026.",
    "minimaxm4_2026": "MiniMax Team, \"MiniMax-M4: Scaling Model Intelligence Under Compute Constraints (MSA2 & MFlashKV),\" arXiv:2612.11484, Dec 2026.",
    "mooncake2025": "Qin et al. (Moonshot AI & Tsinghua), \"Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving,\" USENIX FAST '25 (Best Paper).",
    "constore2026": "Guo & Lu, \"PipeANN / OdinANN: Low-Latency Graph-Based Vector Search on SSD,\" OSDI '25/'26; Zhuang et al., \"ConStore: Search-Overlapped Prefetch and Co-Retrieval-Aware Content Storage for Disk-Based ANNS,\" arXiv:2610.21676, Oct 2026.",

    # --- Chapter 8: Bandwidth, Model Weight Offloading & HBF ---
    "zeroinfer2022": "Aminabadi et al. (Microsoft), \"DeepSpeed-Inference: Enabling Efficient Inference of Transformer Models at Unprecedented Scale (ZeRO-Inference),\" SC '22 (arXiv:2207.00032).",
    "flexgen2023": "Sheng et al. (UC Berkeley / Stanford / ETH), \"FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU,\" ICML '23 (arXiv:2303.06865).",
    "llmflash2024": "Alizadeh et al. (Apple), \"LLM in a Flash: Efficient Large Language Model Inference with Limited Memory,\" ACL '24.",
    "powerinfer2_2024": "Xue et al. (SJTU IPADS), \"PowerInfer-2: Fast Large Language Model Inference on a Smartphone,\" ACM SOSP '24 (arXiv:2406.06282).",
    "instinfer2025": "Pan et al. (PKU / Huawei Cloud / HUST), \"InstAttention (InstInfer): In-Storage Attention Offloading for Cost-Effective Long-Context LLM Inference,\" IEEE HPCA '25 (arXiv:2409.04992).",
    "cambricon2024": "Yu et al., \"Cambricon-LLM: A Chiplet-Based Hybrid Architecture for On-Device Inference of 70B LLM,\" IEEE/ACM MICRO '24.",
    "smartinf2024": "Jang et al., \"Smart-Infinity: Fast Large Language Model Training using Near-Storage Processing on a Real System,\" IEEE HPCA '24.",
    "flint2026": "Oliveira, Tavakkol, Mutlu et al. (Huawei Zurich / ETH Zurich / HUST), \"FLINT: Efficiently Leveraging High Bandwidth Flash for Capacity-Scalable LLM Inference Acceleration,\" arXiv:2608.25062, Aug 2026.",
    "hbmhbfpool2026": "Park, An, Suh, Yoon, Lee & Kim (KAIST), \"HBM-HBF-Centric Memory Pooling Architecture With Custom Base Die for Terabyte-Scale LLM Inference,\" IEEE Computer Architecture Letters (CAL), vol. 25, no. 2, pp. 259–262, Jul 2026.",
    "flashaccel2026": "Wang et al. (ICT CAS), \"FlashAccel: Leveraging High-Bandwidth Flash for High-Throughput LLM Inference,\" arXiv:2607.10186, Jul 2026.",
    "loomkv2026": "Zhu et al. (ECNU & ZTE), \"LoomKV: Lossless KV Cache Compression from GPU Memory to SSD for LLM Serving,\" arXiv:2611.32954, Nov 2026; Hao et al., \"AITurbo: Fast Cloud Storage for AI Jobs via Grouped I/O API,\" USENIX FAST '26.",

    # --- Chapter 9: Write Endurance & Hot-Cold Tiering ---
    "gandalf2026": "Irawan, Du, Gunawi, Jiang et al. (UChicago / TensorMesh / Samsung), \"Gandalf: Flash Shall Not Die! Increasing Flash Storage Lifetime for KV Cache Offloading,\" arXiv:2610.30791, Oct 2026.",
    "hotcold2026": "Baek, Ji, Yoo & Kim (KAIST), \"Hot–Cold Tiering of HBM and High Bandwidth Flash for Agentic LLM Serving,\" arXiv:2609.25782 / IEEE CAL, Sep 2026.",
    "hifc2026": "Jeong et al., \"HiFC: High-efficiency Flash-based KV Cache Swapping for Scaling Long-Context LLM Serving,\" NeurIPS / 2025–2026.",
    "kif2026": "KiF Authors, \"KiF: Accelerating Low-Batch LLM Inference Using In-Flash KV Cache,\" IEEE Computer Architecture Letters (CAL), 2026.",
    "kvnand2025": "Deng et al., \"KVNAND: Efficient On-Device Large Language Model Inference Using DRAM-Free In-Flash Computing,\" arXiv:2512.03608, Dec 2025.",
    "dictkv2026": "Zhao, Gholami, Keutzer et al. (UC Berkeley), \"LLM Inference in a Flash! (Sparse Dictionary KV Coding & Compute-in-Flash),\" arXiv:2609.16161, Sep 2026.",

    # --- Chapter 10: Reliability, Read Disturb & Fault Tolerance ---
    "readdisturb2026": "Park, Mutlu, Lee et al. (POSTECH & ETH Zurich), \"Experimental Study on System-Level Performance Impact of Read Disturbance in Modern SSDs,\" ACM POMACS / SIGMETRICS '26 (arXiv:2608.14073, Aug 2026).",
    "ctdisturb2025": "Chun et al. / Ha et al., \"Read Disturb and Reliability: The Complete Story for 3D CT NAND Flash\" & Retention-Correlated Read Disturb Mitigation, IEEE TCAD / Storage Systems.",
    "nvllm2026": "Hao, Shan et al. (Southeast University), \"NVLLM: A 3D NAND-Centric Architecture Enabling Edge on-Device LLM Inference (OoO-ECDP),\" arXiv:2604.25699v2, Apr/Aug 2026.",
    "wiser2021": "Jang & Ko (Samsung Electronics & SKKU), \"WISER: Deep Neural Network Weight-bit Inversion for State Error Reduction in MLC NAND Flash,\" DATE '21.",
    "eccdnn2026": "\"Real-Numbered Error Correction Code for Neural Network (ECC-DNN),\" arXiv:2602.00076, Oct 2026.",
    "mcflash2026": "\"MCFlash: Bulk Bitwise Processing in 3D NAND with Dynamic Reference Voltage Tuning,\" arXiv:2605.05119, May 2026.",
    "sdc2026": "Industry SDC & AI Storage Reliability Guidelines (Model Weight Load Checksum & CMX G3.5 KV Tier Per-Block Integrity Verification), 2026.",

    # --- Chapter 11: CXL Pooling/PNM, Agent Filesystem Memory, Engram & Strata ---
    "beluga2026": "Yang, Hu, Li et al. (Alibaba Cloud), \"Beluga: A CXL-Based Memory Architecture for Scalable and Efficient LLM KVCache Management,\" ACM SIGMOD '26 (arXiv:2511.20172, Nov 2025).",
    "cxlpnm2025": "Kim, Lee, Choi, Park et al. (Hanyang Univ. & Samsung Electronics), \"Scalable Processing-Near-Memory for 1M-Token LLM Inference: CXL-Enabled KV-Cache Management Beyond GPU Limits (CXL-PNM),\" arXiv:2511.00321, Oct 2025.",
    "cxlkvstore2026": "Samsung Semiconductor Research, \"LLM KV Cache Storage Using CXL Memory (CMM-D / CMM-H / CMM-B / CMM-MP),\" IEEE Computer Architecture Letters / IEEE Computer Society, 2026.",
    "evalcxl2025": "Vemuri, Jonnalagadda, Joshi et al., \"Evaluating CXL Memory Pooling for Scalable LLM Inference,\" IEEE HiPCW '25 (pp. 75–79, DOI: 10.1109/HiPCW66559.2025.00021).",
    "composablecxl2026": "Fan, Zhang, Habinsky, Carper & Dykstra, \"Composable CXL Memory as a Kubernetes-Native Shared Memory for LLM Serving,\" arXiv:2609.10790, Sep 2026.",
    "adaptivecxl2026": "Wang et al. (IEIT SYSTEMS), \"Enabling Memory-Disaggregated Cloud Infrastructure for LLMs: An Adaptive CXL-based KV Cache Scheduling Approach,\" IEEE INFOCOM '26 Workshop (CNC), 2026.",
    "fsmem2026": "Zhou, Yu, Han, McAuley et al. (UIUC / UCSD / UC Merced / Adobe / TAMU), \"Filesystem-Based Memory for LLM Agents: Organization, Evolution, and Sustainability,\" arXiv:2607.26637, Jul 2026.",
    "smfs2026": "Supermemory Research, \"SMFS: Memory as a Filesystem (xAFS & Long-Horizon Agent Memory Evaluation),\" May 2026.",
    "engram2026": "Cheng, Tian, Zeng, Dai, Liang et al. (Peking Univ. & DeepSeek-AI), \"Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models (Engram),\" arXiv:2601.07372v2, Jan/Jul 2026.",
    "strata2026": "Niko1221 / Strata Open-Source Project, \"Strata: Consumer-Hardware MoE & SSD N-gram/Engram Lookup LLM Runtime (v0.2.x, Qwen3.8-Flash-Next / DeepSeek-V4.1-Flash),\" GitHub, Sep–Dec 2026.",

    # --- Chapter 13: NAND Latency & Granularity Physics, CBA, ECC & Subpage Foundations ---
    "cai2017ieee": "Y. Cai, S. Ghose, E. F. Haratsch, Y. Luo & O. Mutlu, \"Error Characterization, Mitigation, and Recovery in Flash-Memory-Based Solid-State Drives,\" Proceedings of the IEEE, vol. 105, no. 9, pp. 1666–1704, Sep 2017 (arXiv:1706.08642).",
    "tagami2023cba": "M. Tagami (Kioxia), \"CMOS Directly Bonded to Array (CBA) Technology for Future 3D Flash Memory,\" IEEE IEDM '23; K. Yanagidaira et al. (Kioxia & SanDisk), \"A 1Tb 3b/cell 3D-Flash Memory with a 29%-Improved-Energy-Efficiency Read Operation and 4.8Gb/s Power-Isolated Low-Tapped-Termination I/Os,\" IEEE ISSCC '25, Paper 30.2, pp. 506–507, Feb 2025.",
    "retrelax2012": "R.-S. Liu, C.-L. Yang & W. Wu, \"Optimizing NAND Flash-Based SSDs via Retention Relaxation,\" USENIX FAST '12, Feb 2012.",
    "luo2018early": "Y. Luo, S. Ghose, Y. Cai, E. F. Haratsch & O. Mutlu, \"Improving 3D NAND Flash Memory Lifetime by Tolerating Early Retention Loss and Process Variation,\" ACM SIGMETRICS / POMACS '18 (arXiv:1807.05140).",
    "ldpcssd2013": "K. Zhao, W. Zhao, H. Sun, T. Zhang, X. Zhang & N. Zheng, \"LDPC-in-SSD: Making Advanced Error Correction Codes Work Effectively in Solid State Drives,\" USENIX FAST '13, pp. 243–256, Feb 2013.",
    "subpage2018": "M. Kang, W. Lee & S. Kim (KAIST), \"Subpage-Aware Solid State Drive for Improving Lifetime and Performance,\" IEEE Transactions on Computers (TC), vol. 67, no. 10, pp. 1492–1505, Oct 2018.",

    # --- Chapter 14: Classic Non-AI General-Purpose SSD Architecture & Evolution Milestones (1995–2024) ---
    "lee2007fast": "S.-W. Lee, D.-J. Park, T.-S. Chung, D.-H. Lee, S. Park & H.-J. Song, \"A Log Buffer-Based Flash Translation Layer Using Fully-Associative Sector Translation (FAST),\" ACM Transactions on Embedded Computing Systems (TECS), vol. 6, no. 3, Article 18, Jul 2007.",
    "agrawal2008": "N. Agrawal, V. Prabhakaran, T. Wobber, J. D. Davis, M. Manasse & R. Panigrahy (Microsoft Research), \"Design Tradeoffs for SSD Performance,\" USENIX Annual Technical Conference (ATC '08), pp. 57–70, Jun 2008.",
    "dftl2009": "A. Gupta, Y. Kim & B. Urgaonkar (Penn State), \"DFTL: A Flash Translation Layer Employing Demand-Based Selective Caching of Page-Level Address Mappings,\" ACM ASPLOS '09, pp. 229–240, Mar 2009.",
    "chen2009_2011": "F. Chen, D. A. Koufaty & X. Zhang, \"Understanding Intrinsic Characteristics and System Implications of Flash Memory Based Solid State Drives,\" ACM SIGMETRICS '09, pp. 181–192; F. Chen, R. Lee & X. Zhang, \"Essential Roles of Exploiting Internal Parallelism of Flash Memory Based Solid State Drives in High-Speed Data Processing,\" IEEE HPCA '11, pp. 266–277.",
    "hu2011parallel": "Y. Hu, H. Jiang, D. Feng, L. Tian, H. Luo & S. Zhang, \"Performance Impact and Interplay of SSD Parallelism through Advanced Commands, Allocation Strategy and Data Granularity,\" ACM ICS '11, pp. 96–107 (extended in IEEE Transactions on Computers, vol. 62, no. 6, pp. 1141–1155, Jun 2013).",
    "multistream2014": "J.-U. Kang, J. Hyun, H. Maeng & S. Cho (Samsung Electronics), \"The Multi-Streamed Solid-State Drive,\" USENIX HotStorage '14, Jun 2014.",
    "f2fs2015": "C. Lee, D. Sim, J.-Y. Hwang & S. Cho (Samsung Electronics), \"F2FS: A New File System for Flash Storage,\" USENIX FAST '15, pp. 273–286, Feb 2015.",
    "wisckey2016": "L. Lu, T. S. Pillai, A. C. Arpaci-Dusseau & R. H. Arpaci-Dusseau (UW-Madison), \"WiscKey: Separating Keys from Values in SSD-Conscious Storage,\" USENIX FAST '16, pp. 133–148 (extended in ACM TOS, vol. 13, no. 1, 2017).",
    "lightnvm2017": "M. Bjørling, J. González & P. Bonnet, \"LightNVM: The Linux Open-Channel SSD Subsystem,\" USENIX FAST '17, pp. 359–374, Feb 2017.",
    "zns2021": "M. Bjørling, A. Aghayev, H. Holmberg, A. Ramesh, D. Le Moal, G. R. Ganger & G. Amvrosiadis, \"ZNS: Avoiding the Block Interface Tax for Flash-Based SSDs,\" USENIX ATC '21, pp. 689–703, Jul 2021.",

    # --- Chapter 5: Samsung Z-NAND Deep Dive (Gen 1 Characterization, 2025 GIDS Revival & 2026 zNAND-O) ---
    "koh2019ull": "S. Koh, J. Jang, C. Lee, M. Kwon, J. Zhang & M. Jung (KAIST / Yonsei), \"Faster than Flash: An In-Depth Study of System Challenges for Emerging Ultra-Low Latency SSDs,\" arXiv:1912.06998, Dec 2019; J. Zhang et al., \"FlashShare: Punching Through Server Storage Stack from Kernel to Firmware for Ultra-Low Latency SSDs,\" USENIX OSDI '18, pp. 477–492, Oct 2018.",
    "znand_revival2025": "Tom's Hardware / DigiTimes, \"Samsung's revived Z-NAND targets 15x performance increase over traditional NAND (and 80% power reduction via GPU-Initiated Direct Storage Access, GIDS),\" Aug 2025; StorageReview & Tom's Hardware, \"Samsung 983 ZET (480GB/960GB) Z-NAND SSD Reviews & SZ985 Product Briefs,\" 2018–2019.",
    "znando2026": "Samsung Semiconductor Newsroom / Tom's Hardware / DigiTimes / DATAAD, \"Samsung Unveils Next-Gen 3D-Memory Vision at FMS 2026 & GMIF 2026: zHBM, zNAND-O (4/8-Stack TSV SLC via UCIe, 7x Read BW/Efficiency, 10x DRAM Density, Kimi K2-1T Simulation), and 400+ Layer V10 BV-NAND (5.6 Gb/s/pin, ISSCC '25 Paper 30.1),\" Aug–Oct 2026.",
}

# Dynamic order-of-first-appearance numbering
CITE_ORDER = []
CITE_NUM = {}

def cite_num(key):
    assert key in REF_DB, f"Unknown reference key: {key}"
    if key not in CITE_NUM:
        CITE_ORDER.append(key)
        CITE_NUM[key] = len(CITE_ORDER)
    return CITE_NUM[key]

def C(*keys):
    nums = [cite_num(k) for k in keys]
    if len(nums) == 1:
        return f"[{nums[0]}]"
    # Compress consecutive runs if 3+
    s_nums = sorted(set(nums))
    if len(s_nums) >= 3 and s_nums[-1] - s_nums[0] == len(s_nums) - 1:
        return f"[{s_nums[0]}–{s_nums[-1]}]"
    return "[" + ", ".join(str(n) for n in nums) + "]"

# ==============================================================================
# Layout Helpers
# ==============================================================================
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
        "font_size": 9.3,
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

def std_table(rows, font_size=8.0):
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
    for old, new in pairs:
        matched = False
        if "text" in op and isinstance(op["text"], str) and old in op["text"]:
            op["text"] = op["text"].replace(old, new)
            matched = True
        if "runs" in op:
            for r in op["runs"]:
                if "text" in r and isinstance(r["text"], str) and old in r["text"]:
                    r["text"] = r["text"].replace(old, new)
                    matched = True
        assert matched, f"replace_in_op failed to match substring: {old!r}"
    return op

# ==============================================================================
# Build Document Body (Ch 1–12)
# NOTE: Calling C(...) as we build the body guarantees strict order-of-appearance!
# ==============================================================================
body_ops = [
    # Global style
    get(0),
    # Title
    {
        "op": "heading",
        "text": "超低时延与主流 3D NAND 闪存介质技术综述：架构、演进、长尾 SLA、成本与大模型存储前沿",
        "level": "1",
        "font_family": "Roboto",
        "font_size": 21,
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
            {"text": "技术综述（Survey 版 v17）   •   ", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
            {"text": "更新日期：", "bold": True, "italic": False, "text_color": "#202124", "font_family": "Roboto"},
            {"text": "2026 年 12 月   •   ", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
            {"text": "覆盖范围：", "bold": True, "italic": False, "text_color": "#202124", "font_family": "Roboto"},
            {"text": "五大闪存原厂、商用企业盘实测、HBF/CXL 与 LLM-on-Storage 前沿论文", "bold": False, "italic": True, "text_color": "#5f6368", "font_family": "Roboto"},
        ],
    },
    {"op": "horizontal-rule"},

    # ================= ABSTRACT =================
    h2("摘要（Abstract）"),
    p(
        "本文系统综述了存储级内存（SCM）导向的超低时延 3D NAND 介质（Kioxia XL-FLASH、Samsung Z-NAND/zNAND-O）与传统独立 SLC、伪 SLC（pSLC）、主流 3D TLC 及高密 3D QLC 之间的本质差异，并进一步全面剖析大语言模型（LLM）权重、KV Cache、Prefix 共享缓存、Agent 文件系统记忆与 N-gram/Engram 稀疏记忆表下沉至 HBF、CXL 与 NAND 闪存系统的前沿学术研究。全文按综述论文脉络展开：（1）梳理 2008–2027 年 SSD 带宽剪刀差、读时延双轨分叉、IOPS 512B 拐点与物理擦除块 128 倍膨胀；（2）建立介质分类体系，专章先以科普图解厘清 NAND 的 Cell/Wordline/Page/Block 物理组织与读、写（ISPP）、擦除操作全过程，再从第一性原理严格推导读放大、写放大、时延抖动、寿命耗竭与小数据稀疏读取壁垒五大工程难点，并拆解 XL-FLASH 逼近 3 µs 读时延的六大物理机理及跨介质 4KB 请求基础时延组成；专章剖析三星 Z-NAND 从初代 SZ985/983 ZET 到 2025–2026 AI 复兴（GIDS 与 3D 堆叠 zNAND-O）的十年演进并与 XL-FLASH/Optane 终极对标；（3）专章解剖通用（非 AI-Native）SSD 盘体硬件与 FTL 架构，以核心事务为主线复盘 1995–2024 三十年技术演进与里程碑研究节点，再横评五大原厂路线图；（4）结合商业企业盘实测与顶会研究剖析 P99.9 ≤ 100–200 µs SLA 壁垒与 L1–L4 全栈攻关；（5）量化 2026 年底 QLC 至 HBM4（含 DDR4）的成本与 TCO 边界；（6）分五章对 30 余篇大模型存储顶会与预印本论文开展算法、公式与实验复现级深挖——涵盖长尾时延、带宽与 I/O 放大、写寿命耗竭、介质可靠性/读干扰/容错，以及 CXL 池化/PNM、Agent 文件系统记忆与 Engram/Strata 跨对象联合刻画；（7）落地至架构选型指南、华为 PCIe 5.0 商用盘实案对比与面向初学者的四类介质降延细粒度入门专题，并在附录 A 给出按存储对象与架构维度分类的全景论文索引表。",
        space_below=6,
    ),
    {
        "op": "rich-text",
        "font_size": 10,
        "space_below": 6,
        "runs": [
            {"text": "关键词（Keywords）：", "bold": True, "text_color": "#065A82", "font_family": "Roboto"},
            {"text": "XL-FLASH；Z-NAND；3D NAND；HBF 高带宽闪存；CXL 内存池化；读时延 tR；长尾时延（P99.9）；NVMe FDP；KV Cache 卸载；读干扰（Read Disturb）；Agent 文件系统记忆；Engram 条件记忆", "bold": False, "text_color": "#3c4043", "font_family": "Roboto"},
        ],
    },
    # Key Verification callout (inject refs for Gen3 XL-FLASH, Kouchi ISSCC20, Z-NAND)
    replace_in_op(get(6), [
        ("GP2 SSD）", f"GP2 SSD）{C('xlflash3_2026')}"),
        ("实测约 3.9–4.0 µs）", f"实测约 3.9–4.0 µs）{C('kouchi2020')}"),
        ("Die 级 tR。", f"Die 级 tR {C('znand2026')}。"),
    ]),
    # Survey Roadmap box (placeholder text updated after total ref count is known — filled below)
    "__ROADMAP_PLACEHOLDER__",

    # ================= SECTION 1: Introduction & Evolution =================
    h2("1. 引言与历史演进脉络（2008–2027）"),
    h3("1.1 研究背景、动机与核心问题界定"),
    get(5),
    p(
        "本综述重点回答五个递进的工程与学术问题：（Q1）XL-FLASH 与传统 SLC、pSLC、TLC 的本质区别是什么，其“3 µs 读时延”在芯片电路层如何实现？（Q2）在真实商业 SSD 产品中，为什么主流 TLC 难以在混合稳态下守住 P99.9 ≤ 100–200 µs 的 SLA，学术界与云厂商如何协同破局？（Q3）在 2026 年底存储超级涨价周期下，各类介质及 DDR4/DDR5/HBM 内存层级的成本与 TCO 边界位于何处？（Q4）当大模型（LLM）权重、KV Cache、RAG 向量索引与训练 Checkpoint 大规模下沉到 NAND 闪存后，在长尾时延、读写带宽放大、写寿命耗竭与介质可靠性四个维度上暴露了哪些颠覆传统认知的新问题？（Q5）在更广阔的“HBM → HBF → CXL 内存池/PNM → Host DRAM → NVMe SSD”跨层级体系中，不同大模型存储对象（模型权重、热/冷 KV、Prefix 共享 KV、Agent 文件系统记忆、N-gram/Engram 稀疏表）应如何联合刻画与分层放置？",
        space_below=6,
    ),
    h3("1.2 演进总览与带宽/时延双曲线（剪刀差与双轨分叉）"),
    get(58),
    replace_in_op(get(59), [("图 2 展示了", "图 1 展示了")]),
    p("主机/接口狂飙与阵列写吞吐的“剪刀差”：", space_above=4, space_below=2, bold=True, text_color="#065A82"),
    get(61),
    p("时延曲线先吃“协议栈红利”，后陷“介质双轨分叉”：", space_above=4, space_below=2, bold=True, text_color="#065A82"),
    replace_in_op(get(63), [
        ("三星 Z-NAND（初代 3 µs，2025/2026 以 zNAND-O 重启）", f"三星 Z-NAND（初代 3 µs，2025/2026 以 zNAND-O 重启）{C('znand2026')}"),
        ("铠侠 XL-FLASH（Gen 1/2 <5 µs → Gen 3 CBA 键合达成 3 µs）", f"铠侠 XL-FLASH（Gen 1/2 <5 µs {C('kouchi2020')} → Gen 3 CBA 键合达成 3 µs {C('xlflash3_2026')}）"),
    ]),

    h3("1.3 IOPS 拐点、3D 堆叠、寿命与擦除块膨胀"),
    replace_in_op(get(64), [("图 3 进一步对比", "图 2 进一步对比")]),
    p("IOPS 与 3D 堆叠——从“4KB 块存储”向“512B AI 显存扩展”跃迁：", space_above=4, space_below=2, bold=True, text_color="#065A82"),
    replace_in_op(get(66), [
        ("旗舰盘的 340 万（如 Kioxia CM9-R）", f"旗舰盘的 340 万（如 Kioxia CM9-R {C('benchmarks2026')}）"),
        ("GP2（1,800 万+ IOPS）", f"GP2（1,800 万+ IOPS）{C('xlflash3_2026')}"),
    ]),
    p("寿命与擦除块——3D CTF 救活了寿命，却制造了“大 Block 膨胀”隐患：", space_above=4, space_below=2, bold=True, text_color="#065A82"),
    replace_in_op(get(68), [
        ("NVMe FDP（柔性数据放置）", f"NVMe FDP（柔性数据放置）{C('fdp2026')}"),
    ]),

    h3("1.4 三阶段代际演进总结"),
    replace_in_op(get(69), [("表 5 总结了", "表 1 总结了")]),
    get(70),  # Table 1

    # ================= SECTION 2: Taxonomy & Design Dimensions =================
    h2("2. NAND 介质分类体系与核心设计维度"),
    h3("2.1 介质分类体系与跨代际定位"),
    get(8),
    get(9),
    get(10),
    get(11),
    replace_in_op(get(12), [("进一步压低至 3 µs。", f"进一步压低至 3 µs {C('xlflash3_2026')}。")]),
    get(13),
    replace_in_op(get(14), [("表 1 系统对比了", "表 2 系统对比了")]),
    get(15),  # Table 2
    replace_in_op(get(16), [("TrendForce 估算）", f"TrendForce 估算）{C('pricing2026')}")]),

    h3("2.2 读写寿命（Endurance：P/E Cycles 与系统级 DWPD）"),
    get(32),
    get(34),
    get(35),

    h3("2.3 读写带宽（Bandwidth：接口速率、核心吞吐与 Plane 并行度）"),
    get(37),
    get(38),

    h3("2.4 读写时延（Latency：tR、tPROG、tBERS 与长尾诱因）"),
    get(40),
    replace_in_op(get(41), [
        ("Program/Erase Suspend（编程/擦除挂起）", f"Program/Erase Suspend（编程/擦除挂起）{C('suspend2012')}"),
    ]),

    h3("2.5 读写颗粒度（Granularity：Read / Program / Erase 与 512B 演进）"),
    get(43),
    get(44),
    get(45),
    get(46),
    get(47),
    get(48),  # Table 3
    p(
        "说明：表 3 汇总了五类介质的典型工程参数区间；其中 XL-FLASH Gen 3 / Z-NAND 在寿命、时延与颗粒度三项上显著领先，而主流 TLC 与高密 QLC 牺牲部分单 Die 性能换取极致位密度。",
        font_size=9.5, italic=True, text_color="#5f6368", space_below=6,
    ),

    # ================= SECTION 3: First-Principles NAND Physics =================
    h2("3. NAND 闪存第一性原理：操作科普、底层物理公理与五大核心工程难点"),
    h3("3.1 科普入门：NAND 物理组织结构（Cell / Wordline / Page / Block）与读、写、擦操作全过程"),
    p(
        f"在正式提炼第一性原理公理之前，先用最直白的硬件科普回答两个初学者最容易困惑的问题：（1）NAND 闪存芯片里面到底长什么样？常听说的 Cell、Word、Wordline、Page、Block 到底谁包含谁？（2）芯片内部究竟是如何一步步完成“读（Read）、写（Program）与擦除（Erase）”三大基本操作的？理解了这一层物理直觉，后文所有的读放大、写放大、长尾抖动与寿命难题都会迎刃而解 {C('cai2017ieee')}。",
        space_below=5,
    ),
    callout(
        "一分钟生活类比（先建立空间直觉）：",
        "可以把一颗 NAND 闪存块（Block，16–64 MB）想象成一栋百层写字楼：楼里有上千间房间（Page，16 KB），每间房横排摆放着 13 万多只用来装电子的微型“水杯”（Cell）。读数据就是拿着标尺去量某一间房里每只水杯的“水位”；写数据只能往空杯里“倒电子”；而擦除（清空水杯）没有单间开关，只能整栋楼拉一次总闸（整 Block 清零）！",
        bg="#e0f2f1",
        label_color="#00695c",
        font_size=9.5,
    ),
    p("一、由微到宏：五级物理组织与 Word / Wordline / Page / Block 精确辨析", space_above=4, space_below=3, bold=True, text_color="#065A82"),
    bullet_item(
        "1. 存储单元（Cell，最小“电子水杯”）：",
        "现代 3D NAND 的最小晶体管单元（电荷俘获层 CTF）。向绝缘氮化硅层内注入的电子越多，晶体管导通所需的门槛电压（阈值电压 Vth）就越高。按行业约定，空杯低 Vth 代表逻辑 1（擦除态），灌入电子的高 Vth 代表逻辑 0（编程态）；SLC 每杯分 2 档水位存 1 bit，TLC 分 8 档存 3 bit，QLC 分 16 档存 4 bit。",
    ),
    bullet_item(
        "2. 纵向串联成串（NAND String）与横向共享字线（Wordline, WL）——兼辨“Word”概念：",
        "为了把单位面积容量做到极致（4F²），NAND 放弃了为每个单元独立拉线的做法，而是把 100–300+ 个 Cell 首尾串联成一根垂直沟道（NAND String），顶端连到垂直方向的位线（Bitline, BL），底端汇入公共源极线（Source Line）。横向维度上，同一水平层成千上万个 Cell 的控制栅极共用同一根金属线，称为字线（Wordline, WL）。初学者常把“Word（字）”与“Wordline（字线）”混用：在计算机与总线语境下，Word 指单次 I/O 传出的一组位宽（NAND 外部引脚通常为 8-bit 字节 / 16-bit 字宽），但在 NAND 阵列内部，最小水平选通单位不是 1 个字节，而是一整条横跨 131,072+ 个单元的 Wordline——只要对字线加压，整排十几万个单元同步激活。",
    ),
    bullet_item(
        "3. 物理页（Page，典型 16 KB；XL-FLASH 为 4 KB）— 读与写的最小原子单位：",
        "落同一条 Wordline 上、共用底下一整排感测放大器（Page Buffer）的一整行数据即构成一个物理页（除 16 KB 用户数据外，尾部还附带 ~2 KB 冗余区专存 ECC 校验码与元数据）。在多比特模式下，同一条 Wordline 会通过多档电压复用承载多个逻辑页——SLC 承载 1 个 Page，TLC 承载 Lower / Middle / Upper 共 3 个 Page，QLC 承载 4 个 Page。无论主机只想要 64 字节还是 4 KB，芯片底层读写都必须按整 Page 吞吐。",
    ),
    bullet_item(
        "4. 物理块（Block，16–64 MB，含 1,024–2,816 个 Page）— 擦除的最小原子单位：",
        "由数百层 Wordline 与数万根 NAND String 共享同一块硅衬底/公共沟道组成一个物理块（Block）。由于擦除电路只能对整个共享衬底/沟道统一施加反向高压，芯片物理上无法只擦除单个 Page，必须整块一次性清空。",
    ),
    bullet_item(
        "5. 平面（Plane）与晶圆（Die）：",
        "数百至数千个 Block 共享一套外围页缓冲器与译码电路组成 1 个 Plane；单颗芯片（Die）集成多个独立 Plane（主流 TLC 为 4–6 Plane，XL-FLASH 达 16 Plane）以提升片内并发吞吐。",
        space_below=5,
    ),
    p(
        "图 3 以阵列剖面与五级层级卡片直观解剖 NAND 的物理组织结构，厘清 Cell、Word/Wordline、Page、Block 与 Plane 之间的包含关系与最小操作粒度：",
        space_above=2, space_below=6,
    ),
    p("二、三大基本操作全过程：NAND 究竟怎么读、怎么写、怎么擦？", space_above=4, space_below=3, bold=True, text_color="#065A82"),
    bullet_item(
        "操作 ① 怎么读（Read · 按 Page 粒度 · 典型 40–100 µs）：",
        "第一步（位线预充）：将整排十几万条 Bitline 预充至 ~1 V 电压，打开串顶部的 SSL 与底部的 GSL 选通管；第二步（标尺与通导偏压）：仅对目标 Page 所在的字线施加精确的参考标尺电压 Vread，同时对同一 NAND String 上其余数百条未选中字线施加 6–8 V 高通导电压 VPASS，强行把所有未选单元变成“纯导线”；第三步（感测锁存）：如果目标 Cell 电子少（Vth < Vread），整条垂直沟道导通，Bitline 电压泄放至低电平，底部感测放大器判为逻辑 1；如果电子多（Vth > Vread），沟道被阻断截止，Bitline 保持高电平，判为逻辑 0。TLC/QLC 需依次切换多档 Vread 量测 1–4 轮，最终将整页 16 KB 数据锁入 Page Buffer 并通过高速接口串行送出。注意：反复对未选字线加 6–8 V 的 VPASS 会悄悄向未选单元注入杂散电子，这正是“读干扰（Read Disturb）”的物理伏笔。",
    ),
    bullet_item(
        "操作 ② 怎么写 / 编程（Program · 按 Page 粒度 · 典型 0.4–3.0 ms · 只能 1 → 0）：",
        "NAND 写入严格只能单向“往水杯里灌电子”（把擦除态 1 改写为 0，绝不能直接把 0 改回 1），因此写入前目标 Page 必须为空白擦除态。具体流程采用“增量步进脉冲编程（ISPP）”：对目标字线施加一系列阶梯递增的高压脉冲（约 15 V → 20 V，未选字线施 ~8–10 V 中等通过压）；对于想写 0 的列，控制器把对应 Bitline 拉至 0 V，在栅极与沟道间形成强电场，电子通过福勒-诺德海姆（Fowler-Nordheim）量子隧穿穿过 ~7–9 nm 氧化层被锁进氮化硅俘获层；对于想保持 1 的列，控制器把 Bitline 升至 VDD 使浮空沟道自升压（~8 V），削弱电场实现“写禁止（Program Inhibit）”。为防止电子灌过头击穿相邻电压态，每施加一次高压脉冲后芯片都会自动执行一次微读校验（Program-Verify），已达标的单元切入写禁止，未达标单元继续接受下一级更高电压脉冲，直至整页精准收敛——这种“边灌边量”的闭环正是写操作比读慢 10–30 倍的原因。",
    ),
    bullet_item(
        "操作 ③ 怎么擦除（Erase · 按整 Block 粒度 · 典型 3–10 ms · 全员归 1）：",
        "想要把水杯里的电子倒空（0 → 1），芯片必须把整个 Block 内的全部 Wordline 统一接地（0 V），同时对整块共享的硅衬底/公共沟道施加高达 +20 V 的反向高压脉冲（Vera）。在强反向电场拉扯下，该 Block 内上千个 Page 中所有单元的电子集体反向隧穿回沟道，随后执行擦除校验（Erase-Verify），确认全块 16–64 MB 的所有比特均重置为逻辑 1 后才重新变为可写空闲块。这一机制直接埋下两大代价：一是擦除前必须先搬走块内仍然有效的其他 Page（垃圾回收写放大），二是每次 20 V 高压双向隧穿都会在极薄氧化层留下一道道不可修复的界面陷阱伤痕（P/E 寿命有限）。",
        space_below=5,
    ),
    p(
        "图 4 通过三联电压偏置与电子隧穿原理图，一步步图解 NAND 读、写（ISPP）与整块擦除的物理过程及“读写擦千倍不对称”的根源：",
        space_above=2, space_below=6,
    ),
    p("表 4 汇总了 NAND 闪存五级物理组织与读、写、擦三大核心操作的最小粒度、典型电压、耗时量级及工程约束速查：", space_below=5),
    std_table([
        ["维度 / 实体", "典型规模 / 最小粒度", "核心物理结构与电压机制", "典型耗时（主流 3D TLC）", "对上层 SSD 架构的直接约束"],
        ["存储单元 (Cell)", "1 / 3 / 4 bit\n(SLC / TLC / QLC)", "3D 氮化硅电荷俘获晶体管；电子越多 Vth 越高（空=1，满=0）", "—", "比特数 b 翻升→态数 2^b 膨胀，电压余量暴跌、寿命锐减"],
        ["字线 (Wordline)\n& 物理页 (Page)", "16 KB 数据 + ~2 KB ECC\n(XL-FLASH 为 4 KB)", "131K+ 单元横向共享栅极；TLC 每条 WL 复用为 3 个逻辑 Page；外部 I/O 按 8-bit 字节/Word 串行吞吐", "读：40–65 µs\n写：600–900 µs", "读/写最小原子单位被锁死在整 Page，极易引发小读放大（RAF）"],
        ["物理块 (Block)", "1,024–2,816 Page\n(16–64 MB)", "数百层 WL 与数万条串联 NAND String 共享同一衬底/源极", "擦除：3–10 ms\n(比读慢 ~100×)", "擦除最小原子单位，比写粗 1,000–4,000×，必然诱发 GC 与写放大"],
        ["读操作 (Read)", "按 Page 粒度", "目标 WL 加精确 Vread，同串未选 WL 加 VPASS (6–8V) 导通；有电流=1、截止=0", "tR = 40–100 µs\n(XL-FLASH 3 µs)", "高频热读反复施 VPASS 诱发读干扰；多级电压需多次感测"],
        ["写操作 (Program)", "按 Page 粒度\n(仅允许 1 → 0)", "ISPP 阶梯脉冲（15–20V）+ 每步 Verify；BL=0V FN 隧穿注入，BL=VDD 自升压写禁止", "tPROG = 0.4–3.0 ms\n(慢于读 10–30×)", "不能原地把 0 改回 1，必须异地追加写；长耗时写易阻塞同 Die 读"],
        ["擦除操作 (Erase)", "按整 Block 粒度\n(全员重置为 1)", "整块全部 WL 接地 0V，共享衬底/沟道施 +20V 反向高压抽离全部电子 + 校验", "tBERS = 3–10 ms\n(慢于读 ~100×)", "擦前必须搬走块内有效页（WAF）；20V 反复冲击氧化层耗尽 P/E"],
    ], font_size=7.9),  # Table 4

    h3("3.2 四条不可违背的底层物理公理（NAND First-Principles Axioms）"),
    p(
        f"第 2 章（2.1–2.5 节）横向归纳了不同 NAND 介质的参数表象，但要真正理解为何 SSD 始终难以同时兼得“低时延、高寿命、零放大与细粒度随机读”，必须回溯至半导体器件与阵列拓扑的第一性原理（First Principles）{C('cai2017ieee', 'agrawal2008')}。NAND 闪存的工程目标函数自诞生之初便与 DRAM/SRAM 截然相反：为了将每比特硅片面积压至极致（4F² 单元叠加数百层三维垂直沟道），它主动放弃了单晶体管独立随机选通与原地覆写能力，从而在物理层确立了四条不可违背的底层公理：",
        space_below=5,
    ),
    bullet_item(
        "物理公理 A1（串联沟道拓扑与共享长字线阵列）：",
        f"NAND 并非把每个存储单元独立接到金属连线上，而是将 100–300+ 个电荷俘获（CTF）单元首尾串联成一条垂直沟道（NAND String），再由长达数毫米的共享水平字线（Wordline，横跨 131,072+ 个单元、即 16 KB 物理页 + 校验位）同步激励 {C('cai2017ieee', 'tagami2023cba')}。读取任意目标单元时，同串其余数百个未选单元必须被施加 6–8 V 高通导电压 VPASS 充当“导线”，且金属字线/位线的分布阻容延迟严格遵循平方律 τ ∝ R·C ∝ L²。",
    ),
    bullet_item(
        "物理公理 A2（先擦后写与千倍粒度不对称，Erase-Before-Write）：",
        f"通过福勒-诺德海姆量子隧穿（Fowler-Nordheim Tunneling）向氮化硅俘获层注入电子可按 16 KB 页粒度精细执行（依赖增量步进脉冲编程 ISPP 逐级验证，耗时 0.4–3.0 ms），但反向抽离电子重置电荷必须对整个物理块（Block，含 1,024–2,816 页，容量 16–64 MB）统一施加约 20 V 反向高压（耗时 3–10 ms）{C('cai2017ieee')}。因此，NAND 在物理上绝对禁止原地覆写（No In-Place Update），且擦除粒度比写粒度粗 1,000–4,000 倍。",
    ),
    bullet_item(
        "物理公理 A3（高压隧穿不可逆退化与恒定电压窗指数切分）：",
        f"每一次 20 V 高压隧穿都会在仅 ~7–9 nm 厚的隧穿氧化层中累积永久性界面陷阱（Interface Traps），诱发陷阱辅助电荷泄漏（早衰保持丢失）与随机电报噪声 {C('luo2018early')}；同时，单元总可用阈值电压窗口恒定（~4–5 V），每单元比特数 b 增加使电压态数按 2^b 指数膨胀（SLC 2 态 → TLC 8 态 → QLC 16 态），相邻电压态安全间距被急剧压窄至百毫伏级。",
    ),
    bullet_item(
        "物理公理 A4（无独立字节译码、香农码长下限与 FTL 映射开销）：",
        f"裸颗粒既未铺设昂贵的字节级行译码电路，又受香农信道编码定理约束——在 10⁻³–10⁻² 高原始误码率（RBER）下，LDPC 纠错能力随码字长度缩短急剧坍塌，迫使硬件以 2–4 KB 为最小独立纠错码字 {C('ldpcssd2013')}；叠加“禁止原地写”迫使控制器维护逻辑到物理地址（L2P）映射表，在系统级进一步锁定了访存最小粒度。",
    ),
    h3("3.3 五大核心工程难点的第一性原理推导与数学边界"),
    p(
        "图 5 从上述四条底层物理公理出发，以因果推导树呈现物理机制如何必然演生出读放大、写放大、时延抖动、寿命耗竭与小数据稀疏读取壁垒五大工程难点：",
        space_above=4, space_below=6,
    ),
    bullet_item(
        "难点 1 — 读放大（Read Amplification, RAF）的第一性原理：",
        f"由公理 A1 与 A4 共同决定。只要主机发起一次小粒度读取（例如 64B 稀疏向量、512B Engram 词元行或 1 KB 索引节点），阵列端无法仅打开单个晶体管，必须对整条 16 KB 共享字线加压感测（物理读放大 RAF_phys = P_phys / S_req，读取 64B–512B 时物理 RAF 高达 32×–256×），再经由 2–4 KB LDPC 码字完整搬出与译码（即便控制器按 4 KB 裁切传给主机，通道与 ECC 层仍承担 8×–64× 有效放大）{C('ldpcssd2013', 'subpage2018')}。若叠加老化触发的多次 Read Retry 重读、垃圾回收（GC）与读干扰触发的 Read Reclaim 整块搬迁 {C('readdisturb2026')}，系统级真实物理读放大还将进一步倍增。",
    ),
    bullet_item(
        "难点 2 — 写放大（Write Amplification, WAF）的第一性原理：",
        f"由公理 A2 必然导出。由于禁止原地覆写，逻辑地址的每次更新都必须异地追加至新物理页并将旧页标记为无效（Invalid）；当空闲擦除块耗尽，FTL 必须触发垃圾回收（GC）——先读出受害大块（16–64 MB）内所有残存的有效页、重新写入新块，再整块擦除。定义物理写总量与主机写总量之比为 WAF = W_nand / W_host = 1 / (1 − u)（u 为受害块有效页占比）。在均匀随机写稳态下，若物理预留空间比例为 OP（Over-Provisioning），由经典马尔可夫/近似解析模型可得 WAF ≈ (1 + OP) / (2 · OP) {C('agrawal2008', 'fdp2026')}：对标准 7% OP 读密集盘，稳态纯随机写 WAF 高达 3.5–5.5×；若叠加 512B 非对齐小写触发读改写（RMW）或多流冷热混写破坏空间局部性，整盘 WAF 甚至飙升至 8–10× 以上。",
    ),
    bullet_item(
        "难点 3 — 时延抖动与长尾（Latency Jitter & Tail Latency）的第一性原理：",
        f"由公理 A1 + A2 + A3 在并发队列中耦合放大。NAND 并非恒定时延介质，其四类固有物理随机源在混合负载下会形成叠加长尾：（a）读写/擦毫秒级阻塞——当 40–100 µs 的短读撞上同一 Die 内不可中断的 0.6–3.0 ms 写编程（tPROG）或 3–10 ms 块擦除（tBERS），读请求直接排队暴涨 20–100× {C('suspend2012', 'tinytail2017')}；（b）Read Retry 与软判决 LDPC 阶梯升级——老化、温漂或高频 VPASS 读干扰引发的阈值电压漂移会迫使控制器逐档试探参考电压（每次追加 +50–400 µs）乃至拉取多组软信息（+200–1,000 µs）{C('readretry2021', 'readdisturb2026')}；（c）后台 GC 突发与 Read Reclaim 抢占内部总线与缓存；（d）多通道/多 Die 并发访问的“球入箱（Balls-into-Bins）”哈希冲突，在并发度提升时成倍拉宽 P99.9 与均值落差。",
    ),
    bullet_item(
        "难点 4 — 寿命耗竭（Endurance Degradation）的第一性原理：",
        f"由公理 A2 + A3 决定。每次 P/E 擦写都在氧化层刻下不可逆的陷阱密度增量 ΔN_it，导致两重恶化：一方面电荷泄漏速率随循环数指数上升、有效数据保持期急剧缩水；另一方面为区分 8 态（TLC）或 16 态（QLC）的狭窄电压窗，可容忍的物理 P/E 次数从 SLC 的 100,000 次断崖跌至 TLC 的 3,000 次与 QLC 的 1,000 次 {C('cai2017ieee', 'luo2018early')}。在系统级，SSD 真实服役年限严格服从寿命恒等式 T_life = (C · N_PE) / (W_host · WAF · 365) {C('gandalf2026', 'hotcold2026')}——不仅主机写量直接消耗寿命，高 WAF 与纯热读触发的 Read Reclaim 隐式写（实测可达数百 GB {C('readdisturb2026')}）都会悄然吞噬有限的 P/E 配额。",
    ),
    bullet_item(
        "难点 5 — 难以做到小数据稀疏读取（Small-Data Sparse Read Barrier，64B–2KB 点查墙）的第一性原理：",
        f"面对大模型 Engram 条件记忆行读、稀疏注意力 KV 抽读、MoE 专家索引及 B-Tree/向量点查等 64B–2KB 稀疏随机读，传统 NAND 面临“物理阵列 + 纠错编码 + 映射内存墙”三重铁壁，远非简单改写协议就能突破：（1）物理阵列与能耗锁（公理 A1）——开启一条 16 KB 字线与全部 131K 感测放大器的 RC 延迟与动态能耗是刚性的，读 64B 与读 16 KB 在阵列表层几乎消耗同等时间与电能，且无法跨字线一次并发拼出多个稀疏字节；（2）纠错码字长度锁（公理 A4）——在 TLC/QLC 较高原生误码率下，若强行将 LDPC 码长压至 64B–512B，编码冗余率与无法纠错率（UBER）将剧烈恶化，因此控制器必须读取至少 2–4 KB 完整码字方可输出可信字节 {C('ldpcssd2013')}；（3）FTL 映射表的 DRAM 容量爆炸墙（最易被忽视的决定性系统壁垒！）——因公理 A2 禁止原地更新，控制器必须用 L2P 映射表定位每个最小可寻址块 {C('dftl2009')}。以常规 4 KB 映射粒度（每项 4 B）计算，一块 4 TB SSD 需 4 GB 板载 DRAM（经典 1:1000 比例）；若强行支持 512B 随机寻址，L2P 表即暴涨 8× 至 32 GB DRAM；若进一步细化至 64B 缓存行级稀疏映射，仅 4 TB 单盘的映射表就需要惊人的 256 GB DRAM（容量与成本瞬间超过整块服务器内存，彻底摧毁 SSD 的成本与功耗基线！）。正因这三重铁壁并存，现代系统必须通过“专用短位线小页介质（XL-FLASH 4 KB→512B）+ 短码/分层 ECC + 分段子页感测 + 无页映射偏移直读（如 Burst-FTL / 行偏移计算 / CXL 硬件缓存）”的跨层重构才能真正打通稀疏小读（详见第 4–5 节与第 16 节）。",
        space_below=6,
    ),
    h3("3.4 第一性原理因果总览与架构破局总纲"),
    p("表 5 从第一性原理出发，系统总结 NAND 闪存四大物理公理与五大核心工程难点之间的严格因果链、数学边界及架构破局路径：", space_below=6),
    std_table([
        ["工程难点", "根源物理公理", "第一性原理因果机理与核心公式", "典型系统恶化量级（TLC/QLC）", "下一代跨层架构破局方向"],
        ["读放大\n(RAF)", "A1 (16KB 共享字线)\n+ A4 (2–4KB LDPC)", "单次开闸感测整条 16KB 物理页并强制读满 ECC 码字；RAF_phys = P_phys / S_req", "读 64B–512B 时物理 RAF 达 32×–256×，通道有效放大 8×–64×", "4KB 原生小页（XL-FLASH）、分段字线子页局部感测（512B–2KB）、分层短码 ECC"],
        ["写放大\n(WAF)", "A2 (先擦后写 +\n16–64MB 大块擦除)", "禁止原地覆写→异地追加→GC 搬迁有效页；随机稳态 WAF = 1/(1−u) ≈ (1+OP)/(2·OP)", "7% OP 稳态随机写 WAF 达 3.5–5.5×；非对齐小写/冷热混写 >8–10×", "NVMe FDP / ZNS 生命周期物理隔离、PLP 大块聚合写、语义准入过滤（Gandalf）"],
        ["时延抖动\n(Tail Latency)", "A1 + A2 + A3\n(读写不对称 + 漂移)", "µs 级读撞上 ms 级写/擦阻塞；老化与 VPASS 读干扰引发多轮 Read Retry/软 LDPC；GC 突发", "混载稳态 P99.9 较均值劣化 10–100×（主流 TLC 飙至 1–5+ ms）", "短位线 3µs SLC、≤10µs 原子 P/E 挂起、动态 Vref 校准、NVMe RRL 快败重算"],
        ["寿命耗竭\n(Endurance)", "A2 + A3\n(高压隧穿陷阱 +\n2^b 窄电压窗)", "高压隧穿累积氧化层陷阱；态数随 2^b 膨胀压窄窗口；T_life = (C·N_PE)/(W_host·WAF·365)", "SLC 100K → TLC 3K → QLC 1K P/E；KV 卸载无过滤下 1 DWPD 盘 <0.4 年报废", "短保持期松弛编程（延寿 10–50×）、写冷热分层（Write-on-Evict）、压缩降源头写"],
        ["小数据稀疏读\n(64B–2KB 墙)", "A1 + A2 + A4\n(阵列 + 码长 +\nFTL DRAM 墙)", "16KB 刚性开闸能耗 + 香农码长下限 + L2P 映射表随粒度反比爆炸（4TB @ 64B 需 256GB DRAM！）", "64B 稀疏读带宽利用率 <1%；传统页级 FTL 映射内存暴涨 64× 无法落地", "XL-FLASH 512B 子页 + 512B 短码 + 盘内 CXL 64B 缓存 + 无页表直算/Burst-FTL"],
    ], font_size=7.9),  # Table 4
    callout(
        "第 3 章第一性原理总纲（理解一切 SSD 创新与 AI 存储瓶颈的“总钥匙”）：",
        "NAND 闪存的几乎全部工程难题并非控制器写得不够好，而是“4F² 超高密度串联阵列 + 20 V 块擦除量子隧穿 + 恒定电压窗 2^b 切分”这组物理原罪在不同工作负载下的必然投影。任何脱离物理公理的纯软件修补都存在理论极限——唯有同时在介质电路（短位线/CBA/子页感测）、编码纠错（短码/分层/非对称容错）与主机–设备契约（FDP/RRL/无映射行读/CXL 缓存）三层协同松绑，才能突破上述五大铁律。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 3: Device Physics & Low-Latency Mechanisms =================
    h2("4. 底层物理机制洞察：XL-FLASH 如何突破 3 µs 极限"),
    h3("4.1 一次 NAND 读操作（tR）的四阶段拆解与 pSLC 下限"),
    get(18),
    replace_in_op(get(19), [
        ("图 1 基于 Kioxia", "图 6 基于 Kioxia"),
        ("tPROG = 75 µs）", f"tPROG = 75 µs）{C('kouchi2020')}"),
        ("第 3 代 CBA 技术披露", f"第 3 代 CBA 技术披露 {C('xlflash3_2026')}"),
    ]),

    h3("4.2 六大底层硬件降延机制"),
    get(21),
    get(22),
    replace_in_op(get(23), [("（ISSCC 2020）", f"（ISSCC 2020 {C('kouchi2020')}）")]),
    get(24),
    get(25),
    replace_in_op(get(26), [("2026 年 11 月展示的第 3 代 XL-FLASH", f"2026 年 11 月展示的第 3 代 XL-FLASH {C('xlflash3_2026')}")]),
    get(27),

    h3("4.3 同代 3D NAND 四种形态底层对比"),
    replace_in_op(get(28), [("表 2 从芯片目标函数", "表 6 从芯片目标函数")]),
    get(29),  # Table 4
    get(30),

    h3("4.4 跨介质 4KB 请求基础时延拆解、组成与核心特长全景"),
    p(
        f"从芯片级物理时序跨越到系统级实测，一次无队列冲突（QD1）、无读重试的 4KB 随机 I/O 请求，其端到端基础时延由四个串联环节构成：（1）主机软件栈与互联总线（Host + PCIe/NVMe 或内存控制器）——Linux 内核中断路径常规耗时 12–18 µs，切换至 SPDK / io_uring IOPOLL 轮询模式可压至 3–5 µs（其中 PCIe Gen5 x4 传输 4KB 仅需 ~0.5–1 µs）{C('aliyun2026')}；（2）SSD 主控前端解析、L2P 映射查表与 ECC 编解码——随介质纠错强度从 3–6 µs（Optane / XL-FLASH 轻量硬判决）递增至 14–25 µs（TLC/QLC 高强度 LDPC）{C('cola2026', 'benchmarks2026')}；（3）NAND 通道总线传输（tDMA）——按 4.8 GT/s 传 4KB 仅需 0.85 µs，传统低速工控 SLC 则需 2.5–10 µs；（4）介质本体物理操作（读感应 tR 或写编程 tPROG）{C('kouchi2020', 'xlflash3_2026')}。图 7 直观对比了从 HBM/DRAM 到高密 QLC 各形态在 4KB 读路径上的四段占比迁移，以及 4KB 写路径上“前台 PLP 缓存 ACK 假象”与“后端真实介质落盘”的巨大落差：",
        space_below=6,
    ),
    p("表 7 综合汇总了八大介质形态完成一次 4KB 读/写请求的基础时延、端到端四段构成、主导瓶颈及各自在存储架构中的核心特长与短板：", space_below=6),
    std_table([
        ["介质形态", "4KB 读基础时延\n(SPDK 轮询 / 中断)", "4KB 读端到端组成拆解\n(主机 / 主控ECC / 总线 / tR)", "4KB 写基础时延\n(前台 ACK vs. 真实落盘)", "主导瓶颈与核心特长（Sweet Spot）"],
        ["HBM3E / HBM4\nDDR5 / DDR4\n(内存层级参照)", "~0.07–0.09 µs (HBM)\n~0.15–0.25 µs (DDR)\n(首字 60–100 ns)", "无块协议栈/无 FTL/无 ECC 迭代；纯内存控制器 + 突发传输", "与读完全对称\n(~0.07–0.25 µs 原地字节写)", "特长：亚微秒字节寻址、零写放大、极致带宽（HBM TB/s 级）。\n短板：易失、容量受限、成本达 $7–$36/GB（XL-FLASH 的 5–25×）。"],
        ["3D XPoint\n(Optane P5800X\n停产标杆)", "~7–10 µs (轮询)\n~16–20 µs (中断)", "主机 3.5 + 主控 3.0 + 总线 0.5 + 介质 1.5 µs", "前台 ~7 µs\n真实落盘 ~6–10 µs\n(无写缓存假象)", "主导瓶颈：主机协议栈与主控（占 ~80%）。\n特长：原地覆写、无块擦除、读写近乎零互扰，100 DWPD 极平坦尾时延；已停产。"],
        ["XL-FLASH Gen 3\n/ Z-NAND\n(专用 SLC SCM)", "~11–15 µs (轮询)\n~20–25 µs (中断)", "主机 3.5 + 主控/轻ECC 5.5 + tDMA 0.85 + tR 3.0 µs", "前台 ~6–8 µs (PLP)\n真实落盘 30–75 µs\n(4KB 原生页无合并)", "主导瓶颈：主机与主控（占 ~70%，tR 仅占 ~23%）。\n特长：4KB/512B 无读放大、16-Plane 单 Die 16+ GB/s 读、50–60 DWPD、几乎无 Read Retry；AI KV Cache / WAL 热层首选。"],
        ["XL-FLASH Gen 2\n(MLC 256Gb)", "~18–23 µs (轮询)\n~28–33 µs (中断)", "主机 3.5 + 主控 6.5 + tDMA 1.2 + tR ~9.0 µs", "前台 ~7–9 µs (PLP)\n真实落盘 80–150 µs", "主导瓶颈：介质与主控均衡（各约 45%）。\n特长：较 SLC 省 ~35% 成本（2–2.5× TLC），仍保留 16-Plane 与 4KB 页优势；“性价比 SCM”。"],
        ["TLC 降维 pSLC\n(复用 TLC Die)", "~33–40 µs (轮询)\n~45–52 µs (中断)", "主机 4.0 + 主控 10.0 + tDMA 1.3 + tR 18–22 µs", "前台 ~7–10 µs (PLP)\n真实落盘 100–250 µs\n(16KB 页)", "主导瓶颈：物理长字线 RC（tR 占 ~55%）。\n特长：零额外流片、30K–60K P/E 高耐久写缓冲；短板：16KB 读放大未消、容量折损 67%，性价比受挤压。"],
        ["传统独立 SLC\n(工控/车规/航天)", "~38–48 µs (轮询)\n~50–60 µs (中断)", "主机 5.0 + 主控 10.0 + 低速 tDMA 4.5 + tR 18–22 µs", "多无 PLP，直写落盘\n100–250 µs", "主导瓶颈：介质 tR + 慢接口（0.4–1.6 GT/s）。\n特长：−40~85°C 宽温、长供货周期、抗辐射与极端数据保持力；不面向数据中心高并发性能。"],
        ["主流 3D TLC\n(PCIe 5.0 旗舰\nBiCS8 / G9)", "~55–68 µs (轮询)\n~68–85 µs (中断)", "主机 4.0 + 主控/LDPC 14.0 + tDMA 1.3 + tR 40–45 µs", "前台 6–10 µs (PLP)\n真实落盘 350–1,200 µs\n(One-Shot 48–288KB)", "主导瓶颈：介质 tR（占 ~68–72%）。\n特长：性能、寿命（1–3 DWPD）与成本（$220–$320/TB）的最佳平衡，高并发纯读可达 3–5.5M IOPS；短板：混合写阻塞与老化 Read Retry 抖动。"],
        ["高密 3D QLC\n(2Tb Die\n60–245TB)", "~110–135 µs (轮询)\n~125–150 µs (中断)", "主机 4.0 + 重 LDPC 20.0 + tDMA 1.5 + tR 85–110 µs", "前台 10–15 µs (PLP)\n真实落盘 1.5–4.0 ms\n(16KB IU 易触发 RMW)", "主导瓶颈：16 态介质 tR（占 ~78%）与重 ECC。\n特长：极致单盘密度（245TB）与最低每 TB 成本（~$151/TB），适合大块顺序读/AI 语料湖；最忌 4K 随机小写。"],
    ], font_size=8.1),  # Table 5
    callout(
        "4KB 请求拆解的核心规律（瓶颈迁移律）：",
        "（1）主导瓶颈迁移：在 QLC 与主流 TLC 上，介质感应 tR 占整盘读时延的 68%–79%，优化软件栈收益有限（中断改轮询仅省 ~15%–20%）；而当介质进化到 XL-FLASH Gen 3（tR 3 µs）或 Optane 后，介质仅占 18%–23%，主机软件栈与主控一跃成为 70%+ 的主导瓶颈——此时是否采用 SPDK 轮询/CXL 直连，直接决定整盘时延是 ~13 µs 还是 ~23 µs（相差近一倍）。（2）4KB 写时延的“双面性”：所有带 PLP 电容的企业盘在轻载 QD1 下都能给出 6–12 µs 的写时延，但这只是 DRAM 缓冲的“借记”；唯有真实落盘 tPROG 与写入对齐粒度（XL-FLASH 4KB/30–75 µs vs. TLC 288KB/1.2 ms vs. QLC 512KB/4 ms）决定高并发稳态下的写吞吐天花板与读干扰强度。",
        bg="#fef7e0",
        label_color="#b06000",
        font_size=9.8,
    ),

    # ==========================================================================
    # Chapter 5 (NEW STANDALONE CHAPTER): Samsung Z-NAND Deep Dive
    # From Gen 1 SZ985 / 983 ZET to 2025-2026 AI Revival (GIDS & 3D zNAND-O)
    # ==========================================================================
    h2("5. 三星 Z-NAND 深度专题剖析：从初代 SZ985 到 2025–2026 AI 复兴与 zNAND-O 封装级演进"),
    p(
        f"如果说第 4 章深度剖析的 Kioxia XL-FLASH 代表了“十年如一日打磨独立超快盘与 16-Plane 512B 细粒度”的演进范式，那么三星（Samsung Electronics）的 Z-NAND 则是存储级内存（SCM）闪存阵营中历史最早、路径转型最剧烈的另一大支柱 {C('znand2026', 'koh2019ull')}。自 2016 年率先推出狙击 Intel Optane 的初代 Z-NAND 以来，该技术经历了“2017–2019 商业高光 → 2020–2024 沉寂蛰伏 → 2025–2026 借 AI 浪潮双轨强势复兴”的完整十年周期，并在 FMS 2025/2026 与 GMIF 2026 演进出“云端 GPU 直连（GIDS）+ 端侧 3D TSV 堆叠封装（zNAND-O）”的颠覆性架构 {C('znand_revival2025', 'znando2026')}。本章对三星 Z-NAND 的历代底层微架构、真实系统基准表现、AI 双轨路线及与 XL-FLASH/Optane 的战略分野展开系统深挖。",
        space_below=6,
    ),

    h3("5.1 十年演进脉络：从“狙击 Optane”到沉寂五年，再到 AI 时代双轨复兴（2016–2028）"),
    bullet_item(
        "第一阶段（2016–2019，Gen 1 商用破冰）：",
        f"2016 年 FMS 三星首次披露 Z-NAND 概念，2017–2018 年量产旗舰 OEM 盘 SZ985（240 GB / 800 GB）与面向渠道/企业服务器的 HHHL 扩展卡 983 ZET（480 GB / 960 GB），正面迎战 Intel 基于 3D XPoint 相变介质的 Optane DC P4800X/905P {C('znand2026', 'znand_revival2025')}。三星的核心商业逻辑极度务实：不另起炉灶新建昂贵的新型相变晶圆厂，而是复用成熟的 48 层 3D V-NAND 产线，通过单比特 SLC 模式与电路重构，以低于 Optane 的单 GB 成本实现接近内存级的 3 µs 裸介质读时延。",
    ),
    bullet_item(
        "第二阶段（2019–2024，Gen 2 MLC 试探与五年沉寂期）：",
        "为压低单 TB 成本并突破单盘容量天花板（迈向 1.6 TB / 3.2 TB），三星于 2018–2019 年预览了 2-bit MLC 构型的第二代 Z-NAND（裸读时延放宽至 ~12–20 µs）。然而在 2020–2024 年间，SCM 赛道遭遇双面夹击：一方面 Intel Optane 因 3D 堆叠层数停滞（仅 2–4 层）与巨额亏损于 2022 年黯然退市；另一方面主流 PCIe 4.0/5.0 3D TLC SSD 叠加服务器大内存 DRAM 已满足绝大多数传统数据库与云存储需求，导致高溢价单盘 Z-NAND 陷入商业沉寂长达五年——同期唯有 Kioxia 坚持迭代 XL-FLASH Gen 1 → Gen 2 → Gen 3。",
    ),
    bullet_item(
        "第三阶段（2025–2028，AI 时代双轨战略复兴）：",
        f"随着大模型推理遭遇 HBM 容量墙、Agentic KV Cache 爆发以及端侧万亿参数模型（如 Kimi K2-1T）对统一内存（UMA）成本的冲击，三星于 2025–2026 年连续出牌重启 Z-NAND 品牌并彻底跳出传统“替代 Optane”定位 {C('znand_revival2025', 'znando2026')}：路线 A（FMS 2025）面向 AI 数据中心重启新一代 Z-NAND，以 GPU 发起直访存储（GIDS）瞄准 15× 性能跃升与 80% 功耗削减；路线 B（FMS 2026 & GMIF 2026）推出 3D 堆叠封装级 zNAND-O，将 4/8 层 TSV SLC 闪存直接键合在逻辑控制基片之上并通过 UCIe 直连 NPU/MPU，剑指 2028 年量产。",
        space_below=5,
    ),
    p(
        "图 8 全景展示了三星 Z-NAND 的十年三段演进脉络、初代 SZ985 的“超通道（Super-Channel）”微架构解剖，以及 2025–2028 年云端 GIDS 与端侧 3D 堆叠 zNAND-O 双轨架构：",
        space_above=2, space_below=6,
    ),

    h3("5.2 初代 Z-NAND（SZ985 / 983 ZET）微架构解剖与系统级实证"),
    p(
        f"虽然三星官方对初代 Z-NAND 芯片电路长期秘而不宣（仅统称“独特电路设计的低时延 V-NAND”），但 KAIST/Yonsei 团队在 USENIX OSDI '18 与 arXiv:1912.06998《Faster than Flash》中对真实 800 GB SZ985 工程样机开展了迄今最详尽的微架构与软件栈实证剖析 {C('koh2019ull')}，结合 StorageReview 与 Tom's Hardware 对商用 983 ZET 的实测 {C('znand_revival2025')}，完整还原了其四大核心机理与一处致命短板：",
        space_below=4,
    ),
    bullet_item(
        "微架构机理 1 — 48 层 3D V-NAND SLC 魔改与 2–4 KB 超小物理页：",
        f"初代 Z-NAND 基于三星成熟的 48 层 3D CTF V-NAND 工艺改造，强制运行于 1-bit/cell SLC 模式（仅需 1 次 Vref 感测），同时大幅截短阵列字线/位线以压缩分布 RC 延迟，并将物理页（Page）粒度从同期主流 8–16 KB 骤缩至 2–4 KB {C('koh2019ull', 'znand_revival2025')}。最终达成裸介质读时延 tR = 3 µs（较同期主流 3D V-NAND/BiCS 快 15–20×）、编程时延 tPROG = 100 µs（快 6.6–7×）。",
    ),
    bullet_item(
        "微架构机理 2 — “超通道（Multiple Super-Channel）”双通道成对条带化：",
        f"这是初代 Z-NAND 整盘架构最具巧思的设计 {C('koh2019ull')}：利用 2 KB 小页特性，Phoenix 主控将主机的每一次 4 KB 随机读/写请求硬拆为两个 2 KB 子操作，通过成对绑定的两条物理通道（构成 1 个 Super-Channel）同步并发下发至不同 Die，并在硬件层内置专用时序偏斜自动校正电路（Skew Compensation）消除双通道到达抖动。此举直接把 4 KB 总线传输时间 tDMA 砍半、有效通道并行度翻倍。",
    ),
    bullet_item(
        "系统级实测规律 — 轮询压至 9.6 µs 与“低队列饱和定律”：",
        f"在真实 800 GB SZ985 实测中 {C('koh2019ull')}：（1）QD1–4 随机读均值仅 15.9 µs（较同期常规 NVMe TLC SSD 82.9 µs 快 5.2×），开启 Linux 轮询模式（Polling）后 4 KB 读/写时延进一步压至 9.6 µs / 9.2 µs（对比中断模式 11.8 µs / 11.2 µs 缩减 16.3% / 13.5%）；（2）颠覆传统 NVMe 需靠百级深队列才能吃满带宽的认知，SZ985 仅需 QD = 8（最坏 QD = 16）即可吃满 100% 读带宽与 87%–90% 写带宽，证明极低介质时延下深队列软件栈反而沦为冗余负担；（3）99.999% 五个九尾时延（SZ985 标称 < 90 µs）彻底规避了常规 NVMe SSD 读 17.9× / 写 108× 的尾时延崩塌。",
    ),
    bullet_item(
        "实测阿喀琉斯之踵 — 依然受制于 NAND 物理公理的稳态随机写短板：",
        f"商业横评（StorageReview / Tom's Hardware / Yole）对 983 ZET（Phoenix 主控 + 480/960 GB + 8.5–10 DWPD，零售约 $2.08/GB）与 Intel Optane 905P/P4800X 的正面对决揭示了本质差异 {C('znand_revival2025')}：纯 4 KB 随机读上，983 ZET 以 750K–800K IOPS（实测 QD1–4 仅 25 µs）全面反超 Optane P4800X（550K IOPS）；但一旦切入持续高并发随机写或 70/30 混合负载，983 ZET 稳态随机写骤降至仅 60K–75K IOPS（OEM 版 SZ985 因更大 OP 与 30 DWPD 调优为 170K IOPS），QD128 写时延飙升至 1.6–2.0 ms（而原地覆写的 Optane 始终稳守 ~0.2 ms）。这从反面印证了第 3 章第一性原理：即便将 SLC 做到 3 µs 读，只要底层仍服从“先擦后写 + 后台 GC”，重度随机写与混合稳态的尾时延天花板依然逊于相变内存。",
        space_below=5,
    ),

    h3("5.3 2025–2026 AI 复兴双轨架构：云端 GIDS 直连与端侧 3D 堆叠 zNAND-O"),
    p(
        f"2025–2026 年，三星不再执着于在通用块存储赛道与 TLC/Optane 缠斗，而是依托其全栈晶圆键合（Wafer Bonding）能力（与 zHBM、400+ 层 V10 BV-NAND 构成“AI 3D 内存三剑客”），将 Z-NAND 精准拆分为云端与端侧两条独立演进路线 {C('znand_revival2025', 'znando2026')}：",
        space_below=4,
    ),
    bullet_item(
        "路线 A（数据中心云端 AI）— 复兴版 Z-NAND + GPU 发起直访存储（GIDS，FMS 2025）：",
        f"三星存储事业部副总裁在 2025 年 8 月披露，新一代数据中心 Z-NAND 专为 AI GPU 集群设计，核心目标为较传统 NAND 闪存实现最高 15× 性能跃升与高达 80% 功耗削减 {C('znand_revival2025')}。系统级最大革新是原生引入 GPU-Initiated Direct Storage Access（GIDS）技术——允许 GPU 直接向 Z-NAND SSD 发起细粒度存储访问，彻底旁路 CPU 控制面与主机 DRAM 拷贝（这与后文第 10.2.2 节学术界 Tutti 论文揭示的“CPU 控盘造成 70%–80% GPU 气泡”完全同频共振！）。在三星 2026 年数据中心全谱系中，该层将作为热 KV Cache 与热点权重缓存，与 PCIe Gen6 旗舰盘 PM1763（V-NAND TLC）、紧凑型 256 TB 容量盘 BM1773（V9 QLC）及 CXL 混合内存模组 CMM-H 形成四级协同 {C('znando2026', 'cxlkvstore2026')}。",
    ),
    bullet_item(
        "路线 B（端侧 / 边缘 AI 封装级革命）— 3D 堆叠 zNAND-O（FMS 2026 & GMIF 2026）：",
        f"针对 2030 年端侧/边缘 AI 模型突破 1 万亿参数（1T）、传统全 DRAM 统一内存（UMA）成本失控的痛点，三星于 2026 年 8 月 FMS 及 10 月深圳 GMIF 首次展示实体架构模型 zNAND-O（On-Device）{C('znando2026')}。其彻底摒弃外部 PCIe SSD 形态，采用 4 层与 8 层硅通孔（TSV）垂直堆叠的高性能 SLC V-NAND/BV-NAND 裸片，直接键合在集成控制器（Ctrl）与 UCIe PHY 的逻辑基片（Logic Base Die）上方，与 NPU/MPU 在同一先进封装内通过标准 UCIe 互连（支持 Scale-Up 与 Scale-Out），目标 2028 年前后量产。官方实测与仿真数据显示：zNAND-O 可交付 10× 于 DRAM 的位密度以及 7× 于传统 NAND 的读带宽与读能效；在基于月之暗面 Kimi K2-1T（万亿参数 MoE 模型）的系统级仿真中，采用 NPU + zNAND-O 协同架构可在同等推理性能下将内存总成本削减至原来的 1/4（直降 75%），并容纳近 2× 更大规模的模型！",
    ),
    bullet_item(
        "底层制造底座 — V10 BV-NAND（400+ 层晶圆键合，FMS 2026 创新奖）：",
        f"支撑下一代 Z-NAND 与 zNAND-O 的共同工艺底座是三星第 10 代 Bonding V-NAND（V10 BV-NAND，对应 ISSCC '25 Paper 30.1）{C('znando2026')}：告别沿用十年的 COP（CMOS Under Array）单晶圆制程，正式转向与 Kioxia CBA / YMTC Xtacking 同源的双晶圆混合键合（W2W Bonding），在 400+ 层高堆叠下实现 28 Gb/mm² 存储密度与高达 5,600 MT/s 的行业领先接口速率，为高并发低时延读出提供了前所未有的外围逻辑自由度。",
        space_below=5,
    ),
    p("表 8 纵览三星 Z-NAND 家族从 2017 年初代产品至 2026–2028 年 AI 复兴路线图及底层 V10 BV-NAND 底座的关键规格演进：", space_below=5),
    std_table([
        ["代际 / 产品型号", "发布 / 目标量产", "介质架构与封装形态", "页粒度 / 互联接口", "核心时延与吞吐指标", "耐久度 / 核心定位"],
        ["Gen 1 OEM 旗舰\nSZ985 (Z-SSD)", "2017–2018\n(已商用)", "48L 3D V-NAND 魔改 SLC\n240 GB / 800 GB · 1.5GB LPDDR4", "2–4 KB 小页 + Super-Channel\nPCIe 3.0 ×4 / NVMe", "裸 tR 3 µs / tPROG 100 µs；整盘 12–20 µs 读（轮询 9.6 µs）；750K/170K IOPS；99.999% <90 µs", "30 DWPD (42 PBW @ 800GB)；数据库缓存、超低延存储层"],
        ["Gen 1 渠道企业版\n983 ZET (HHHL)", "2018.09\n(已商用)", "Low-Latency V-NAND SLC\n480 GB / 960 GB · Phoenix 主控", "2–4 KB 小页 + HHHL 卡\nPCIe 3.0 ×4 / NVMe 1.2", "3,400/3,000 MB/s；750K 读 / 60K–75K 写 IOPS；15 µs 顺序 / 25 µs 实测随机读；QoS 99.99% 30 µs", "8.5–10 DWPD (17.52 PBW)；~$2.08/GB；HPC 与低队列随机读"],
        ["Gen 2 预览版\nMLC Z-NAND", "2018–2019 预览\n(2020–24 沉寂)", "2-bit/cell MLC V-NAND\n目标 1.6 TB / 3.2 TB", "小页优化 · 翻倍容量压低单 GB 成本", "读时延放宽至 ~12–20 µs；随机写耐久低于 Gen 1 SLC", "因 Optane 退市与 PCIe 4/5 TLC 挤压未形成规模迭代"],
        ["AI 复兴·路线 A\n数据中心 Z-NAND", "FMS 2025.08 披露\n(面向 AI 集群)", "新一代超低时延 SLC/BV-NAND\n独立服务器 SSD 形态", "原生支持 GIDS（GPU 发起直访存储）\n旁路 CPU/DRAM · PCIe 6 / CXL", "官方目标：较传统 NAND 性能最高提升 15×、功耗降低最高 80%", "AI GPU 热 KV Cache / 热点权重高速池（协同 PM1763/BM1773）"],
        ["AI 复兴·路线 B\nzNAND-O (On-Device)", "FMS/GMIF 2026\n目标量产 ~2028", "4 层 / 8 层 TSV 堆叠 SLC\n键合于 Logic Base Die 上方", "封装内 UCIe 互连直连 NPU/MPU\n支持 Scale-Up & Scale-Out", "10× DRAM 位密度；7× 传统 NAND 读带宽与读能效；Kimi K2-1T 仿真内存降本 75%、容模 ~2×", "端侧 / 边缘万亿参数 AI 封装级近存层（破 UMA 内存墙）"],
        ["工艺底座参照\nV10 BV-NAND", "FMS 2026 获奖\n(ISSCC '25 30.1)", "400+ 层 1Tb TLC 晶圆键合\n(W2W Bonding V-NAND)", "28 Gb/mm² 密度\n5,600 MT/s (5.6 Gb/s/pin) I/O", "较 V9 (3,200 MT/s) I/O 提速 75%，为 Z-NAND/zNAND-O 提供高速逻辑基片", "下一代 PCIe 6.0 主力盘与 3D 堆叠闪存共同制造底座"],
    ], font_size=7.6),  # Table 8

    h3("5.4 深度横评：Samsung Z-NAND vs. Kioxia XL-FLASH vs. Intel Optane 路线分野与启示"),
    p(
        "将三星 Z-NAND 与第 4 章深度解析的铠侠 XL-FLASH 及已停产标杆英特尔 Optane（3D XPoint）置于同一坐标系下横向对标（表 9），可以洞察超低时延非易失介质阵营最深刻的架构分野与产业演化逻辑：",
        space_below=5,
    ),
    std_table([
        ["对比维度", "Samsung Z-NAND\n(SZ985 → GIDS Z-NAND / zNAND-O)", "Kioxia XL-FLASH\n(Gen 1/2 → Gen 3 CBA / GP2)", "Intel Optane\n(3D XPoint · P4800X / P5800X)"],
        ["物理介质与微缩性", "3D CTF V-NAND / BV-NAND 魔改 SLC；可随 3D 堆叠突破 400+ 层持续微缩。", "专用短位线 BiCS SLC（Gen 2 可选 MLC）；借 CBA 混合键合与 3D 堆叠稳步提密（Gen 3 密度 +70%）。", "相变交叉点存储（非 NAND）；3D 堆叠卡死在 2–4 层，无法随制程降本，2022 年停产。"],
        ["物理页与并行机制", "初代 2–4 KB 小页 + 主控双通道 Super-Channel 并发；zNAND-O 跃迁至 4/8 层 TSV + UCIe。", "原生 4 KB 页（Gen 3 专优 512B）+ 单 Die 16-Plane 极致片内并发（无需跨通道凑对即可高并发）。", "按字节/64B 缓存行原地寻址，无 Page/Block 擦除不对称，零垃圾回收。"],
        ["介质时延与写短板", "初代 tR 3 µs / tPROG 100 µs；整盘纯读 9.6–25 µs 极强，但 983 ZET 稳态随机写 60K–75K IOPS 暴露 GC 短板。", "Gen 1/2 tR ~4 µs / tPROG 30–75 µs → Gen 3 tR 3 µs；16-Plane + 小块擦除令混合读写稳态压制力优于初代 Z-NAND。", "介质读/写均 ~1–2 µs 且读写完全对称，整盘 7–10 µs，QD128 混载依然 ~0.2 ms（历史天花板）。"],
        ["耐久度与成本定位", "SZ985 30 DWPD / 983 ZET 8.5–10 DWPD（~$2.08/GB）；zNAND-O 目标比 DRAM 省 75% 成本。", "FL6 60 DWPD / Gen 3 预期 50–60 DWPD；~$1,000–$1,800/TB（约主流 TLC 4–6×）。", "60–100 DWPD；高昂专属晶圆厂摊销导致长期亏损（停产前 ~$2,500–$4,000/TB）。"],
        ["2026–2028 AI 战略分野", "经历五年沉寂后采取“双轨跳跃”：云端靠 GIDS 直连 GPU + CXL CMM-H；端侧直接切入封装级 3D 堆叠 zNAND-O（直指 HBF/近存）。", "十年连续深耕零断代：一方面推 PCIe 6.0 独立超快盘 GP2（18M+ IOPS / 512B），另一方面与 SanDisk 共推封装级 HBF 标准。", "已退出市场，但留下 3 µs 级 SCM 与确定性尾时延的行业参照系，由 XL-FLASH 与 Z-NAND 共同接棒。"],
    ], font_size=7.7),  # Table 9
    callout(
        "第 5 章战略洞察（三星 Z-NAND 给系统架构师的三条核心启示）：",
        f"（1）“低队列饱和”倒逼协议栈瘦身：KAIST 对 SZ985 的实证表明 {C('koh2019ull')}，一旦闪存裸读压至 3 µs，仅 8–16 队列即可打满带宽，此时软件中断与 CPU 控盘成为最大累赘——这正是三星 2025 年重启 Z-NAND 时将 GIDS（GPU 直访）而非单纯提频作为头号卖点的根本原因；（2）“写入与 GC 短板”是所有 NAND 型 SCM 的共同考题：初代 983 ZET 在纯读战胜 Optane 却在随机写败北的历史教训警示我们，AI 场景部署 Z-NAND / XL-FLASH 必须配合大块顺序刷写、Write-on-Evict 或 FDP 隔离，扬其微秒级随机读之长、避其高频随机小写 GC 之短；（3）封装级 3D 堆叠（zNAND-O vs. HBF）已成终极战场：当 Kioxia/SanDisk 推进数据中心 HBF 栈时，三星用 zNAND-O（TSV SLC + UCIe）率先打响端侧/边缘 3D 堆叠闪存卡位战，预示 2028 年后“闪存上封装”将从云端向边缘全面铺开。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ==========================================================================
    # Chapter 5 (MOVED BEFORE VENDORS): General-Purpose (Non-AI-Native) SSD
    # Drive Architecture Anatomy, Transaction-Driven Evolution (1995-2024) &
    # Milestone Research Nodes
    # ==========================================================================
    h2("6. 通用（非 AI-Native）SSD 盘体架构解剖、事务驱动演进史与领域里程碑研究节点（1995–2024）"),
    p(
        "承接第 3–5 章的 NAND 第一性原理与 XL-FLASH / Z-NAND 两大超低时延介质剖析，在进入五大原厂路线图（第 7 节）、商用长尾 SLA（第 8 节）以及大模型 AI-Native 学术前沿（第 10–14 节）之前，本章聚焦整盘系统视角：今天数据中心部署的每一块通用企业级 NVMe SSD，其控制器微架构、FTL 固件算法与主机协议契约，本质上都是在 1995–2024 年近三十年间围绕“通用计算与传统核心事务（文件存储、金融 OLTP 数据库、互联网 LSM-Tree 键值引擎、多租户云原生块存储）”逐步演化定型的。本章先自底向上解剖现代通用企业级 SSD 的盘体内部硬件与 FTL 五大核心引擎，再以驱动产业跃迁的核心事务为锚点，系统梳理非 AI-Native SSD 四大演进阶段及每个历史拐点的奠基性研究论文，最终点明通用范式迈向 AI-Native 范式的历史分水岭。",
        space_below=6,
    ),

    h3("6.1 现代通用企业级 SSD 盘体架构解剖：硬件组件、四级并行层次与 FTL 五大核心引擎"),
    p(
        f"如果说第 3 章揭示了单颗 NAND 闪存芯片的物理“原罪”（慢、易损、禁止原地写、大块擦除），那么整块 SSD 的盘体架构就是一部由硬件控制器、板载内存与闪存转换层（FTL）精密配合的“物理原罪掩蔽与并行放大机器”{C('agrawal2008', 'chen2009_2011')}。一块典型通用企业级 NVMe SSD 内部由四大物理子系统与五大 FTL 软件引擎构成：",
        space_below=4,
    ),
    bullet_item(
        "硬件子系统 1 — 主机前端接口与多队列引擎（Host Interface）：",
        "早期沿用面向机械硬盘设计的 SATA/AHCI（单队列、最大深度 32、带宽封顶 600 MB/s）与 SAS 接口；2011 年 NVMe 协议问世后直接挂接 PCIe 总线，提供高达 64K 队列 × 64K 深度、无锁 Doorbell 门铃机制与 MSI-X 每核中断/轮询，彻底打通了多核 CPU 到 SSD 主控的控制面瓶颈（PCIe 3.0 → 4.0 → 5.0 令整盘带宽从 3 GB/s 跃升至 14.8 GB/s）。",
    ),
    bullet_item(
        "硬件子系统 2 — 多核主控 SoC 与硬件加速流水线（Controller SoC）：",
        f"通常集成 8–16 颗低功耗嵌入式处理器核心（ARM Cortex-R / RISC-V），按职责划分为前端核（NVMe 协议解析与 DMA 引擎）、中端核（FTL 地址翻译、热冷识别与 GC 调度）与后端核（NAND 通道时序调度、Toggle/ONFI 物理层驱动），并硬化专用 LDPC 硬/软判决纠错引擎 {C('ldpcssd2013')}、AES-XTS 在线加密与元数据校验模块。",
    ),
    bullet_item(
        "硬件子系统 3 — 板载 DRAM 与掉电保护电容阵列（DRAM + PLP）：",
        f"企业级通用盘严格遵循约“1 GB DRAM / 1 TB NAND”（1:1000）的经典黄金配比，核心承接两大任务：（a）常驻全盘 4 KB 粒度逻辑到物理（L2P）页映射表，保障单次 O(1) 纳秒级查表；（b）构建写合并缓冲（Write Buffer），配合板上钽电容/超级电容阵列（Power-Loss Protection, PLP），使主机随机小写先写入高速 DRAM 即在 ~7–10 µs 返回确认（即后文第 15.2 节华为盘 VWC = 0 的底层支撑 {C('huawei2026')}），异常断电时由电容撑住数毫秒将脏数据安全刷入 NAND，消除传统盘的 fsync/Flush 性能悬崖。",
    ),
    bullet_item(
        "硬件子系统 4 — NAND 后端四级物理并行架构（4-Level Internal Parallelism）：",
        f"单颗 NAND 颗粒物理读写吞吐远低于主机总线，通用 SSD 依靠四级物理并发将其放大数十倍 {C('chen2009_2011', 'hu2011parallel')}：L1 通道级（Channel，典型 8–16 条独立闪存总线，完全并行传输与操作）→ L2 封装/片选级（Chip/Way/Package，同通道挂接多个 CE 封装，利用总线传输与介质感应交错隐藏时延）→ L3 晶圆级（Die/LUN，单封装堆叠 4–16 颗可独立执行读/写/擦状态机的 Die）→ L4 平面级（Plane，单 Die 内 2–4 个或 XL-FLASH 16 个共享地址译码但具备独立页缓冲器的子阵列，通过 Multi-Plane 指令同步操作）。",
    ),
    bullet_item(
        "固件核心 — 闪存转换层（FTL）五大引擎：",
        f"运行在主控 SoC 上的固件层把脆弱的裸闪存封装为标准块设备，包含五大闭环引擎：① 地址映射与日志管理（L2P/P2L 双向映射 + 异常掉电恢复，从早期块映射演化至按需页映射与全页映射 {C('lee2007fast', 'dftl2009')}）；② 垃圾回收（Garbage Collection，基于贪心/代价收益比选定受害块并平衡前台延迟）；③ 动态/静态磨损均衡（Wear Leveling，周期搬迁静态冷块防止局部提前磨穿）；④ 坏块管理与盘内冗余阵列（RAIN，跨 Die 条带化奇偶校验容忍整 Die 失效）；⑤ 可靠性巡检（Read Retry 电压表动态调优、Read Reclaim 读回收与后台数据刷新 {C('cai2017ieee', 'readretry2021')}）。",
        space_below=6,
    ),
    p(
        "图 9 上半部分解剖现代通用企业级 SSD 的盘体硬件组件、FTL 五大引擎与四级并行层次，下半部分按核心业务事务演进脉络梳理 1995–2024 年通用 SSD 四大代际及标志性研究节点：",
        space_above=4, space_below=6,
    ),

    h3("6.2 事务驱动的通用 SSD 三十年演进史（1995–2024）与里程碑研究节点"),
    p(
        "纵观近三十年发展，通用 SSD 的每一次架构革命都并非闭门造车，而是由当年最核心的商业数据事务（Workload Transactions）强力倒逼而成，清晰划分为四个历史阶段：",
        space_below=4,
    ),
    bullet_item(
        "阶段一（1995–2008）：嵌入式与机械硬盘替代期 —— “让闪存伪装成 HDD”",
        f"【驱动核心事务】便携式消费电子文件读写、早期工业存储卡与笔记本电脑启动盘替换机械硬盘（HDD）；操作系统与文件系统完全面向 512B 磁盘扇区原地覆写假设设计。【核心技术矛盾】早期 2D SLC/MLC 控制器 SRAM 极小，无法存下全盘页映射表；简单块级映射（Block-level FTL）一遇小随机写即触发整块拷贝崩溃。【里程碑研究节点】Lee 等人提出 FAST（ACM TECS '07）{C('lee2007fast')}，引入“顺序日志块 + 全相联随机日志块”的混合日志缓冲 FTL，将混合映射的随机写全合并开销削减一个数量级；微软研究院 Agrawal 等人发表经典奠基论文《Design Tradeoffs for SSD Performance》（USENIX ATC '08）{C('agrawal2008')}，首次系统建模并量化页/块尺寸、预留空间 OP、写缓冲、清理策略与片间条带化的全局权衡，正式奠定学术界 SSD 体系结构方法论。",
    ),
    bullet_item(
        "阶段二（2009–2013）：企业级 OLTP 数据库随机读写期 —— “释放四级并行与突破映射内存墙”",
        f"【驱动核心事务】金融账务交易、电商订单等关系型数据库（MySQL/Oracle/SQL Server）高并发 4 KB 随机读写（OLTP）与重做日志（WAL）同步落盘，对 IOPS 与微秒级响应提出严苛要求。【核心技术矛盾】（1）混合 FTL 在高并发纯随机 OLTP 下因日志块频繁全合并导致性能塌方；（2）主机软件栈不理解盘内并行结构导致实际吞吐远低于硬件上限；（3）SATA/AHCI 单队列（QD32）锁死多核并发；（4）2D MLC 制程微缩（2x/1x nm）令原始误码率飙升、读写阻塞恶化。【里程碑研究节点】Gupta 等人提出 DFTL（ACM ASPLOS '09）{C('dftl2009')}，首创“按需选择性缓存页级映射项”架构，借助工作负载时间局部性在极小片上缓存下达成近似纯页级 FTL 的随机写性能，直接推动现代页级 FTL 成为企业盘绝对主流；Chen 等人（ACM SIGMETRICS '09 & IEEE HPCA '11）{C('chen2009_2011')} 与 Hu 等人（ACM ICS '11 / IEEE TC '13）{C('hu2011parallel')} 首次实验解构并定量排定 SSD 四级并行优先级（Channel > Chip > Die > Plane），提出动态页分配与高级命令协同原则；同期，Wu 等人提出 P/E Suspend（USENIX FAST '12）{C('suspend2012')} 打破写/擦阻塞读困局，Liu 等人提出 Retention Relaxation（FAST '12）{C('retrelax2012')}，Zhao 等人发表 LDPC-in-SSD（FAST '13）{C('ldpcssd2013')} 奠定渐进感测软判决 LDPC 纠错基石；工业界则于 2011 年发布 NVMe 1.0 规范，终结 SATA 时代。",
    ),
    bullet_item(
        "阶段三（2014–2019）：互联网 KV 存储与闪存感知软件栈重构期 —— “消除双重日志放大（Log-on-Log Tax）”",
        f"【驱动核心事务】超大规模互联网键值存储（RocksDB/LevelDB LSM-Tree）、分布式对象存储、社交图谱与智能手机海量随机小文件。【核心技术矛盾】LSM-Tree 与日志文件系统在应用/OS 层执行异地追加写与 Compaction，下沉到黑盒 FTL 后又叠加第二层异地写与 GC（著名的“Log-on-Log 写放大灾难”），同时多流冷热数据混写同一擦除块引发 WAF 飙升与 3D TLC 长尾恶化。【里程碑研究节点】学术与工业界掀起“打破块接口黑盒、重构闪存感知软件栈”浪潮：Samsung Kang 等人提出 Multi-Stream SSD（USENIX HotStorage '14）{C('multistream2014')}，由主机显式标注数据生命周期 Stream ID 以物理隔离冷热块，成为十年后 NVMe FDP 的直接源头；Samsung Lee 等人发布 F2FS（USENIX FAST '15）{C('f2fs2015')}，以多头日志、擦除块对齐与自适应段清理成为首个大规模商用闪存原生文件系统；UW-Madison Lu 等人提出 WiscKey（USENIX FAST '16）{C('wisckey2016')}，敏锐利用 SSD 随机读远快于 HDD 的并行特性将 LSM-Tree 键与值物理分离，大幅消除大 Value 反复 Compaction 带来的写放大（吞吐提升 2.5–111×）；在长尾治理端，Hao 等人《Tail at Store》（FAST '16）{C('tailatstore2016')}、Yan 等人 Tiny-Tail Flash（FAST '17）{C('tinytail2017')} 与 MittOS（SOSP '17）{C('mittos2017')} 奠定云端毫秒级尾部可容忍基础；Bjørling 等人则以 LightNVM（USENIX FAST '17）{C('lightnvm2017')} 开创 Open-Channel SSD 探索，将物理并行几何直接暴露给 Linux 主机栈。同期，底层介质完成 2D 平面向 3D CTF TLC 跨越。",
    ),
    bullet_item(
        "阶段四（2020–2024）：云原生多租户确定性 SLA 与接口去税化期 —— “从黑盒块接口走向契约化存储”",
        f"【驱动核心事务】公有云多租户弹性块存储（AWS EBS / 阿里云盘古 / Azure Disk）、容器化微服务与 PB 级对象湖，核心诉求转向多租户隔离、P99.9 确定性 SLA 与极限压缩单 TB 硬件税（降低 OP 与 DRAM 成本）。【核心技术矛盾】传统块接口迫使大容量 TLC/QLC 盘维持 7%–28% OP 与高达数十 GB 的昂贵 L2P DRAM，同时多租户突发 GC 与高堆叠 3D NAND 老化 Read Retry 频繁击穿云端尾时延红线。【里程碑研究节点】Bjørling 等人发表 ZNS（USENIX ATC '21）{C('zns2021')}，将 Open-Channel 理念收敛标准化为 NVMe 分区命名空间（Zoned Namespaces），要求主机按大区顺序追加写入，几乎彻底消除了设备端随机 GC 税与高 OP 税（DRAM 映射开销亦骤降）；在确定性契约端，Li 等人 IODA（ACM SOSP '21）{C('ioda2021')} 与 RAIL（ACM TOS '21–'22）{C('rail2022')} 在全闪存阵列构建了基于快拒与冗余重构的强可预测接口；Kim 等人（ACM ASPLOS '21）{C('readretry2021')} 针对 3D NAND 提出系统化读重试削减；在工程落地端，针对 ZNS 改造成本高的问题，NVMe 2.0 生态吸收 Multi-Stream 精髓推出对现有应用高度友好的 NVMe FDP（柔性数据放置）{C('fdp2026')}，成为 2024 年后数据中心消除多租户与数据库 WAF 的事实标准。",
        space_below=6,
    ),
    p("表 10 系统梳理了 1995–2024 年通用（非 AI-Native）SSD 四大演进阶段的驱动事务、核心矛盾、里程碑研究节点与软硬件协同跨越：", space_below=6),
    std_table([
        ["演进阶段", "核心驱动业务事务", "底层介质与接口形态", "核心工程矛盾", "里程碑研究节点与核心贡献", "历史遗产与架构沉淀"],
        ["阶段一\n1995–2008\nHDD 兼容替代", "消费级文件读写、嵌入式盘、笔记本启动盘", "2D SLC / 早期 MLC；\nIDE / SATA (AHCI)", "极小片上 SRAM；块映射随机写合并崩溃；缺系统建模", f"FAST (TECS '07) {C('lee2007fast')} 混合全相联日志；Agrawal et al. (ATC '08) {C('agrawal2008')} 确立 SSD 设计权衡框架", "确立 FTL 伪装块设备范式与 OP/GC 权衡分析方法"],
        ["阶段二\n2009–2013\n企业 OLTP 爆发", "金融/电商关系型数据库 4KB 高并发随机 OLTP 与 WAL", "2D MLC 2x/1x nm；\nSAS → PCIe / NVMe 1.0", "混合 FTL 随机写塌方；内部并行未释放；读写阻塞与误码飙升", f"DFTL (ASPLOS '09) {C('dftl2009')}；Chen/Hu 四级并行理论 (HPCA/ICS '11) {C('chen2009_2011', 'hu2011parallel')}；P/E Suspend & RetRelax (FAST '12) {C('suspend2012', 'retrelax2012')}；LDPC-in-SSD (FAST '13) {C('ldpcssd2013')}", "定型 1:1000 全页映射 + PLP 缓存 + 四级并行调度 + NVMe + 软判决 LDPC"],
        ["阶段三\n2014–2019\n互联网 KV 重构", "超大规模 LSM-Tree (RocksDB)、对象存储、移动端小文件", "2D → 3D CTF TLC (32L–96L)；\nPCIe 3.0 / NVMe 1.2–1.3", "Log-on-Log 双重写放大；冷热混写致 GC 长尾恶化", f"Multi-Stream (HotStorage '14) {C('multistream2014')}；F2FS (FAST '15) {C('f2fs2015')}；WiscKey (FAST '16) {C('wisckey2016')}；Tail at Store / TinyTail / MittOS {C('tailatstore2016', 'tinytail2017', 'mittos2017')}；LightNVM (FAST '17) {C('lightnvm2017')}", "开创主机–盘语义协同、KV 分离、闪存原生文件系统与长尾治理学派"],
        ["阶段四\n2020–2024\n云原生与去税化", "公有云多租户块存储、容器微服务、PB 级冷温数据湖", "3D TLC/QLC (128L–232L)；\nPCIe 4.0–5.0 / NVMe 2.0", "黑盒块接口高 OP/高 DRAM 税；多租户 GC 互扰与 3D Read Retry 长尾", f"ZNS (ATC '21) {C('zns2021')}；IODA (SOSP '21) {C('ioda2021')}；RAIL (TOS '22) {C('rail2022')}；Read-Retry Opt (ASPLOS '21) {C('readretry2021')}；NVMe FDP 标准化 {C('fdp2026')}", "形成分区/柔性放置去税化标准与多租户确定性 SLA 契约"],
    ], font_size=7.7),  # Table 7

    h3("6.3 历史分水岭：为何三十年沉淀的通用 SSD 范式在 AI-Native 时代遭遇结构性失灵？"),
    p(
        "对照第 6.1–6.2 节沉淀的经典通用 SSD 体系与后文第 10–14 节将深入剖析的大模型负载特征，可以清晰看到 2025 年之后的 AI-Native 存储变革并非线性迭代，而是对通用 SSD 四大底层隐含假设的结构性颠覆：",
        space_below=4,
    ),
    bullet_item(
        "颠覆一 — 从“CPU 控盘 + 4 KB 块 I/O”转向“GPU 百万并发直驱 + 512B/变长张量语义”：",
        f"通用 SSD 的 NVMe 队列与 PRP/4 KB 页假设由 CPU 逐条发起 I/O，而大模型推理单次重载 128K KV 可产生数十万块散点对象，CPU 逐块发包直接制造 70%–80% GPU 气泡（Tutti {C('tutti2026')}）；同时 Engram 与稀疏检索要求 512B–2KB 细粒度点查，直接撞上传统 4 KB 页映射的 256 GB DRAM 爆炸墙（第 3.3 节）。",
    ),
    bullet_item(
        "颠覆二 — 从“读安全、写耗寿”转向“纯热读同样致死（Read Disturb 雪崩）+ 瞬态 KV 日百 TB 杀盘”：",
        f"通用 OLTP 盘默认只读无害、靠 1–3 DWPD 即可服役 5 年；但在 AI 推理中，常驻模型权重与热点 Prefix 的亿级循环热读会引爆 22%–84% 读干扰掉速与数百 GB 隐式写（POMACS '26 {C('readdisturb2026')}），而 Agentic KV Cache 每日 81–240 TB 写入更是直接把通用 1 DWPD TLC 盘在 0.2–0.4 年内写穿（Gandalf {C('gandalf2026')}）。",
    ),
    bullet_item(
        "颠覆三 — 从“强一致黑盒无限重试”转向“对象语义分级容错与快速失败重算”：",
        f"通用金融事务绝对不允许丢弃一字节，迫使 SSD 在老化后耗费毫秒级软判决 LDPC 死磕纠错；而大模型中的派生 KV Cache 可由 GPU 毫秒内重算，通用盘的强重试反而成为最致命的 TTFT/TPOT 尾时延元凶，亟需通过 NVMe RRL 快败契约与权重/KV 分级校验（后文第 13.2.4 节 {C('sdc2026')}）解绑。",
    ),
    bullet_item(
        "颠覆四 — 从“单机外置 PCIe 盘”转向“封装内 HBF + CXL 共享池 + 近存计算多级连续谱”：",
        f"三十年来通用 SSD 始终停留在 PCIe 通道末端的孤立外设位次；面对单卡带宽墙与多卡显存孤岛，下一代 AI 存储正依托 XL-FLASH、HBF 垂直堆叠（FLINT / FlashAccel {C('flint2026', 'flashaccel2026')}）、CXL 内存池化（Beluga / CXL-PNM {C('beluga2026', 'cxlpnm2025')}）与 FDP 确定性盘阵重塑整个数据中心内存语义层。",
        space_below=6,
    ),
    callout(
        "第 6 节核心启示（承前启后的历史坐标）：",
        "理解通用（非 AI-Native）SSD 从 1995 到 2024 年的三十年演进史——从 FAST/Agrawal 的基础权衡、DFTL/四级并行释放 OLTP、Multi-Stream/F2FS/WiscKey 消除 Log-on-Log 放大，到 ZNS/IODA/FDP 去税化与确定性契约——不仅能看清当今每一块商用盘（如后文第 15.2 节华为 Gen5 盘）为何长成今天的模样，更能精准识别哪些经典机制（四级并行、FDP 隔离、P/E 挂起、短保持期）可以继承放大，哪些旧范式假设（CPU 逐块控盘、全盘 4 KB 映射表、无差别毫秒级重试）必须在 AI-Native 时代果断扬弃。",
        bg="#fef7e0",
        label_color="#b06000",
        font_size=9.5,
    ),

    # ================= SECTION 4: Industry Landscape & Vendor Architectures =================
    h2("7. 全球五大头部厂商架构路线图与收敛趋势"),
    h3("7.1 五大原厂 SLC / 低时延与主流 TLC 架构全景"),
    get(51),
    p(f"表 11 横向对比了 Kioxia/SanDisk、Samsung、SK hynix/Solidigm、Micron 与 YMTC 在主力 TLC 代际、外围键合架构与超低时延介质布局上的核心差异 {C('xlflash3_2026', 'znand2026', 'benchmarks2026')}：", space_below=6),
    get(52),  # Table 6

    h3("7.2 2025–2026 三大底层技术收敛趋势"),
    get(53),
    get(54),
    get(55),
    get(56),

    # ================= SECTION 5: Tail Latency & P99.9 SLA =================
    h2("8. SSD 长尾时延行业现状与 P99.9 ≤ 100–200 µs SLA 攻关"),
    replace_in_op(get(91), [("本章结合", "本节结合")]),

    h3("8.1 商业 SSD 长尾时延行业水位与“口径陷阱”"),
    replace_in_op(get(93), [("图 5 汇总了", "图 10 汇总了")]),
    replace_in_op(get(94), [("表 7 进一步整理了", "表 12 进一步整理了"), ("原厂白皮书）长尾实测数据：", f"原厂白皮书 {C('benchmarks2026', 'znand2026')}）长尾实测数据：")]),
    get(95),  # Table 7
    get(96),

    h3("8.2 端到端时延预算与六大技术壁垒"),
    get(98),
    replace_in_op(get(99), [("FAST '12 之后", f"FAST '12 {C('suspend2012')} 之后")]),
    get(100),
    get(101),
    get(102),
    get(103),
    replace_in_op(get(104), [("阿里云 FAST '26 论文", f"阿里云 FAST '26 论文 {C('aliyun2026')}")]),

    h3("8.3 行业前沿研究与全栈攻关路线（L1–L4）"),
    get(106),
    replace_in_op(get(107), [("DapuStor FAST NAND（X5900P）", f"DapuStor FAST NAND（X5900P）{C('benchmarks2026')}")]),
    replace_in_op(get(108), [
        ("ASPLOS '21（Mutlu 团队）", f"ASPLOS '21（Mutlu 团队）{C('readretry2021')}"),
        ("DAC '26 COLA 码字级低时延译码", f"DAC '26 COLA 码字级低时延译码 {C('cola2026')}"),
        ("FAST '17 TinyTailFlash", f"FAST '17 TinyTailFlash {C('tinytail2017')}"),
        ("ACM TOS '21/22 RAIL", f"ACM TOS '21/22 RAIL {C('rail2022')}"),
    ]),
    replace_in_op(get(109), [
        ("（arXiv:2610.02676v3）", f"（arXiv:2610.02676v3 {C('fdp2026')}）"),
        ("Micron 亦实测 FDP 可在低时延盘上再降 30% 长尾", f"Micron 亦实测 FDP 可在低时延盘上再降 30% 长尾 {C('cola2026')}"),
        ("SOSP '21 IODA", f"SOSP '21 IODA {C('ioda2021')}"),
        ("SOSP '17 MittOS", f"SOSP '17 MittOS {C('mittos2017')}"),
        ("FAST '16《Tail at Store》", f"FAST '16《Tail at Store》{C('tailatstore2016')}"),
    ]),
    replace_in_op(get(110), [
        ("阿里云 FAST '26 发布的 RISTRETTO", f"阿里云 FAST '26 发布的 RISTRETTO {C('aliyun2026')}"),
    ]),
    replace_in_op(get(111), [("表 8 总结了", "表 13 总结了")]),
    get(112),  # Table 9
    replace_in_op(get(113), [("配合第五章 TCO 分析", "配合第 9 节 TCO 分析")]),

    # ================= SECTION 6: Cost Structure & TCO =================
    h2("9. 成本结构、2026 年底行情与内存层级 TCO 对比"),
    h3("9.1 2025–2026 超级周期背景与“成本–时延”帕累托边界"),
    replace_in_op(get(72), [("TrendForce 预计 2027 年第一季度 NAND 合约价持平至下跌 5%。", f"TrendForce 预计 2027 年第一季度 NAND 合约价持平至下跌 5% {C('pricing2026')}。")]),
    replace_in_op(get(73), [("图 4 汇总了", "图 11 汇总了"), ("因此，本章同时", "因此，本节同时")]),

    h3("9.2 结构性成本倍率：比特密度与外围面积的双重“税”"),
    get(75),
    get(76),
    replace_in_op(get(77), [("TrendForce（2026 年 8 月）", f"TrendForce（2026 年 8 月 {C('pricing2026')}）")]),
    get(78),
    get(79),

    h3("9.3 2026 年 12 月绝对价格锚点与 2027 趋势（含 DDR4/DDR5/HBM 参照）"),
    replace_in_op(get(81), [("表 6 将上述倍率", "表 14 将上述倍率")]),
    get(82),  # Table 9

    h3("9.4 TCO 洞察：XL-FLASH 为何“贵而不贵”与 DDR4 旧代溢价"),
    get(84),
    replace_in_op(get(85), [("本章价格区间推算", "本节价格区间推算")]),
    get(86),
    get(87),
    get(88),
    replace_in_op(get(89), [("本章绝对价格", "本节绝对价格")]),

    # ================= SECTION 7: LLM-on-NAND (I) Tail Latency & Prefix/KV =================
    h2("10. 大模型负载下的 NAND 学术研究（一）：长尾时延、Prefix 共享与冷 KV 调度"),
    p(
        "随着大语言模型（LLM）向百万 Token 长上下文、多轮 Agentic 工作流、稀疏注意力（Sparse Attention）与十亿级向量 RAG 演进，模型权重、KV Cache 与知识库全面突破 GPU HBM 与主机 DRAM 的容量天花板，大规模下沉至 NAND 闪存层级。2024–2026 年间，FAST、SOSP、OSDI、MICRO、HPCA、ACL 等顶会及预印本涌现出大量面向“大模型 + NAND/SSD”的系统与体系结构研究。图 12 汇总了大模型负载映射到 NAND 闪存的四维学术研究全景与代表论文矩阵：",
        space_below=6,
    ),
    h3("10.1 问题机理：为什么大模型推理、Prefix 复用与 RAG 检索极易引爆 NAND 尾时延"),
    p(
        "在传统数据库之外，大模型推理（TTFT 首字时延 / TPOT 字间时延 SLO）与 RAG 检索对 NAND 长尾时延提出了全新的挑战。当 KV Cache 或向量索引卸载到 SSD 后，负载特征会同时触发四类尾时延放大器：（1）粒度错配放大——稀疏注意力与 PagedAttention 仅需读取少量被选中的 Token 块（常不足 4KB），但在 16KB 物理页、大并发队列的 SSD 上会退化为海量碎散随机读；（2）CPU 控制路径瓶颈——即使启用 GPUDirect Storage（GDS）省去 Host 拷贝，CPU 仍需逐块发起每条 NVMe I/O，在数十万碎片块下造成 70%–80% GPU 气泡；（3）多轮 Agentic 读写互扰——并发 KV 落盘写入与后台 GC 会争抢 SSD 内部通道与缓存，实测导致 SSD 读带宽骤降约 60%，直接拉爆 Append-Prefill 阶段尾时延；（4）RAG 两阶段串行叠加——磁盘向量图检索（多跳随机读）结束后再串行发起数百至数千篇 Top-K 原文随机读，使工业级大 K（K = 100–3,000）尾时延成倍恶化。",
        space_below=6,
    ),
    h3("10.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        f"10.2.1 SolidAttention（USENIX FAST '26，Zheng et al.，上海交大 IPADS）{C('solidattn2026')}",
        "针对消费级 PC（仅 8–16 GB DRAM、6–8 GB 显存）运行 128K 长上下文推理时，8B 模型单 KV Cache 即占 16+ GB（超权重 4×）的困境，论文将动态稀疏注意力卸载到 SSD 时的端到端时延拆解为“块选择 + 散点随机读 + 注意力计算”：传统动态稀疏（Quest/InfLLM）按上下文将 KV 切块并提取代表向量，解码时选 Top-k 块（Score_b = q · id_b），但 K、V 分离存储导致单次读取粒度减半、I/O 次数翻倍，且增大逻辑块尺寸会直接劣化模型精度。",
        "三大软硬协同机制：（a）零开销 Token 级 K/V 交错合并（Consolidation）——在模型初始化阶段直接预拼接权重矩阵 W_KV = Concat(W_K, W_V)，通过单次矩阵乘法直接生成 Token 级交错排列的 [K_t, V_t] 连续布局，免去运行时重排开销，在不改变块内 Token 数（零精度损失）的前提下将单次 SSD 传输粒度翻倍、I/O 请求数减半；（b）投机式跨步预取器（Speculative Prefetcher）——利用相邻解码迭代间 Top-k 稀疏块集合的高度重合性，提前异步触发下一轮高概率 KV 块的 SSD 读取；（c）SSD 感知微任务 DAG 调度器——将层内计算与异步磁盘读取拆解为细粒度微任务节点，按数据依赖图精细重叠 GPU 计算与 SSD I/O。",
        "代码规模约 25K 行 C++/CUDA，基于 llama.cpp 实现；复现硬件覆盖消费级独显（NVIDIA RTX 4070）与核显（Intel Arc iGPU）及主流 NVMe SSD；评测 8B 级模型在最高 128K 上下文长度下的单并发交互式服务，对比 llama.cpp（全内存/换页）与基于批处理隐藏时延的 FlexGen。",
        "在 128K 上下文下实现最高 3.1× 解码加速、98% 的 KV 内存占用削减与 46% 能效提升。局限性在于其预取高度依赖相邻解码步的注意力局部性，若遇极端上下文跳转（如多文档随机问答），预取命中率下降会重新暴露部分 SSD 读时延。",
    ),
    *paper_deep_dive(
        f"10.2.2 Tutti（arXiv:2605.03375，Qiu, Hu, Zhang et al.，厦大 / 上交 / HKUST，2026）{C('tutti2026')}",
        "揭示三层（HBM–DRAM–SSD）乃至 GDS 直连两层 KV Cache 慢于重算的本质症结：vLLM/SGLang 分页布局使 64 层 Qwen3-32B（块 64 Token）重载 128K KV 产生 256K 个 80 KB 散点对象；即使启用 NVIDIA GDS 消除 Host Bounce Buffer，CPU 仍需逐块发起每条 NVMe I/O，令 GPU 气泡占比高达 70%–80%；且 GPU 侧若用传统 NVMe PRP 描述 60 GB KV 池（15.7M 页）竟浪费 3.75 GB 昂贵 HBM，同时并发大块读写争抢 SSD 内部缓存导致带宽暴跌 60%。",
        "构建“CPU 仅做离线/逐层准备、GPU 全权直驱数据与控制面”的两层 HBM–SSD 引擎（将 CPU 控制开销从 O(layer × blocks) 压至 O(layer)）：（a）GPU 原生对象存储（基于 GeminiFS）——采用 Tensor-Stripe（2 × layer × block）对象布局并跨多盘轮转条带化，用 16 字节 NVMe SGL（Scatter Gather List）取代 PRP，将 60 GB KV 的 P2P 映射表从 3.75 GB 压至仅 15 MB；（b）GPU io_uring（gio_uring）——在 HBM 维护经非缓存 mmap 映射给 CPU 的无锁 SQ/CQ 环（每 IOCB 批量承载 2,048 个 IOCTX 对齐 H100 2-SM 调度单元），借助 NVIDIA Green Context 将 GPU 硬件划分为隔离的计算域与 I/O 控制域，根除非抢占式 I/O 核饥饿长尾；（c）Slack 感知读写解耦调度器——离线按 (L_input, L_prefix) 查表记录各层空闲 SM 窗口，Prefill 关键路径优先发读 IOCB，写请求延迟至无冲突 Slack 窗口或 Decode 期异步刷盘，彻底规避 −60% 读写带宽崩塌。",
        "约 8,000 行 C++ + 1,500 行 Python 集成至 vLLM v0.12.0/v0.17.0 KVConnector（跨节点以 Mooncake 作控制面）；硬件为 64 核 Xeon 6530 + 512 GB DRAM + 2× H100 80GB + 4× Solidigm D7-PS1010 7.68 TB PCIe 5.0 SSD（每盘 256 队列分给 8 GPU 各 32 队列）；评测 Llama3-8B 与 GLM-4-9B-1M 在 LEval（3K–200K）与 LooGLE（>100K）上的泊松并发到达，对比 HBM、LMCache-DRAM-LW、LMCache-SSD 与 LMCache-GDS。",
        "在 LEval / LooGLE 上 SSD 命中率达 84% / 86%（对比 HBM 仅 8% / 4%、DRAM 53% / 24%）；在严格 1s TTFT SLO 下较 GDS 版 LMCache 降低 TTFT 78.3%、有效请求速率翻倍（2×）、服务成本降 27%，端到端性能追平纯 DRAM 方案并具备近乎无限容量。局限性：跨节点远端未命中回退路径仍经 CPU 中转 RDMA，有待升级为 GPU 直驱 RDMA。",
    ),
    *paper_deep_dive(
        f"10.2.3 Janus（arXiv:2609.36938，He et al.，上海交大 & Infrawaves，2026）{C('janus2026')}",
        "针对多轮 Agentic 工作流（长历史 P = 70K–375K、中长追加查询 L = 1K–22K、短输出 O = 200–1K）的稀疏注意力模型（DeepSeek-V4 / GLM-5.2），论文量化揭示了两大定律：① Append-Prefill 阶段吃掉 ~99% 的历史 SSD KV 读取（随后数百步 Decode 几乎全命中 HBM）；② 多轮重复检索造成累计读/写放大达 3.9–23.5×，且并发 SSD 写会令读带宽暴跌近 60%。常规精确稀疏选择表示为式 (1)：S_t^(ℓ) = Idx^(ℓ)(h_t^(ℓ), {z_s^(ℓ)}_{s∈⟦P⟧}; k)，必须等层 ℓ 索引器算完才能读盘，导致 SSD 读直接卡在关键路径（占 Append-Prefill 耗时 >30%）。",
        "四大无损协同算法：（a）免训练前瞻预测（式 2）——提前 d 层复用目标层索引器，用早期隐状态预测：Ŝ_t^(ℓ) = Idx^(ℓ)(h_t^(ℓ−d), {z_s^(ℓ)}_{s=1}^P; k)，取并集 Ŝ^(ℓ) = ⋃_t Ŝ_t^(ℓ) 立即预取，到达层 ℓ 后仅对漏检差集 S^(ℓ) \\ Ŝ^(ℓ) 发纠偏读（Corrective Read），严格保证输出比特级无损；按模型结构对齐预测距离（DeepSeek-V4 稀密交替取 d = 2，GLM-5.2 IndexShare 取 d = 4），实测 Recall > 96%（仅 <4% 留关键路径）、冗余 < 5–10%；（b）无同步并行预测（式 3）——按历史分片 C_n 切分到 N 张 GPU，各卡独立求局部 Top-(k/N)：Ŝ_t^(ℓ,n) = Idx^(ℓ)(h_t^(ℓ−d), {z_s^(ℓ)}_{s∈C_n}; k/N) 并直接本地发 SSD 预取，彻底消除跨卡同步，预测加速 2.3–2.8×；（c）尽力读合并（Best-Effort Read Packing）+ CPU 辅助写合并（仅需 16 GiB CPU 缓冲即支撑 1.6T 模型）；（d）阶段感知写限流（Phase-Aware Write Capping）——将后台写切为 256 MB 块，探测到在途 SSD 读时将单盘写带宽封顶在 512 MB/s，立刻挽回 ~90% 满速读带宽。",
        f"44K 行 Python + C++/CUDA，集成 vLLM 后端与 Tutti {C('tutti2026')} GPU 直连 NVMe；实机配置为 8× NVIDIA H200（141 GB HBM，900 GB/s NVLink）+ 1 TB DRAM（严格限制仅用 16 GB 缓冲）+ 8× KIOXIA CD8P-R 7.68 TB PCIe 5.0 SSD；模型覆盖 DeepSeek-V4-Flash（284B）、DeepSeek-V4-Pro（1.6T）、GLM-5.2（753B），均用 FP8 存权重/KV、FP4 存索引键；数据集为 SWE-Bench-Pro、Terminal-Bench 及工业界真实 Agentic 轨迹。",
        "将暴露在关键路径的 SSD I/O 压缩至 Append-Prefill 总耗时的 < 6.5%，端到端 TTFT 较 LMCache/Tutti 加速 1.57–3.69×（均值 1.22–1.85×），同时解码效率零损失。局限性在于依赖模型原生内置轻量 Indexer，对稠密全注意力模型不直接适用。",
    ),
    *paper_deep_dive(
        f"10.2.4 MiniMax-M4：MSA2 稀疏注意力与 MFlashKV 开源 SSD KV 引擎（arXiv:2612.11484，MiniMax，2026 年 12 月）{C('minimaxm4_2026')}",
        "面向 2.74T 总参（66B 激活）、1M 上下文多模态 MoE 模型在异构/受限 HBM 芯片（如华为昇腾 Ascend 950DT，仅 GB300 一半 HBM）上的高并发生产部署，论文从模型–存储联合设计出发构建稀疏注意力算术强度模型（式 11–12）：F_MMA / IO ≈ 2·G·(d_k + d_v) / s_KV（其中 G = H_q / H_kv），指出传统大块稀疏牺牲细粒度精度、而 Token 级稀疏（B_k = 1）引爆 SSD 碎散 I/O 放大，必须同步优化模型架构与直驱 SSD 引擎。",
        "模型与存储双层原生协同：（a）MSA2（MiniMax Sparse Attention 2）四大创新——① 共享 KV MQA + 免旋转 Value（式 1：H_q = 128 共享 1 个 H_kv = 1、d_h = 256 维向量 c_j = [c_j^R; c_j^N]，仅前 64 维做 RoPE、后 192 维免逆旋转直作 Value，单 Token KV 缩减 4× 且免 FP8 旋转误差）；② 细粒度块稀疏（B_k = 16 Token/块、选 k = 128 块，对齐 SSD 连续传输粒度）；③ 4× 压缩多头索引器（式 4–5：每 4 个索引键池化为 1 个代表键，FP4 量化）；④ 提前 m = 2 层前瞻索引器（式 6：x_n^I = RMSNorm_n(x'_{n−2})），在推理期天然腾出“2 层 MoE + 1 层 Attention”的计算窗口用于异步预取远端/本地 SSD KV；（b）MFlashKV（MIT 开源 GPU/AIV 直驱 NVMe 引擎）——跳过主机 DRAM 中转层，由加速器核心（含 Ascend 950DT AIV 核经 UDMA 或 GPU 经 RoCEv2）按 MSA2 提前 2 层预测的块索引直接批量读写本地/池化 NVMe SSD。",
        "在 MiniMax-M4（2.74T，68 层全 MSA2）生产集群与 Ascend 950DT（144 GB HBM）上压测 768–1,152 并发长会话（每 Rank 7.7M 历史 Token 对 5.45M HBM 池），对比全 HBM、1.4 TB Host DRAM 版 MFlashKV 与 Janus 稀疏 SSD 基线；同时在单机微基准对比 CPU 驱动与 GPU/加速器直驱 4 KiB 随机读 IOPS 与 RoCEv2 延迟。",
        "1,152 并发会话下全 HBM 因频繁驱逐重算暴跌至 2,100 tok/s，而 MFlashKV（纯 SSD 后端）稳住 47,600 tok/s（中位 17.1 ms，读等待仅占 0.8%）；25 ms 中位时延目标下达 53,800 tok/s（高于全 HBM 的 38,800 与 1.4 TB DRAM 的 42,900），较 Janus 吞吐高 1.5–1.8×、中位时延降 48%–52%；GPU 直驱 4 KiB 读达 28.2M IOPS（对比 CPU 消耗 42.4 核仅 20.6M IOPS），本地读 32.3 µs / RoCEv2 65.6 µs 完全被 2 层前瞻窗口隐藏；按 2026 年 11 月单位容量价估算（HBM ~$220/GB vs SSD ~$1.25/GB），KV 介质容量成本直降约 99.4%（176×）。局限性：需在预训练期原生采用 MSA2 前瞻索引架构，无法零改造套用于既有稠密模型。",
    ),
    *paper_deep_dive(
        f"10.2.5 Mooncake（USENIX FAST '25 Best Paper，Qin et al.，月之暗面 & 清华大学）{C('mooncake2025')}",
        "构建长上下文 Prefill 算力模型：FLOPs_prefill = 2·P_lin·n + 2·L·d·n²（以 70B 模型 80 层、d = 8192 计，二次项与线性项在 n ≈ 104,446 Token 处交叉），同时定义显存占用代价 S·T（空间 × 驻留时长）。商业 SLO 合同同时约束 P90 TTFT ≤ 10× 空载基线与 P90 TBT ≤ 5× 空载基线，任一违约即计为零有效吞吐（Goodput = 0）。若仅在解码池入口做局部拒绝，过载请求白白耗尽 Prefill 算力；而朴素早期拒绝因 Prefill 到 Decode 的时延滞后，会诱发长达 20 分钟的集群反相负载剧烈振荡。",
        "（a）KVCache 中心 PD 分离与池化存储（Mooncake Store）——将集群各节点空闲 CPU DRAM、本地 NVMe SSD 与 RDMA 网卡整合为统一分布式缓存池，采用逐层异步预取与落盘（Layer-wise Streaming）将 KV 及时移出 HBM 以最小化 S·T；（b）Conductor 缓存感知调度（Algorithm 1）——对每个 Prefill 节点估算总 TTFT = T_queue + T_transfer + T_prefill，综合前缀命中率与队列长度选出满足 TTFT SLO 的最短节点，并基于启发式自动复制热点 KV 块；（c）基于系统级预测的早期拒绝（Prediction-Based Early Rejection）——不预测易失准的单请求输出长度，而是假设解码请求平均持续时间 t_d，预测当前请求在未来时刻 t 完成 Prefill 时的全池解码负载，折算预期 TBT 与阈值 l_tbt 比对，超限则直接在入口返回 HTTP 429。",
        "实验集群包含 8 台 Prefill 实例 + 8 台 Decode 实例（另有 20 节点振荡观测与千卡级 NVIDIA A800/H800 生产部署，日处理超 1,000 亿 Token）；基准模型架构对标 LLaMA2-70B 级；回放 23,000 条真实 Kimi 长上下文请求轨迹（并以 2× 速率重放构造持续过载），对比随机路由、负载均衡路由、无早期拒绝及朴素早期拒绝。",
        "过载压测中，总拒绝请求数由基线 4,183 条 → 朴素早期拒绝 3,771 条 → 预测式早期拒绝 3,589 条，成功抹平反相振荡；实测长上下文有效请求容量提升 59%–498%（特定模拟场景最高 +525%），生产集群上 A800 与 H800 有效承载量分别提升 115% 与 107%。",
    ),
    *paper_deep_dive(
        f"10.2.6 PipeANN / OdinANN（OSDI '25 / '26）与 ConStore（arXiv:2610.21676，Zhuang et al.，2026）{C('constore2026')}",
        "针对大模型 RAG 磁盘向量检索，现有研究多只优化小 K（K = 10）向量图搜索（如 PipeANN 将 DiskANN 束搜索流水线化、OdinANN 稳控动态更新尾时延），但工业级 RAG/重排链路需召回 K = 100–3,000 篇候选文档。ConStore 剖面分析发现：大 K 下两阶段时延 T_total = T_ANN(K) + T_fetch(K) 均随 K 近似线性增长，紧随其后的正文随机读 T_fetch(K) 已追平甚至超过向量检索本身，且文档按插入序存储导致共检索正文散落全盘、无法合并 I/O。",
        "双正交优化引擎：（a）投机式内联内容预取（SICP）——将 DiskANN 图跳步与 SPANN 倒排簇扫描统一抽象为渐进式候选队列演化，通过零侵入只读回调在搜索过程中定期广播候选快照，后台工作线程检测头部候选稳定性并在有界 I/O 预算内提前并发预取其正文，完全重叠检索与正文读且 100% 保持最终 Top-K 精确一致；（b）共检索感知布局与分组读取（RPAG + WASR + GCF）——基于历史查询日志将高频共检索文档聚合进连续段（CCS Segment），用仅 8B/文档的紧凑数组 doc_map 实现 O(1) 段偏移寻址（内存仅占索引 ~1%），配合组读（GCF）将多篇散读合并为页对齐批量读，并在负载漂移时按有界重写预算自适应重组（WASR）。",
        "复现平台：双路 Intel Xeon Gold 6230N（40 核）+ 251 GiB DRAM + 1.6 TB Intel NVMe SSD；RAG 语料库采用 Wikipedia DPR（2,100 万 1KB 段落，768 维向量）与三大两跳问答集（2WikiMultihopQA 12,576 题、HotpotQA 7,405 题、MuSiQue 2,417 题）；大规模扩展测试覆盖 BIGANN SIFT100M 与 SIFT1B（10 亿向量），Recall@K = 0.90/0.95/0.99，K ∈ [10, 1600]。",
        "跨多跳 QA 负载，ConStore 较最优逐文档读基线将端到端检索时延在 DiskANN 上降低 4%–48%（仅 RPAG 布局降 18%）、在 SPANN 上降最高 25%；在 SIFT100M/1B（Recall 0.90/0.95）上仅靠 SICP 重叠预取即可将 DiskANN 时延压降 40%–42%。局限性：当召回目标严苛至 Recall 0.99 时，重叠收益收缩至 6%–11%。",
    ),
    h3("10.3 横向对比与研究洞察"),
    p("表 15 系统对比了大模型负载下治理 NAND 长尾时延、Prefix 共享与冷 KV 恢复的六类代表性学术与产业工作：", space_below=6),
    std_table([
        ["代表论文与来源", "目标大模型负载", "识别的 NAND 长尾根因", "核心算法/公式与系统机制", "复现平台与核心量化成效"],
        [f"SolidAttention\n(FAST '26) {C('solidattn2026')}", "128K 长上下文稀疏 KV 端侧推理（8B）", "细粒度 Token 读与 SSD 块错配；K/V 分离使读粒度减半", "预拼接 W_KV 输出交错 K/V + 跨步相似性预取 + 微任务 DAG 调度", "RTX 4070 / Arc iGPU + llama.cpp；128K 提速 3.1×，KV 内存 −98%"],
        [f"Tutti\n(arXiv '26) {C('tutti2026')}", "长上下文多会话 Prefix/冷 KV 卸载", "GDS 仍由 CPU 逐块控盘（70%–80% 气泡）；PRP 占 3.75 GB；并发读写掉速 60%", "Tensor-Stripe 对象池 + NVMe SGL(15MB) + gio_uring(Green Context) + Slack 读写解耦", "2×H100 + 4×D7-PS1010；TTFT 较 GDS −78.3%、RPS 2×、成本 −27%"],
        [f"Janus\n(arXiv '26) {C('janus2026')}", "多轮 Agentic（SWE-Bench）+ 稀疏 KV（284B–1.6T）", "稀疏索引阻塞预取（占 >30%）；并发写致读带宽暴跌 ~60%", "免训练前瞻预测（d=2/4, Recall>96%）+ 无同步 Top-(k/N) + 512MB/s 写限流", "8×H200 + 8×CD8P-R 7.68TB；关键路径 I/O <6.5%，TTFT 提速 1.57–3.69×"],
        [f"MiniMax-M4 / MFlashKV\n(arXiv Dec '26) {C('minimaxm4_2026')}", "2.74T MoE 1M 上下文生产高并发解码", "HBM 容量瓶颈致驱逐重算；传统稀疏粒度与硬件 I/O 脱节", "MSA2 共享 KV MQA（降 4×）+ 提前 2 层前瞻索引 + GPU/AIV 直驱 NVMe 池", "Ascend 950DT / 1,152 会话；47.6K tok/s（vs HBM 2.1K），读等待 0.8%，省 99.4% 成本"],
        [f"Mooncake\n(FAST '25) {C('mooncake2025')}", "云端大规模长上下文多租户 Serving", "Prefill/Decode 抢占与反相负载振荡导致 TTFT/TBT 违约", "KVCache 中心 PD 分离 + DRAM/SSD 池化 + 系统级预测早期拒绝（t_d）", "8P+8D / 千卡 A800·H800，23K Kimi 轨迹；容量 +59%–498%，拒绝降至 3,589"],
        [f"PipeANN / ConStore\n(OSDI '25 / arXiv '26) {C('constore2026')}", "十亿级向量 RAG + 大 K（100–3000）正文抓取", "多跳图遍历 + 大 K 散点正文读串行叠加、共检索无局部性", "图搜索流水线 + 候选队列稳定度内联预取（SICP）+ 共检索分段（RPAG）", "Xeon 6230N + 1.6TB NVMe，DPR 21M / SIFT1B；时延降 25%–48%"],
    ]),  # Table 10
    callout(
        "第 10 节研究洞察（“算法稀疏性 ≠ 物理低时延”与“消除 CPU 控制面”定律）：",
        "大模型引入稀疏注意力或 Prefix 复用后，逻辑读量虽骤降 80%–95%，但访存模式退化为碎散随机读，在传统 CPU 控盘（含 GDS）与 16KB 页 TLC 上会触发 70%–80% GPU 气泡与 −60% 读写互扰。2026 年的范式突破在于“模型–运行时–NVMe 三层合一”：模型侧用提前 2–4 层前瞻索引（Janus / MiniMax-M4 MSA2）与 K/V 合并（SolidAttention）制造异步预取窗口；运行时侧用 GPU/AIV 直驱 gio_uring + SGL + 阶段写限流（Tutti / MFlashKV）将 CPU 彻底踢出关键路径；硬件侧则与第 4 节 Kioxia XL-FLASH Gen 3 的 16-Plane / 512B 细粒度读取形成双向奔赴。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 8: LLM-on-NAND (II) Bandwidth & Amplification =================
    h2("11. 大模型负载下的 NAND 学术研究（二）：模型权重卸载、读写带宽与 I/O 放大治理"),
    h3("11.1 问题机理：外部总线墙、16KB 读放大与训练/推理写流量洪峰"),
    p(
        "大语言模型自回归解码（Decode）阶段的算术强度极低（INT8 单 Batch 仅约 2 FLOPs/Byte），是典型的带宽受限（Memory-Bandwidth-Bound）负载。然而，单块 PCIe 5.0 NVMe SSD 的外部总线带宽（14.8 GB/s）与 GPU HBM3E/HBM4（3–8 TB/s）之间存在 200–500 倍的悬殊落差。更致命的是，NAND 闪存的物理访问约束会诱发严重的 I/O 放大：（1）读放大（Read Amplification）——按激活神经元、MoE 专家或稀疏注意力头读取权重/KV 时，哪怕仅需几百字节，普通 TLC NAND 也必须按 16KB 物理页整页激活感应并经总线传出 4KB–16KB；（2）写带宽与元数据放大——大模型训练期高频全量 Checkpoint（TB 级突发写）与推理期未压缩 KV 落盘，叠加小块张量逐一序列化，极易把存储链路与 SSD 写入带宽彻底打穿。",
        space_below=6,
    ),
    h3("11.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        f"11.2.1 早期全量权重卸载基石：ZeRO-Inference（SC '22）{C('zeroinfer2022')} 与 FlexGen（ICML '23）{C('flexgen2023')}",
        "在稀疏推理与 HBF 出现之前，两篇奠基性工作系统探索了“用 CPU DRAM + NVMe SSD 承载超越单卡显存十倍以上稠密大模型权重”的吞吐极限：ZeRO-Inference 旨在打破多卡并行门槛，用单张 GPU 流式运行 530B 级模型；FlexGen 进一步形式化 GPU–CPU–Disk 三级存储层次下的吞吐最大化问题，将权重、激活与 KV Cache 在三层的放置比例、微批大小与块数抽象为仅含 9 个变量的线性规划（LP）代价优化模型。",
        "（a）ZeRO-Inference（Microsoft DeepSpeed）：沿用 ZeRO-Infinity 的分片卸载引擎，将模型权重常驻于 Host DRAM 或 NVMe SSD，按 Transformer 层流式异步预取至 GPU 显存执行大 Batch 矩阵乘，利用大 Batch 算术强度摊薄 PCIe/NVMe 带宽，并协同卸载闲置激活至 CPU；（b）FlexGen（UC Berkeley / Stanford）：提出“之字形（Zig-Zag）块调度”——将大有效 Batch 切分为适合显存的微批，在加载完某层权重后连续扫完所有微批再换层，使每字节权重 I/O 被复用数十至数百次，并叠加 4-bit 组量化压缩权重与 KV Cache，同时由 CPU 承担部分解码期 Attention 计算。",
        "ZeRO-Inference 在单张 NVIDIA A6000（48 GB）+ CPU DRAM + NVMe SSD 上评测最高 MT-NLG 530B 参数模型，对比纯 CPU 方案与多卡 DeepSpeed Transformer；FlexGen 在单张 NVIDIA T4（16 GB）+ 208 GB DRAM + 1.5 TB NVMe SSD 上评测 OPT-30B / OPT-175B 离线批量生成（序列 512–1024），对比 DeepSpeed ZeRO-Inference 与 HuggingFace Accelerate。",
        "ZeRO-Inference 在单张 A6000 上将可运行模型规模扩大 25×（跑通 530B），实测达 84 TFLOPS（54% 理论峰值），吞吐超纯 CPU 方案 25×；FlexGen 在单 T4 上跑 OPT-175B 实现较 ZeRO-Inference 高一个数量级的离线吞吐。核心局限：两者均以牺牲单请求交互时延（高至数十秒/Token）换取离线吞吐，且在长上下文解码期 KV Cache 暴涨后会打穿 PCIe（如 OPT-30B Batch 128 下 FlexGen GPU 利用率仅剩 7.4%），直接催生了后续稀疏加载（LLM in a Flash）、近存储（InstInfer）与封装级 HBF（FLINT / FlashAccel）三大代际跃迁。",
    ),
    *paper_deep_dive(
        f"11.2.2 LLM in a Flash（ACL '24，Alizadeh et al.，Apple）{C('llmflash2024')}",
        "建立闪存驻留 LLM 推理的硬件代价模型：单 Token 推理时延由闪存读取时间 T_flash = Bytes_read / BW(chunk_size, threads) 与 DRAM 拷贝/计算时间共同决定。由于闪存随机读带宽随单次连续读块（Chunk Size）增大和多线程并发呈非线性飙升，论文明确了双目标优化：最小化读取字节数 Bytes_read + 最大化单次连续读块大小 chunk_size。利用 FFN 极高激活稀疏性（OPT-6.7B 达 97%，ReLU 微调后的 Falcon-7B 达 95%），可将读盘量压降一个数量级。",
        "三项核心机制：（a）低秩激活预测器（Low-Rank Predictor）——前 28 层用秩 r = 128（Falcon r = 256）、最后 4 层用高秩 r = 1024（r = 1152）在线预测激活神经元（OPT 仅 5% 漏报 / 7% 误报）；（b）滑窗复用（Windowing）——在 DRAM 维护最近 w 个 Token 激活的神经元滑窗，直接复用重叠神经元削减重复读盘；（c）行列捆绑（Row-Column Bundling）+ 零碎片 DRAM 管理——将同一神经元对应的上投影列与下投影行物理捆绑存储，直接将单次闪存读块翻倍（2× chunk size）；淘汰旧神经元时将末尾元素覆写到待删槽位、新权重顺序追加至尾部，消除整块 DRAM 搬移。",
        "在 Apple M1 Max（CPU / Metal GPU 后端）与 NVIDIA GPU 平台上评测 FP16 OPT-6.7B 与 ReLU-Falcon-7B，严格限定可用 DRAM 仅为模型体积的 ~50%（即运行超 DRAM 容量 2× 的模型），基线对比朴素按需加载与系统虚拟内存换页。",
        "在 2× 超内存条件下，相比朴素闪存加载在 CPU 后端提速 4×、Apple Metal 提速 7×、NVIDIA GPU 提速 20×。局限性：在带宽更低且不支持硬件稀疏加速的移动端 UFS 闪存上，未区分冷热神经元导致热点神经元跨捆绑包重复加载，I/O 占比仍高达 76.7%（为 PowerInfer-2 所揭示）。",
    ),
    *paper_deep_dive(
        f"11.2.3 PowerInfer-2（ACM SOSP '24 / arXiv:2406.06282，Xue et al.，上海交大 IPADS）{C('powerinfer2_2024')}",
        "针对智能手机 LPDDR 与 UFS 4.0 闪存带宽受限及 NPU 缺乏稀疏算力的困境，论文用 Z3 求解器建立端侧异构代价模型，分解解码时延为 T_comp（Attention + Predictor + FFN 除以所选 CPU 核 FLOPS）、T_IO（(激活率 × 缓存未命中率 × 权重体积) / UFS 带宽）与 T_mem（激活权重 / 内存带宽），求解最优 CPU/NPU 核分配、线程数与热神经元缓存配额。",
        "四大闪存感知创新：（a）神经元簇（Neuron Cluster）抽象与 5 级跨矩阵流水线——打破矩阵间屏障，将每个簇拆分为 Pred → GIO（读 Gate）→ GC（算 Gate）→ UDIO（读 Up/Down）→ UDC（算 Up/Down）五阶段，用多计算线程 + 独立 I/O 线程消除等待气泡；（b）量化两阶段 4KB+4KB 读盘——对 INT4 模型（单神经元 Gate+Up+Down 含缩放因子占 7.5KB，对齐至 8KB），实测 UFS 两次 4KB 随机读有效带宽高于单次 8KB，且结合 80% 共激活特征，先读 4KB Gate，仅当输出非零时再读 4KB Up/Down，节省 20% 无效读；（c）Prefill 顺序整层预取——利用大 Batch 下激活率逼近 99.99% 的特性，切换至快 3× 的 UFS 顺序 I/O 整层预加载并与 NPU 密集计算完全重叠。",
        "在 PowerInfer 上新增 12K 行代码实现；真机评测采用 OnePlus 12（骁龙 8 Gen 3 + 24 GB DRAM + UFS 4.0）与 OnePlus Ace 2（16 GB DRAM）；模型覆盖 Bamboo-7B、Qwen2-7B、LLaMA-13B 及 TurboSparse-Mixtral-47B（47B 总参 / ~3B 激活），限定 DRAM 仅放 50%（Ace 2 放 25%）FFN 权重，并在 7–19 GB 内存梯度下压测，对比 llama.cpp、MLC-LLM 与 LLMFlash。",
        "OnePlus 12 上较 LLMFlash 平均提速 3.84×（最高 4.63×，Prefill 最高 22.47×）、较 llama.cpp 平均提速 24.6×（最高 27.8×），关键路径 I/O 占比从 LLMFlash 的 76.7% 压降至 13.7%；首次在手机端以 11.68 tokens/s 运行 47B 模型（即便仅剩 7 GB 可用内存仍达 2.13 tokens/s）。消融显示 47B 模型平均缓存未命中率仅 3.5%，但 P99 未命中率飙升至 18.9%，导致 P99 解码时延较均值慢 40.9%。",
    ),
    *paper_deep_dive(
        f"11.2.4 InstInfer / InstAttention（IEEE HPCA '25 / arXiv:2409.04992，Pan et al.，北大 & 华为云 & 华科）{C('instinfer2025')}",
        "建立离线长上下文 KV 容量与 Roofline 模型：FP16 下 KV 体积为 4·b·s·p（权重仅 2·p），OPT-13B 在 b = 128、s = 2K 时权重 24 GB 而 KV 高达 200 GB（FlexGen 卸载后 KV 访问占解码总耗时 98.94%）。对比 NVIDIA A6000 与 Zynq7045 FPGA CSD 的 Roofline 表明：仅解码期 Attention（Logit + Attend）算术强度极低且强依赖 KV 扫描，最适合卸载至 CSD 消化其数十 GB/s 的盘内闪存聚合带宽，同时使 PCIe 跨总线搬运量骤减 s/2 倍（降幅达 94.0%）。",
        "（a）算法 1（SparF 闪存感知稀疏 Attention）——① 选当前查询绝对值最大的 Top-r 隐维度 i = argtopk(|q|, r)；② 双步加载 K^⊤_{[:, i]}（先按组大小 m 整页加载非全零页，再由 NFC 硬件滤波器剔除弱元素）；③ 用归一化近似得分 ŝ = softmax(q_{[i]}·K^⊤_{[:, i]} / √(d_h·‖q_{[i]}‖₁/‖q‖₁)) 选出 Top-k 关键 Token j 并记权和 α = sum(ŝ_{[j]})；④ 双步加载 K_{[j,:]}、V_{[j,:]} 并输出 out = α·s·V_{[j,:]} + (1−α)·v̄（平均 V 补偿被丢弃 Token）；（b）双索引 KV-FTL——鉴于 FP16 单头 128 维仅 256B（直接随机读在 4KB 页上劣化 16×），牺牲廉价闪存空间双份存储 K：Token 索引按 16 个连续 Token 拼 4KB 页跨通道条带化，隐维度索引按 2–8 维拼 1 页（覆盖 256–1K Token）；写入时将多头新 KV 聚合为整块大写入消除 WAF；（c）无文件系统 P2PDMA——GPU 与 InstCSD 通过 PCIe P2P 逐层流水线直传 KV，多 CSD 按注意力头（如 40 Heads）无依赖线性扩展。",
        "真机原型基于 Daisyplus OpenSSD（Xilinx ZU17EG UltraScale+ FPGA @ 285 MHz + 4 核 ARM + 2 GB DRAM，PCIe Gen3×4）+ FlexGen 软件栈；为对齐现代多通道盘，用真机微基准校准 NVMeVirt 虚拟化平台至低成本 Xilinx Zynq7045（8 通道 × 1.4 GB/s = 11.2 GB/s 内部带宽，对标 Samsung 980 Pro），主机配 NVIDIA A6000（48 GB），评测 OPT-13B（b = 32/64/128，s = 1K–4K）对比 DeepSpeed-MII 与 FlexGen。",
        "单 GPU + InstCSD 相比 FlexGen SSD 卸载在长序列推理中实现最高 11.1× 吞吐提升，双步加载在首步保留 ~50% 稀疏度、经 NFC 滤波达完整稀疏度。局限性：双份存 K 带来 1.5× KV 空间开销，且 CSD 算力仍较 GPU 弱 2–3 个数量级，仅适用于解码期 Attention 而无法接管 Prefill。",
    ),
    *paper_deep_dive(
        f"11.2.5 Cambricon-LLM（MICRO '24，Yu et al.）{C('cambricon2024')} 与 Smart-Infinity（HPCA '24，Jang et al.）{C('smartinf2024')}",
        "Cambricon-LLM 针对端侧单 Batch 解码（INT8 下算术强度仅 AI = 2），对比“控制器内计算”（绕开 PCIe 但仍受单通道带宽约束）与“Die 内计算”（直吃多 Die/Plane 并行带宽但逻辑面积极度受限且绕开外部 ECC）。Smart-Infinity 则瞄准 ZeRO-Infinity 类 SSD 卸载大模型训练：每次迭代需经共享 PCIe 总线双向搬运 6M 优化器状态（FP32 参数/动量/方差）与 2M 梯度，成为多盘扩展死穴。",
        "Cambricon-LLM 采用 NPU + 专用 3D NAND Chiplet 混合封装：提出两步硬件感知分块（Hardware-Aware Tiling）——先对齐闪存页大小、通道数与芯片数确定最优 GeMV 分块形态，再利用闪存执行片内读-算的通道空闲窗口将部分权重搬至 NPU 并行算完（NPU 配 700 MB LPDDR5X 专存 KV），并嵌入轻量片上 ECC 护航推理精度。Smart-Infinity 在商用多块 Samsung SmartSSD 上构建两级机制：① SmartUpdate 将模型参数展平均匀分片至各 CSD，利用盘内独立私有 PCIe Switch 实现 SSD ↔ FPGA P2P 原地 Adam 更新，总聚合带宽随 CSD 数线性扩张；② SmartComp 由 GPU 按幅值排序筛选高幅值稀疏梯度（索引 + 值），经共享 PCIe 写入 CSD 后由轻量 FPGA 按索引散射解压，消除多盘写通道拥塞。",
        "Cambricon-LLM 基于 SSDsim + SmoothQuant INT8 评测 OPT 与 LLaMA2（6.7B–70B），精度在 HellaSwag/ARC/WinoGrande 验证，对比服务器 FlexGen-DRAM/SSD 与骁龙 8 Gen 2 上 MLC-LLM。Smart-Infinity 在真实多块商用 Samsung SmartSSD 服务器上无缝集成 PyTorch（开源代码 AIS-SNU/smart-infinity），评测混合精度大模型训练对比 ZeRO-Infinity。",
        "Cambricon-LLM 实现 70B 端侧推理 3.44 tokens/s、7B 达 36.34 tokens/s（较现有闪存卸载方案快 22–45×）。Smart-Infinity 在真实硬件上实现混合精度 LLM 训练最高 2.11× 端到端加速，且对模型层数/头数完全架构无关。",
    ),
    *paper_deep_dive(
        f"11.2.6 封装级 HBF 权重与混合内存池：FLINT（arXiv:2608.25062，华为苏黎世 & ETH，2026）{C('flint2026')} 与 HBM-HBF-Centric Memory Pooling（IEEE CAL '26，KAIST）{C('hbmhbfpool2026')}",
        "揭示单/小节点部署 235B–1.6T 权重时“容量驱动的被迫多卡扩展”使小 Batch 下 52%–85% 耗时浪费在跨卡通信与专家路由同步屏障（GPU 封装超配 4.6×）。HBF 通过 16-Die × 32-Plane SLC 垂直堆叠在封装内交付 512–1,024 GB 容量与 1.6–2 TB/s 带宽（最小带宽时延积 BDP = 1 TB/s × t_R = 2 MB），但先驱 HBF 方案（如 H³）暴露三大致命瓶颈：① 编译期静态预取在 MoE 动态路由下浪费 86%–96% HBF 带宽；② 同通道读干扰刷新（单块 t_refresh = t_ERASE + 1024·t_PROG = 54.2 ms，N_disturb = 10⁶ 读触发）引发 26 s–22 min 突发停顿（分散刷新仍占 0.7 s/step）；③ 传统 SSD 页级 FTL（1 GB DRAM）对只读权重严重过度设计。",
        "（a）FLINT 三大负载驱动微架构：① 硬件 Burst-Buffer 控制器——位于 HBF 基片，动态将加速器失序 LLC miss 按 (page, block) 聚合为 2 MB 全 Plane 突发读，直接复用各 Plane 原生 Page Buffer + Cache Buffer 双锁存器实现“当前突发传出与下一突发感应完全重叠”，彻底取消 HBM 侧专用 SRAM 暂存与编译器预取指令；② Phantom-Plane（幽灵平面）轮转刷新——每 Die 多配 1 个物理 Plane（N+1 构型），在线 N Plane 全速读、离线幽灵 Plane P 后台承接读干扰刷新，借助前台读 ECC 纠错分叉 + 迁移位图去重（防热点权重重复编程塞爆 80 MB/s 写通路）+ 冷页巡检，轮转周期 T_rot ≥ C_plane / BW_prog = 12.5 s（7 分钟完成全盘无感刷新，16 个幽灵 Plane 提供 1.28 GB/s 写吞吐完全覆盖 0.86 GB/s 最坏刷新需求）；③ 只读 Burst 级 FTL——512 GB 栈按 2 MB 突发仅需 256K 项（连同块重定位表与读计数器仅 1.8 MB 基片 SRAM，比页级 FTL 少 512×，单周期查表）；（b）HBM-HBF-Centric Memory Pooling（KAIST）：在封装内以定制基片（Custom Base Die, CBD）将 HBF 串联堆叠于 HBM 之后，把确定性逐层权重预取与缓冲写回（Buffered Write-Back, BWB）全部下沉至 CBD 硬件逻辑，无主机介入地将 HBM+HBF 池化为 TB 级统一封装内存层。",
        "FLINT 评测 5 个 MoE 模型（DeepSeek-V3 671B、DeepSeek-V4-Pro 1.6T、Qwen3-235B、Llama-4 Maverick 400B、Kimi K2 1T）与 1 个稠密模型（Llama-3.1-405B），在 128K 上下文、bsz ∈ {1, 4, 16, 64} 下对标 HBM+SSD、多卡 B200 HBM-only 与 H³；Park et al. 在 LLaMA-4 Maverick 上仿真极端内存压力下的 CBD 池化吞吐。",
        "FLINT 实现有效 HBF 带宽较 H³ 提升 6.2×，解码吞吐分别超越 HBM+SSD 1,205×、HBM-only 2.2× 与 H³ 6.2×，能耗分别降低 408× / 1.1× / 6.8×；在 50 ms TPOT SLO 下平均节省 3.1×（最高 8×）GPU 封装，仅付出 3.1% HBF Die 面积与 3.9 mm²（7 nm）基片开销；KAIST CBD 内存池在极端内存压力下于 LLaMA-4 Maverick 测得最高 87.4× 吞吐提升。局限性：两者均属前沿封装架构仿真，依赖 2027+ HBF 与定制逻辑基片量产落地。",
    ),
    *paper_deep_dive(
        f"11.2.7 FlashAccel（arXiv:2607.10186，中科院计算所）{C('flashaccel2026')}、LoomKV（arXiv:2611.32954）与 AITurbo（FAST '26）{C('loomkv2026')}",
        "三项 2026 前沿研究分别从 HBF Plane 负载均衡、无损位级压缩与云存储 API 攻克带宽与放大壁垒：（1）FlashAccel 揭示 HBF 落地的“球入箱（Balls-into-Bins）”倾斜障碍：欲匹配 H200 的 4.8 TB/s 带宽需 4,916 个 Plane 并发（超页 ≈ 19 MB），但随机 KV 放置令最大 Plane 负载超均值 52%，白白损失 52% 有效带宽；（2）LoomKV 剖析 BF16 KV 比特熵分布：高字节（符号位 + 7 位指数）Top-7 高频值占 94%、Top-14 占 99.81%，低字节几乎不可压缩（Top-14 仅 8.21%）。",
        "（a）FlashAccel：基于 XL-FLASH 构建 8-Die × 96-Plane SLC HBF 栈（192 Gb/Die、tR = 4 µs、单栈 768 GB/s 与 192 GB），每栈配 SRAM ≥ 2 × Peak_BW × tR（32 MB）双缓冲 SramPrefetch；静态权重轮转跨 Plane 映射（NandMmap，降最大负载 33%）；动态 KV 用 256 KB 块 + GroupWrite + 选择性卸载超载 Plane 至 HBM（GroupArrange，零额外 HBF 磨损），并借 Append-Only 取消传统 FTL；（b）LoomKV：按头校准的两级 3-bit 高字节无损码，将 BF16 KV 压至 70.9%（FP8 85.4%–87.3%），Tier 模式 TileStream 以 1,182 GB/s 带宽直接解压回散落 GPU 页（远超 nvCOMP ANS 182 GB/s 与 SplitZip 671 GB/s），Pool 模式用 FragPack + 融合 Attention 原位读压；（c）AITurbo（FAST '26）：面向云端 AI Checkpoint 读写与 KV 加载提出分组 I/O API 与透明聚合层。",
        "FlashAccel 基于扩展 LLMCompass + ScaleSim，对标 8× NVIDIA H200 构建 CSI（6 HBF + 6 减层 HBM）与 CLI（5 HBF + 1 HBM）架构，评测 Qwen3-235B/480B、LLaMA3.1-405B、DeepSeek-V3-671B；LoomKV 在未修改的 vLLM + LMCache 上评测 Qwen3-8B/32B/30B-A3B、Qwen2.5-72B 及 AgentX / AI IDE 轨迹。",
        "FlashAccel（6 栈 HBF）在 100 ms SLO 下单 GPU 吞吐均值提升 2.54×（8 卡 HBF 吞吐反超 16 卡 RDMA 互联 HBM 节点）、能效提升 1.93×；LoomKV 使 880 GB 外部 DRAM+SSD 达成 1,231 GB 原始容量吞吐，在 LMCache LRU 悬崖处提供 2.7–3.6× Goodput 与 1.9–3.1× TTFT 降低（比特级无损，富裕容量下开销 ≤ 2.2%）。",
    ),
    h3("11.3 横向对比与研究洞察"),
    p("表 16 总结了大模型负载下覆盖权重卸载、端侧稀疏、近存储与封装级 HBF 的七类代表性研究路线：", space_below=6),
    std_table([
        ["代表论文与来源", "攻克的放大/带宽瓶颈", "核心公式 / 算法机制", "复现硬件与模型配置", "核心量化成效"],
        [f"ZeRO-Inference / FlexGen\n(SC '22 / ICML '23) {C('zeroinfer2022', 'flexgen2023')}", "单卡显存容量墙与大 Batch 权重跨 PCIe/NVMe 搬运", "逐层 NVMe 流式卸载；9 变量 LP 代价模型 + Zig-Zag 块调度 + 4-bit 压缩", "单 A6000 (MT-NLG 530B)；单 T4 + 1.5TB NVMe (OPT-175B)", "单卡模型规模扩 25×（84 TFLOPS）；奠定离线大吞吐卸载基线"],
        [f"LLM in a Flash\n(Apple · ACL '24) {C('llmflash2024')}", "权重随机小读放大、外部带宽受限", "闪存代价模型 + 低秩预测（r=128/1024）+ Windowing + 行列捆绑 2× 读块", "M1 Max (CPU/Metal) & GPU；OPT-6.7B / Falcon-7B @ 50% DRAM", "2× 超内存下 CPU 4×、Metal 7×、NVIDIA GPU 20× 提速"],
        [f"PowerInfer-2\n(SOSP '24) {C('powerinfer2_2024')}", "移动 UFS 细粒度读放大、NPU 无稀疏算力", "Z3 代价规划 + 5 级神经元簇流水线 + 4KB+4KB 两步读 + Prefill 顺序预取", "OnePlus 12 (24GB) / Ace 2；Mixtral-47B / Qwen2-7B @ 50% 卸载", "47B 达 11.68 tok/s；I/O 占比 76.7%→13.7%；快 LLMFlash 3.84×"],
        [f"InstInfer / InstAttention\n(HPCA '25) {C('instinfer2025')}", "解码 Attention KV 扫描打爆 PCIe（占 98.9%）", "SparF 算法（Top-r 隐维 + Top-k Token）+ 双索引 KV-FTL + P2PDMA", "Daisyplus OpenSSD + NVMeVirt (Zynq7045 8ch) + A6000；OPT-13B", "PCIe 搬运降 94.0%（s/2），较 FlexGen 吞吐最高提升 11.1×"],
        [f"Cambricon-LLM / Smart-Infinity\n(MICRO / HPCA '24) {C('cambricon2024', 'smartinf2024')}", "端侧单 Batch AI=2 带宽墙；训练 6M+2M 跨 PCIe 墙", "两步硬件分块 + 片上 ECC；SmartUpdate 盘内 Adam + SmartComp 梯度压缩", "SSDsim（OPT/LLaMA2 70B）；真实多块 SmartSSD + PyTorch", "70B 端侧 3.44 tok/s（22–45×）；混合精度训练真实提速 2.11×"],
        [f"FLINT / HBM-HBF Pooling\n(arXiv / IEEE CAL '26) {C('flint2026', 'hbmhbfpool2026')}", "HBF 静态预取浪费 86–96% MoE 流量；54.2ms 块刷新卡顿", "硬件 Burst-Buffer 复用片内锁存 + N+1 幽灵 Plane 轮转刷新 + 1.8MB 只读 FTL；CBD 预取/BWB", "B200 HBM+HBF 仿真（235B–1.6T 6 模型）；LLaMA-4 Maverick", "FLINT 超 H³ 6.2×/省 3.1× GPU；CBD 极端压力最高 87.4×"],
        [f"FlashAccel / LoomKV / AITurbo\n(FAST / arXiv '26) {C('flashaccel2026', 'loomkv2026')}", "HBF Plane 倾斜（−52%）；BF16 KV 体积；云 Checkpoint 放大", "96-Plane HBF + 2×BW×tR SRAM 预取 + GroupArrange；BF16 高字节 3-bit 无损码", "LLMCompass 8×H200 (235B–671B)；vLLM+LMCache AgentX", "FlashAccel 吞吐 2.54×/能效 1.93×；LoomKV 1,182 GB/s 解压、Goodput 2.7–3.6×"],
    ]),  # Table 11
    callout(
        "第 11 节研究洞察（三代权重/带宽治理范式演进）：",
        "大模型 NAND 带宽治理清晰经历了三代演进：第一代（ZeRO-Inference、FlexGen）靠大 Batch 离线摊薄与 LP 块调度跨越显存墙；第二代（LLM in a Flash、PowerInfer-2、LoomKV）在不改硬件前提下，用神经元稀疏捆绑、4KB+4KB 两步读与 BF16 高字节无损压缩把 PCIe/UFS 压榨到极限；第三代（InstAttention、Cambricon-LLM、FLINT、FlashAccel、KAIST CBD）直面“外部接口永远慢于芯片内部”的剪刀差（呼应第 1.2 节），要么将 Attention/Adam 下沉至盘内/片内，要么通过 HBF 的 32–96 Plane + TSV 垂直堆叠与硬件动态 Burst/Phantom-Plane 刷新重构封装内 TB 级权重层。",
        bg="#e8f0fe",
        label_color="#1a73e8",
        font_size=9.5,
    ),

    # ================= SECTION 9: LLM-on-NAND (III) Write Endurance & Hot-Cold Tiering =================
    h2("12. 大模型负载下的 NAND 学术研究（三）：写寿命耗竭、热冷分层与磨损治理"),
    h3("12.1 问题机理：打破“大模型只读不写”幻觉——KV Cache 日百 TB 写入如何“杀盘”"),
    p(
        "长期以来，业界普遍认为大模型推理属于“写一次权重、读千万次”的读密集负载，对 NAND 擦写寿命（P/E）并不敏感。但 2025–2026 年的多项实证论文彻底颠覆了这一假设：随着多轮对话、长程 Agentic 编码（如 Claude Code 工作流）与跨请求 Prefix 复用普及，Serving 系统为了用低廉存储容量换取昂贵 GPU Prefill 算力，正将海量动态生成的 KV Cache 持续刷入本地 SSD。一方面，生产集群单节点每日可产生 81–240 TB 的 KV 写入量；另一方面，PagedAttention 产生的碎片化小块追加（例如每生成 1K Token 触发高达 32K 次小写入）与 3D TLC 16KB 页 / 24–64 MB 大擦除块严重冲突，叠加传统 write-through / write-back 盲目落盘，导致标称 5 年质保的企业级 TLC SSD 往往在不到 1 年内即耗尽 TBW 报废。",
        space_below=6,
    ),
    h3("12.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        f"12.2.1 Gandalf —— Flash Shall Not Die!（arXiv:2610.30791，Irawan, Du, Gunawi, Jiang et al.，芝加哥大学 & Samsung，2026）{C('gandalf2026')}",
        "首次在生产轨迹上量化“KV 卸载杀盘”数学边界：SSD 寿命服从式 (1) T_SSD = E_TBW / (WAF × E_workload)（其中 E_TBW = C × D × 365 × Y），对比 HDD 读写同计寿命 T_HDD = E_HDD / [(1 + h)·W_host] 证明当 KV 复用次数 h ≥ 3× 时同 TCO 预算下 SSD 优于 HDD。但对 Claude Code 生产轨迹（Qwen3.5-27B 日写 81–98 TB，Kimi-K3 日写 199–240 TB，峰值活跃集 8.6 TB）实测表明：常规 1 DWPD 盘寿命仅剩 0.2–0.4 年（1TB 盘需 34–579 DWPD！）。关键洞察来自混合注意力架构的复用异构性：全注意力（Full-Attention）KV 在后续 N 轮被反复复用，而线性注意力（Linear State，单态体积相当于 2K–16K Token 全注意 KV）或滑动窗口状态仅在紧邻下一轮被复用 1 次即被覆盖。设 s 个会话的理论延寿倍率为式 (3)：I_type-aware = [s(F + L) − C] / [s(F + p·L)]（p ∈ [0,1] 为溢出至 SSD 的线性状态比例）。",
        "从离线 Oracle 推导在线容量感知准入算法：（a）离线 Oracle 目标（式 4–5）——最大化净收益 max C_r(H − H_left) − C_w·W ⇔ max (H − H_left) − λ·W（λ = C_w/C_r 为每字节写磨损与 GPU 重算成本比值），仅当新对象未来命中收益超过写成本与被驱逐项替换损失（H_i − λ·s_i > H_left）时写入 SSD；（b）在线门控准入（式 6–8）——所有新 KV 先入零磨损 DRAM；DRAM 满时比较丢弃代价与迁移至 SSD 代价：drop_cost_j / move_cost_j > α 则写 SSD 否则直接丢弃。其中单字节·单请求归一化丢弃代价 h_d = (H_d · v_d · C_r) / (s_d · a_d)（H_d 由空闲等待 a_d 的历史回访率估计，线性态直接标定为 0 或 1），迁移代价 move_cost → (t_L · C_w)/a_j + min_{e∈E_j} h_e（t_L 为锚定目标年限 T_target 的动态写预算调节乘子）；（c）O(1) 惰性最小堆优化——仅允许前缀树叶节点被丢弃、仅根节点侧 DRAM 对象可迁 SSD，按线性/全注意大小类分桶维护惰性最小堆，单次决策只需查堆顶。",
        "复现链路：先在 vLLM + LMCache（RawBlock 模式）回放 Claude Code 轨迹并用 eBPF 录制块层 I/O，在 FEMU 仿真器（1 TB @ 0.3 DWPD 5 年配置）验证真实盘磨损寿命，再校准轨迹仿真器展开大规模扫参（主实验 100 GB DRAM + 1 TB/4 TB @ 1 DWPD 5 年 SSD，WAF 保守取 1）。模型以 Kimi-K3（72% 线性注意层）与 Qwen3.5-27B 为主；三大真实轨迹：阿里云百炼 Qwen Trace A（46.4% 多轮）、Claude Code WEKA SemiAnalysis 轨迹、AIPerf（40 万请求 × 100 轮）；全面对比 6 大基线（LRU、Marconi、Workload-Aware、MeritKV、HotPrefix、LRU-K）。",
        "跨全部轨迹与容量梯度，Gandalf 在几乎零命中率损失前提下将 SSD 寿命平均延长 7.3×，且可无缝推广至 HBF 架构。局限性：仿真假设 WAF = 1（未建模内部 GC 波动，实际生产下降低主机写量还会连带降低 WAF，使真实延寿收益进一步放大）；对纯稠密全注意力模型（无线性层），语义分流红利收窄。",
    ),
    *paper_deep_dive(
        f"12.2.2 Hot–Cold Tiering of HBM and HBF（arXiv:2609.25782 / IEEE CAL '26，Baek, Kim et al.，KAIST）{C('hotcold2026')}",
        "揭示 Agentic 多轮编码/工具调用中 KV Cache 访问的极端双峰分布（Bimodality）：由于工具执行与用户响应呈现重尾空闲（中位 ~8 s、均值 ~23 s），在稳态并发 N_a = 48 个活跃解码会话时，活跃热集仅占 3% 驻留容量（~96 GiB），却贡献高达 98% 的读流量；其余数千个暂停会话构成庞大冷池，仅在恢复时读取一次。若直接用 HBF 承接全量 KV（All-KV-to-Flash），不仅受限于寿命公式（式 1）T_life = (C · N_PE) / (R_W · WAF)，更致命的是 HBF 读能耗（8–30 pJ/bit，典型 20 pJ/bit）远高于 HBM（~3.5 pJ/bit），每卡读功耗暴涨近 1 kW。",
        "提出封装内 HBM（热集）+ HBF（冷池）双层热冷协同架构：（a）四条分离数据通路——HBM 基片内嵌地址路由与双缓冲暂存，使 GPU–HBM 热解码/新 KV 写入与 HBM–HBF D2D 链路上的冷会话恢复/驱逐完全并行重叠；（b）Write-on-Evict 写策略——仅当冷 KV 块被 LRU 从 HBM 驱逐时才按 1.5 MiB 擦除块对齐粒度追加写入 HBF（保持 WAF ≈ 1.02）；利用自回归 KV 不可变性，被恢复再驱逐的块无需重写，每块全生命周期至多写 HBF 一次；（c）免硬锁（No Hard-Pinning）渐进降级——依靠自然 LRU 保持活跃集常驻 HBM，避免极端并发下死锁，并在会话恢复时利用 Tokenization 窗口提前拉回冷块。",
        "基于 mini-swe-agent 在 SWE-bench Verified 上采集真实软件工程轨迹，缩放回放至数千并发会话；模型为 Qwen3-Coder-30B-A3B（56.8 GiB 权重常驻 HBM，96 KiB/Token KV，峰值 16.7K Token / 1.53 GiB，稳态均值 0.82 GiB/会话）；硬件建模 NVIDIA B200（192 GiB HBM3e @ 8 TB/s）+ 3 TiB SLC HBF（100K P/E、25 µs 读延迟），对比 All-KV-to-Flash、PCIe 5.0（64 GB/s）、NVLink-C2C（450 GB/s）与重算。",
        "单 GPU 并发会话容量从纯 HBM 的 165 个暴增 24× 至 3,900 个；N_a = 48 时保持 14 ms TBT（72 tok/s，安全落于 50 ms SLO 内），冷会话恢复仅增加 0.084 ms 时延（对比 NVLink-C2C 1.0 ms、PCIe 7 ms、重算 14 ms）；HBF 寿命从 All-KV 的 11 年延至 ~20 年（N_a < 32 时近乎无限），更关键的是在 20 pJ/bit 下每卡省电 ~950 W、每 8-GPU 节点狂省 7.6 kW 读功耗，确立了“HBF 是 HBM 的冷层互补而非替代”的黄金法则。",
    ),
    *paper_deep_dive(
        f"12.2.3 HiFC（NeurIPS / 2025–2026）{C('hifc2026')} 与 KiF（IEEE CAL '26）{C('kif2026')}",
        "两项工作从云端与端侧分别直击 KV 写入磨损的物理层根源：HiFC 在持续长上下文服务中实测 KV 写入量高达 1.98 TiB/天，而同级 1 TB 常规 TLC SSD 额定耐久仅 750 TBW（约 1 年即告报废）；KiF 进一步在 RTX 3050（8 GB 显存 + 8 GB DRAM + 512 GB SSD）FlexGen 环境下剖面分析 OPT-6.7B，发现 Batch 从 1 增至 20 时 KV I/O 占比从 15% 暴涨至 85%，且每生成 1K Token 会触发多达 32K 次细粒度写追加，在 16KB NAND 物理页粒度下引发灾难性写放大与读干扰。",
        "HiFC 提出绕过主机 DRAM 的 GPU-Direct Storage（GDS）块级直换架构，与 vLLM 块分配器无缝集成，核心耐久策略是将全部高频 KV 交换流量严格隔离在盘内划定的 200 GiB 高耐久 pSLC 分区（总耐久达 6,000 TiB TBW，较 TLC 提升 8×），避免高频随机写污染主 TLC 区。KiF 则提出面向动态 KV 的存内处理（IFP）方案：用可靠 pSLC 写管理吸收动态 KV 追加，并在芯片内集成页对齐专用 GEMV_logit 与 GEMV_attend 加速器解决 V 矩阵访问错配（同时将高开销非线性 Softmax 保留在主机端）。",
        "HiFC 集成于 vLLM 配合支持 GDS 与 pSLC 隔离区的企业级快盘，评估 3 年 TCO 与长上下文扩展吞吐；KiF 在边缘端配置下评估 OPT-2.7B/6.7B 低 Batch 推理对比 FlexGen SSD 卸载。",
        "HiFC 实现 3 年总体拥有成本（TCO）降低最高 4.5×，确保多年耐久运行；KiF 较传统 SSD 卸载实现最高 4.1× 吞吐提升。局限性：HiFC 的多 GPU 横向扩展尚未充分验证；KiF 在 GQA/MLA 压缩 KV 体积后相对优势有所收窄，但只要 KV 访问位于关键路径仍具显著收益。",
    ),
    *paper_deep_dive(
        f"12.2.4 KVNAND（arXiv:2512.03608）{C('kvnand2025')} 与 LLM Inference in a Flash!（arXiv:2609.16161，UC Berkeley，2026）{C('dictkv2026')}",
        "KVNAND 建立无 DRAM 端侧 3D NAND 存内推理的寿命模型：65B 模型以 3 tokens/s 持续解码 5 年将累计产生 143 TB KV 写入，且写入量随吞吐线性膨胀。UC Berkeley 论文则提出颠覆性思路——不靠闪存硬扛动态写，而是用“闪存常驻静态过完备字典 D ∈ ℝ^{m×n} + 极轻量稀疏系数 γ（‖γ‖₀ ≤ K）”将写密集 KV 转化为读密集查表！同时构建包含计算时间 t_comp = N_op/P、传输时间 t_xfer = t_ℓ + t_o + Bytes/B 及并行重叠 overlap(t_1, t_2) = max(t_1, t_2) + (1−ρ)·min(t_1, t_2)（式 2–4，CIM-SSD 取 ρ = 0.9）的完整解析能耗与时延模型。",
        "两大算法支柱：（a）全整数无浮点推理流水线——采用 SmoothQuant + 组大小 g = 128 的 W8A8 量化，对 Softmax、RMSNorm、IntSiLU 用二阶整数多项式与牛顿-拉夫逊整数开方替代浮点；关键消融发现直接用组量化跑整数非线性会因动态范围过大溢出 NaN，必须对 Softmax/RMSNorm 输入实施 Token 级 INT16 重定量化与移位防溢出；（b）算法 1（无最小二乘投影稀疏编码）+ 查询感知分层稀疏（式 1）——摒弃高算力开销的 OMP，仅靠线性投影 c = D^⊤ r、选最大相关原子 j★ = argmax_{j∉I} |c_j| 并更新残差 r ← r − c_{j★}·d_{j★} 迭代 K 步，完美适配 Flash CIM；每当本地全精度滑窗（W = 128 Token）满时批量压缩最旧 U = 32 Token；注意力阶段不物化完整 KV，直接在字典域算 Q·D_K^⊤，先用 K_low = 3 粗算代理得分 Score(i) = Q · (∑_{j=1}^{K_low} γ_{i,j}·d_{idx_{i,j}})，仅对 Top-10% 关键 Token 精化至 K_high = 16。",
        "评测模型：Llama-3.1-8B（GQA: L=32, H_Q=32, H_KV=8, d=128）与 Qwen-2.5-7B；在 Pile 验证集校准并训练每层独立的 M = 32,768 原子 INT8 字典；精度评测采用 WikiText-2 困惑度与 LongBench 全部 6 大长上下文任务；系统级建模对比 DDR5 NPU（B1/B2）与 PCIe Gen4×4（8 GB/s）/ 16 GB/s 内总线 CIM-SSD（S1 系数放片上 SRAM，S2 系数放 DRAM），上下文跨度 1K–256K。",
        "全整数流水线 WikiText-2 困惑度仅 7.5803（对比 FP16 7.5454，仅差 0.0349）；稀疏字典 + 分层稀疏将动态 KV 写/读流量压降 15×，在 Llama-3.1-8B（43.65 vs 44.07）与 Qwen-2.5-7B（44.23 vs 44.44）上保留 99% LongBench 精度；S2 配置下短上下文（1K）实现 3.1× 时延 / 2.7× 能效优化，长上下文（256K）达 4.4× 时延 / 6.8× 能效优化。",
    ),
    *paper_deep_dive(
        f"12.2.5 商用 NVMe FDP 实盘表征（arXiv:2610.02676，Lan et al.，Penn State & Samsung，2026）与短保持期协同 {C('fdp2026')}",
        "针对商用 NVMe FDP（Flexible Data Placement）消除设备内写放大（Device WAF）的真实边界，论文系统量化了多流并发、RUH 共享比例、冷热预填充比（Prefill Ratio 50%–99%）与 Zipf 偏斜度（skew = 1.4）下的物理 WAF 与 QoS 退化曲线。",
        "（a）零侵入文件系统提示映射——在 RocksDB 仅改动 13 行代码，将 WAL、L0–L3、L4、≥L5 分别映射至 SHORT / MEDIUM / LONG / EXTREME 四档生命周期写提示（对应不同 Reclaim Unit Handle, RUH），跨 XFS/EXT4/Btrfs/F2FS 通用；（b）旁路文件系统路径（TorFS）——用 4K 行 C++ 基于 xNVMe 与 Linux io_uring_cmd 直传 Placement ID（PID），绕开 VFS/块层进一步榨干尾时延；（c）六条工程放置准则——按失效率分组而非按文件盲分、将热随机写隔离在独立 RUH 以独享盘内 OP 空间、并结合短生命周期数据松弛保持期（Relaxed Retention）进一步释放 10–50× 物理 P/E 潜力。",
        "实盘测试采用 3 块商用企业级 Samsung PM9D3a FDP NVMe SSD（容量覆盖 2 TB–8 TB，主文详报 3.84 TB），逐项对比开启 FDP 与关闭 FDP（Conv 基线）；每轮 FIO 微基准连续运行 8 小时（8 路并发顺序 8S、不均匀分区 2%–23% 步进 3%、4S4R、8R 全随机），并通过厂商特定 NVMe/OCP 日志页读取精确物理 WAF；端到端评测涵盖 RocksDB（YCSB-A/E、db_bench）与 MySQL。",
        "不均匀 8S 并发写下，FDP 将物理 WAF 从 ~3.0 压至 ~1.0，平均写时延降 70%（42 ms vs 145 ms）、P99–P99.99 尾时延降 77%、IOPS 提升 3.3×；4S4R 混合下 WAF 从 3.49 降至 1.59（−54%）；90% 冷数据预填下 FDP 维持 WAF ≈ 1.0（对比 Conv 1.81，降 44%）。边界条件：当 8 路全为均匀随机写（8R）且超出盘内 OP 吸收上限时，FDP 优势收敛至 ~9%（WAF 3.60 vs 3.95）。",
    ),
    h3("12.3 横向对比与研究洞察"),
    p("表 17 系统对比了治理大模型 NAND/HBF 写寿命耗竭与冷热分层的五条代表性学术技术路线：", space_below=6),
    std_table([
        ["代表论文与来源", "揭示的写入磨损/能耗痛点", "核心公式 / 算法机制", "复现平台与测试轨迹", "核心量化成效"],
        [f"Gandalf\n(arXiv Oct '26) {C('gandalf2026')}", "Claude Code 日写 81–240 TB KV，1 DWPD 盘寿命仅 0.2–0.4 年", "I_type-aware 式 (3) + 在线门控 h_d / move_cost > α + 惰性最小堆", "vLLM+LMCache+FEMU；Kimi-K3 (72% 线性)；Claude/Bailian/AIPerf", "SSD 寿命平均延长 7.3×，缓存命中率几乎零损失"],
        [f"Hot–Cold Tiering\n(IEEE CAL '26) {C('hotcold2026')}", "Agentic 热集 3% 容量占 98% 读；全 HBF 读功耗暴涨 +7.6 kW/节点", "Write-on-Evict（每块至多写 HBF 一次）+ HBM 热解码 / HBF 冷池恢复", "B200(192G) + 3TiB SLC HBF；Qwen3-Coder-30B + SWE-bench", "会话扩 24×（3,900），恢复仅 +0.084 ms，寿命 20 年，省 7.6 kW"],
        [f"HiFC / KiF\n(NeurIPS / CAL '26) {C('hifc2026', 'kif2026')}", "持续长上下文日写 1.98 TiB；1K Token 触发 32K 碎片小写", "GDS 直换隔离至 200 GiB pSLC（6,000 TiB TBW）；片内 pSLC + GEMV", "vLLM + GDS 企业盘；RTX 3050 + FlexGen (OPT-6.7B)", "3 年 TCO 降最高 4.5×；KiF 吞吐较 SSD 卸载提升 4.1×"],
        [f"KVNAND / Dict-KV\n(arXiv '25 / '26) {C('kvnand2025', 'dictkv2026')}", "65B @ 3 tok/s 5 年写 143 TB；CIM 缺浮点与低写耐久", "W8A8+INT16 全整数 + 无最小二乘投影稀疏编码（M=32768）+ 分层 K=3→16", "Llama-3.1-8B / Qwen-2.5-7B；WikiText-2 & LongBench；1K–256K 建模", "动态 KV 流量降 15×（保 99% 精度）；256K 时延降 4.4×、能效 6.8×"],
        [f"NVMe FDP 实测\n(PSU/Samsung '26) {C('fdp2026')}", "高利用率多流混写致 GC 写放大与尾时延恶化", "RUH 按失效率隔离（13 行 RocksDB 改动 + TorFS io_uring_cmd）+ 松弛保持期", "3× Samsung PM9D3a FDP（3.84TB）；8h FIO + RocksDB/MySQL", "90% 预填 WAF→~1.0（−44%）；不均匀流 P99.99 −77%、IOPS 3.3×"],
    ]),  # Table 12
    callout(
        "第 12 节研究洞察（大模型写寿命与能耗治理的四道防线）：",
        "公式“实际磨损 = 主机写入量 × 设备 WAF ÷ 物理 P/E”精准刻画了学术界的四道防线：（1）注意力语义门控与 Write-on-Evict 热冷分层减主机写与读功耗（Gandalf 延寿 7.3×、Hot–Cold Tiering 延寿至 20 年并省 7.6 kW）；（2）稀疏字典与无损压缩消源头写（Dict-KV 降 15× / LoomKV 降 ~30%）；（3）物理隔离压低 WAF（NVMe FDP 在 90% 利用率下压至 WAF ≈ 1 / HiFC pSLC 分区）；（4）高耐久介质或短保持期抬升物理 P/E（XL-FLASH 50–60 DWPD / Relaxed Retention 10–50×）。这同时警示架构师：绝对不可直接用 1 DWPD 读密集 TLC 盘（如第 15.2 节的 3.84TB 华为盘）无过滤地承接高频 KV Cache 卸载！",
        bg="#fef7e0",
        label_color="#b06000",
        font_size=9.5,
    ),

    # ================= SECTION 10: LLM-on-NAND (IV) Reliability & Fault Tolerance =================
    h2("13. 大模型负载下的 NAND 学术研究（四）：介质可靠性、读干扰与容错协同"),
    h3("13.1 问题机理：高频热读引爆的读干扰雪崩与存内推理的比特容错边界"),
    p(
        "大模型负载把 3D NAND 闪存的可靠性推向了“一热一算”两个极端：（1）在读密集端（常驻模型权重、热点 MoE 专家、RAG 向量索引与高频系统提示词 Prefix KV），同一批物理块会被循环读取数百万至上亿次。由于 3D CTF NAND 每次读取需对同串其余数百条未选中字线施加 6–8V 通过电压 VPASS，高频热读会迅速累积读干扰（Read Disturb）电荷注入误差，迫使 SSD 控制器频繁触发读重试（Read Retry）与整块搬移的读回收（Read Reclaim），使可靠性问题直接演变为剧烈的性能断崖与额外写磨损；（2）在算存融合端（晶圆键合 W2W 3D NAND 存内执行 FFN/Attention），阵列下方 CMOS 逻辑面积寸土寸金，无法容纳传统 SSD 控制器中庞大的软判决 LDPC 译码器；而大模型权重对高位比特（尤其是浮点指数位 MSB）翻转极为敏感，原始误码率（RBER）一旦失控将直接导致困惑度（Perplexity）飙升或静默数据损坏（SDC）。",
        space_below=6,
    ),
    h3("13.2 典型代表论文算法、公式与实验复现级深挖"),
    *paper_deep_dive(
        f"13.2.1 现代商用 SSD 读干扰系统级实证（ACM POMACS / SIGMETRICS '26，POSTECH & ETH Zurich）{C('readdisturb2026')} 与 3D CT 治理 {C('ctdisturb2025')}",
        "首次系统性填补“芯片级读干扰机理 → 系统级整盘性能雪崩”的认知空白：现代高密 3D QLC 单 Block 已含高达 2,816 页，单次多阶梯感应施加的高压 VPASS（~6V）持续更久且波及更多非目标页，一旦块读次数逼近 ~400K 阈值，控制器在硬判决 ECC → Read Retry → 软判决 → Read Reclaim 阶梯间升级，带来剧烈带宽抖动与隐式内部写磨损。",
        f"论文构建严格的三步预处理复现范式（规避 SLC 写缓存与热节流干扰）：① 全盘 TRIM；② 从 LBA 0 顺序写入 90% 容量（450 GB）强制数据落入真实 TLC/QLC 块；③ 静置 30 分钟等待后台 SLC 刷盘与 GC 完毕，随后仅读取中间 LBA 区间（如 200 GB 偏移处）并加装散热片将盘温严控在 40–75°C。基于实测表现将商用盘划分为两类固件策略：Type-1（激进读回收型，短时剧烈掉速但长期维持峰值）与 Type-2（延迟回收/重度依赖 Read Retry 型，导致弱字线局部区域永久性掉速）。同时给出 6 大软硬改进方向（结合 TCAD {C('ctdisturb2025')} 的多档低 VPASS 读压模式、快慢页热读定向迁移与前瞻平滑读回收）。",
        "实测 10 家主流厂商的 15 款现代 PCIe 4.0 M.2 NVMe SSD（500–512 GB，涵盖 96L–232L 3D TLC 与 QLC、含 DRAM 与 DRAM-less 盘）；测试机为 8 台 Intel i9-14900K + 64 GB DDR4 Linux 主机；采用 FIO libaio Direct I/O 每 100 ms 采样，连续压测 30,000 秒（极稳盘延至 1,000,000 秒），涵盖顺序读（1 MiB, QD32, 1 线程）与随机读（4 KiB, QD128, 16 线程）、读范围 64 MB–50 GB、寿命阶段 0%/50%/80% PEC。",
        f"颠覆性发现：① 顺序读受读干扰冲击反而比随机读更惨烈（峰谷差均值 59.8% vs 随机读 46.5%），实测平均读带宽较峰值掉速 22.1%（最差 SSD-N 暴跌 83.8%，从 1,741 跌至 282 MB/s），SSD-A 更周期性跌至 ~1 MB/s 造成整秒级读卡死；② Type-1 盘（SSD-E/J）在纯读零用户写下，因读回收竟悄悄产生高达 516 GB 内部闪存写并消耗 1% 寿命；Type-2 盘（SSD-M）半数 32 MB 区域出现 49.05% 持续性带宽劣化；③ 论文还成功演示了“纯顺序读侧信道性能攻击”——低权限租户仅读自身 LBA 即可拖垮同盘其他应用尾时延；前瞻式读回收方案 {C('ctdisturb2025')} 可削减 73% 管理开销。",
    ),
    *paper_deep_dive(
        f"13.2.2 NVLLM（arXiv:2604.25699v2，Hao, Shan et al.，东南大学，2026）{C('nvllm2026')}",
        "针对端侧单 Batch 交互式推理（分析 610 万轮 ShareGPT/UltraChat/OASST1 对话显示“短 Prompt、长生成”主导，70B 模型 3 tok/s 仅需 0.42 TOPS 算力却受限于内存墙），论文解耦部署：占参数 ~70%、规律流式访问的 FFN 留在晶圆键合（W2W）3D NAND 存内执行，动态不规则的 Attention 与 KV Cache 留在 DRAM+NPU。直击两大芯片级死结：① 原始 NAND 读 RBER 会显著推高 LLM 困惑度并拉低精度；② 阵列下方 CMOS 逻辑面积严格受限，无法塞入庞大同步 ECC。",
        "两大核心算法：（a）算法 1（OoO-ECDP 乱序容错点积引擎）——将权重列按段因子 d 切分并与校验位拼接 v = Concat(w_d, p_{n−d})，每条 PE 通道内置轻量检测器 Checker(v, L(n, d))；无错直接做混合精度 BF16/INT8 MAC 累加 s ← s + w_d·a；一旦检错则非阻塞记入共享计分板 B ← B ∪ {ptr}，利用双缓冲与飞权重寄存器（Fly-Weight Register）立刻旁路切换至下一健康权重段，由共享多周期纠错器异步纠正回填，实现满周期 MAC 零停顿且零精度损失；（b）算法 2（KV 感知动态调度）——随上下文增长监控 NPU 周期增量 ΔC，计算阈值 C_th = ⌊P/u⌋·C_NPU，当 ΔC > C_th 时令 k = ⌈ΔC / C_th⌉ 并更新簇级位图 B^(n) ∈ {0,1}^{1×H}，动态把部分 Q/K/V/O 投影列迁回 NAND 侧执行以维持恒定吞吐。",
        "仿真与综合链路：3D-FPIM 建模平面级 3D NAND（32/48/64 Plane，2×2 簇，16 KiB 页缓冲，单 Plane 面积 3.07 mm²，tR = 5.12 µs，内部聚合带宽达 100 GB/s，总容 128 GiB）+ Ramulator2/DRAMPower 建模 LPDDR5X + 周期精确 C++ 模拟器；NPU 与 NAND CMOS 用 Verilog 在 TSMC 28 nm 下经 Synopsys Design Compiler 综合（NPU 0.46 mm² / 240 mW @ 500 MHz；NAND CMOS 逻辑 2.69 mm² / 896 mW @ 350 MHz，解耦 ECC 较整体 ECC 省 2.0× 面积、1.3× 功耗）。评测 INT8 OPT-1.3B–30B 与 LLaMA2-7B（注入随机 RBER 位翻转），对比 A800 80GB FlexGen（GPU-DRAM/SSD）、Cambricon-LLM 与 ISCA '25 AiF。",
        "仅付出 2.7% NAND CMOS 额外面积，在非零 RBER 下维持零精度损失：较 A800 GPU-SSD 吞吐提速 16.7–37.9×（22.4–37.9× on OPT）、端到端时延降最高 28.2×；较 Cambricon-LLM（3.6 tok/s）提速 4.7×、数据搬运能耗降 5.63×；较 ISCA '25 AiF（13.1 tok/s）提速 1.3×。局限性：属架构综合与仿真验证，依赖未来 W2W 晶圆键合定制化流片。",
    ),
    *paper_deep_dive(
        f"13.2.3 权重闪存原生编码与低错运算 —— WISER（DATE '21）{C('wiser2021')}、ECC-DNN（arXiv:2602.00076）{C('eccdnn2026')} 与 MCFlash（arXiv:2605.05119）{C('mcflash2026')}",
        "三项工作从器件编码与数学约束层面绕开传统重型 ECC 开销：（1）WISER 利用神经网络权重集中在零值附近的偏态分布与 MLC/TLC 非对称电压态掉电误差规律；（2）实数域 ECC-DNN（2026）打破“存储错与计算通路错分治”的传统，在权重空间直接植入实数域纠错子空间；（3）MCFlash（2026）解决商用现货 3D NAND 执行片内批量按位运算（Bulk Bitwise）时高磨损误码率飙升的难题。",
        "（a）WISER（Samsung & SKKU）：对权重位实施条件翻转（Weight-bit Inversion），把高位敏感比特映射至电荷最稳定的擦除/低态电压区间，以极简反转标志位替代冗余校验位；（b）实数域 ECC-DNN：在训练期对权重矩阵与中间输出施加结构化实数线性奇偶约束（零额外参数量增长），推理期借助低复杂度线性规划（LP）与稀疏恢复联合定位并纠正内存位翻转与算术通路错误；（c）MCFlash：完全基于商用 3D NAND 标准用户态指令，结合 MLC 多态编码与随磨损动态调优的读参考电压 V_REF，直接在芯片阵列内执行无错按位逻辑运算。",
        "WISER 在 16K P/E 磨损的 MLC NAND 上评测 8-bit/16-bit VGG-16 精度；ECC-DNN 在 256×784 权重层上开展 10 次独立随机错误注入测试（多达 210 个并发权重/通路错误）；MCFlash 在跨代际、涵盖浮栅（FG）与电荷俘获（CT）的多种商用现货（COTS）3D NAND 颗粒上开展超 10 亿次片内按位操作与 10,000 次 P/E 实测。",
        "WISER 在 16K P/E 磨损下无需重型 ECC 即大幅稳住推理精度；ECC-DNN 在单层多达 210 个并发错误下仍保持与无错基线近乎一致的测试准确率；MCFlash 在新块上达成超 10 亿次零误码片内运算，且在 10,000 次 P/E 磨损后仍将误码率压在 0.015% 以下。",
    ),
    *paper_deep_dive(
        f"13.2.4 大规模推理集群的分级 SDC 校验与“丢弃重算代纠错”工程实践 {C('sdc2026')}",
        "面向云端大规模 LLM 推理集群（如 NVIDIA CMX G3.5 分布式 KV 层与权重分发），系统将存储对象按语义严格划分为“不可再生持久化权重”与“可低成本重算的派生 KV 状态”，打破传统块存储对所有 LBA 强制同等毫秒级重型纠错的僵化假设。",
        "（a）模型权重强端到端校验——推理实例启动或热切换加载权重前，强制逐张量核验端到端校验和，彻底阻断单个 FP16/BF16 指数位静默翻转（SDC）导致的永久性模型幻觉/精度崩塌；（b）KV Cache 轻量块校验 + 快速失败重算——写入 CMX/SSD 层的每个 KV 块附带轻量每块校验和；读取时一旦发生校验不匹配，或底层 SSD 触发耗时的软判决 LDPC/RAIN 重建（结合 NVMe Read Recovery Level 快速失败模式），立即向调度层报错并由 GPU 直接丢弃重算对应 Prefix，用确定性低开销算力置换毫秒级存储长尾。",
        "适用于多节点云端推理引擎（vLLM / SGLang / Dynamo）配合支持 NVMe RRL（Read Recovery Level）与端到端数据保护（PI / Metadata Checksum）的企业级 NVMe SSD 集群。",
        "在零额外重型 ECC 硬件改动下，既杜绝了权重静默损坏风险，又把老化 SSD 的软判决读重试长尾从推理 P99.9 曲线中彻底剔除。边界条件：仅适用于重算代价低于超时违约惩罚的派生 KV 块（对超长 100K+ 上下文整块丢弃重算代价较高，需细化校验块粒度至 128–1K Token）。",
    ),
    h3("13.3 横向对比与研究洞察"),
    p("表 18 汇总了大模型负载下治理 NAND 读干扰、存内 RBER 与静默数据损坏（SDC）的代表性学术与工程方案：", space_below=6),
    std_table([
        ["代表论文与实践", "面对的可靠性威胁", "核心公式 / 容错机制", "复现平台与测试规模", "核心量化成效"],
        [f"Read Disturb 实证 & 3D CT\n(POMACS '26 / TCAD) {C('readdisturb2026', 'ctdisturb2025')}", "热权重/RAG 循环读引爆读干扰、Read Retry 与读回收雪崩", "3 步去 SLC 缓存预处理 + 识别 Type-1/2 固件；低 VPASS + 前瞻读回收", "10 厂 15 款 Gen4 TLC/QLC SSD（96–232L），30,000s FIO 压测", "顺序读均值掉速 22.1%（最差 83.8%，跌至 1 MB/s）；前瞻治理降开销 73%"],
        [f"NVLLM (OoO-ECDP)\n(arXiv '26) {C('nvllm2026')}", "W2W 3D NAND 存内 FFN 面积受限 + RBER 拉高困惑度", "算法 1 检错/纠错解耦乱序点积旁路 + 算法 2 位图动态 KV 调度", "3D-FPIM + TSMC 28nm 综合（64 Plane, 100GB/s）；INT8 OPT-30B", "仅 2.7% CMOS 面积零精度损失；加速 16.7–37.9×，能耗降 5.63×"],
        [f"WISER / ECC-DNN / MCFlash\n(DATE / arXiv '26) {C('wiser2021', 'eccdnn2026', 'mcflash2026')}", "高磨损状态漂移、存储/通路联合错、片内运算误码", "权重位翻转避高错态；实数域线性约束 LP 纠错；动态 VREF 片内运算", "16K P/E MLC；256×784 注入 210 错；COTS 3D FG/CT 10K P/E", "16K P/E 稳保精度；210 错零掉点；MCFlash 10K P/E 误码 <0.015%"],
        [f"大规模推理分级 SDC 防护\n(云端/CMX 实践) {C('sdc2026')}", "权重指数位静默腐败（永久幻觉）与 KV 重试拖垮尾时延", "权重强端到端校验和；派生 KV 轻量块校验 + RRL 快速失败丢弃重算", "vLLM/SGLang + CMX G3.5 / 企业级 NVMe SSD 集群", "杜绝静默精度崩塌，同时消除毫秒级软判决重试长尾"],
    ]),  # Table 13
    callout(
        "第 13 节研究洞察（从“统一 10⁻¹⁸ 强纠错”迈向“大模型语义分级可靠性”）：",
        "传统块存储将每一字节视为同等不可容错的金融账本，付出巨大 LDPC 面积、Read Retry 尾时延与 Read Reclaim 写放大代价（如 POMACS '26 实测纯读竟悄悄触发 516 GB 内部写与整秒级卡死）。而大模型工作负载天然具备鲜明的语义分层：静态权重与向量图拓扑极怕高位比特静默翻转和热读干扰（需要低读压/前瞻读回收、端到端校验或 NVLLM 式 2.7% 面积乱序无损纠错）；动态 KV Cache 则是短寿命派生数据，最适合“轻量检错 + 快速失败丢弃重算 + 松弛保持期”的软硬协同契约。这一范式转变正在重塑下一代 AI-Native SSD 与 HBF 的纠错电路设计。",
        bg="#fce8e6",
        label_color="#c5221f",
        font_size=9.5,
    ),

    # ================= SECTION 11 (NEW): Cross-Tier & Cross-Object Frontiers =================
    h2("14. 跨介质与跨对象前沿：CXL 内存池化/PNM、Agent 文件系统记忆与 Engram 稀疏查表"),
    p(
        "将视野从单一 NVMe SSD 拓展至完整的“GPU HBM ↔ 封装内 HBF ↔ CXL 内存池/近内存处理 ↔ Host DRAM ↔ NVMe SSD”多级存储体系，2025–2026 年的学术与产业前沿进一步催生了三大跨越纯闪存边界的关键方向：（1）用 CXL 2.0/3.x 池化内存与 CXL-PNM 填补 HBM 与 SSD 之间百纳秒至微秒级的共享 KV 断层；（2）面向长周期自主智能体的持久化文件系统记忆（Filesystem-Based Memory / SMFS），将 SSD 上的 Agent 记忆从黑盒向量检索重构为可审计的层级文档树；（3）以 DeepSeek Engram 与 Strata 开源运行时为代表的新型“条件记忆 / N-gram 稀疏查表”存储对象，推动多类异构对象在 GPU、Host DRAM 与 SSD 之间的联合放置与异步预取。",
        space_below=6,
    ),

    h3("14.1 CXL 内存池化、近内存处理与云原生共享 KV 层"),
    *paper_deep_dive(
        f"14.1.1 Beluga（ACM SIGMOD '26 / arXiv:2511.20172，Yang, Hu, Li et al.，阿里云）{C('beluga2026')}",
        "剖析主流 RDMA 分布式 KV 内存池（如 Mooncake / Dynamo）的三大内生瓶颈：① CPU 驱动路径强制经 Host DRAM Bounce Buffer 二次拷贝；② 控制面同步沉重——H20 实测 16 KB 传输总耗时 10.55 µs 中仅 2.68 µs 用于搬运，其余 8 µs（近 75%）耗在核启动与跨组件同步；③ Qwen-32B（GQA）单 KV 块需 128 次非连续 20 KB 传输，RDMA 轮询核更长期霸占宝贵 CPU 核或 GPU SM。Beluga 首次在商用 CXL 2.0 交换机硬件上打通多机 GPU 集群直访统一 TB 级内存池，将网络协议降维为原生 load/store 内存语义。",
        "基于实机全面剖析给出 9 条软硬优化法则（O1–O9）：（a）跨主机无硬件一致性（CXL 2.0）软件协议——CPU 写用非临时存储 ntstore（16 KB 仅 2.41 µs，对比 UC 内存 281.56 µs 快 116×）、读前显式 CLFLUSH（5.98 µs）；Intel DSA 引擎直接操作 UC 内存（写 1.69 µs / 读 2.12 µs）；GPU 侧设为 UC 并关闭 DDIO 绕过 LLC（D2H 9.14 µs / H2D 10.55 µs）；（b）时延与带宽优化——规避 CUDA 运行时在 UC 内存 <24 KB 触发 1.23 ms 悬崖的陷阱，采用自定义 CUDA Copy Kernel 合并散点拷贝；定位 CPU Root Complex（RC）为 GPU 访 CXL 带宽受限（26 GB/s vs 55.4 GB/s）根源，通过多 PCIe/CXL 适配器扩展与 2 MB 跨设备交错并行（每卡 22.5 GB/s）拉满聚合带宽；（c）Beluga-KVCache——通过 DAX + mmap() 暴露平坦无层级共享地址空间，配合 CXL-RPC 彻底取消复杂本地/远端局部性调度。",
        "商用实机平台：双路 Intel Xeon 8575C + 2 TB DDR5 + 8× NVIDIA H20（96 GB）+ 2× PCIe 5.0 x16 CXL 适配器，接入双芯片 XConn XC50256 CXL 2.0 交换机（每芯片 256 Lanes / 2 TB/s，64B 时延 ~750 ns）与 8 TB CXL 内存池（32× 256 GB DDR5），对比 4× ConnectX-7（双口 200GbE）RDMA 内存池与 Mooncake，集成于 vLLM 评测。",
        "CXL 读/写时延较 RDMA 内存池分别降低最高 6.3× / 7.0×（64 KB CXL→GPU 仅 11.73 µs，逼近本地 CPU→GPU 的 10.32 µs）；在 vLLM 中实现 TTFT 降低 89.6%、吞吐较 RDMA 基线提升 7.35×、较 Mooncake 提升 4.79×；硬件单价方面，CXL 交换机每 64 GB/s 仅 $218.75（对比 Mellanox RoCE 交换机 $800，降本 73%）。局限性：CXL 2.0 跨机缺乏硬件缓存一致性，且现行服务器架构仍需绕经 CPU Root Complex（未来直连 GPU–CXL Switch 将再释带宽）。",
    ),
    *paper_deep_dive(
        f"14.1.2 CXL-PNM（arXiv:2511.00321，Kim, Lee, Choi, Park et al.，汉阳大学 & Samsung，2025）{C('cxlpnm2025')}",
        "针对 1M Token 超长上下文无驱逐（Non-Eviction）动态稀疏选择（如 ArkVale）在纯 CXL 内存扩展下的双死穴：① 随上下文增至 320K–1M，页召回（Recall）次数线性膨胀打爆 CXL 链路；② GPU 显存被 T_Budget 召回页占满，被迫压小 Batch Size，导致全连接层（FC）GPU 利用率断崖式暴跌。论文主张把 Token 页摘要、相似度打分与解码期 Attention 下沉至 CXL Type-3 设备内部近内存处理（PNM），使 GPU 与 PNM 间通信仅限于当前步 Q/K/V 激活，通信量彻底与上下文长度解耦（O(1) 恒定）。",
        "三大架构与算法机制：（a）7 nm 定制 CXL-PNM 加速器——基于 LPDDR5X CXL 模组（单卡 512 GB、1.1 TB/s 带宽、150 W 整卡功耗，含 32 个可重构向量单元 VPU  tile、4,096 乘加器达 8 TFLOPS、并行归并 Top-K 排序器与 LUT Softmax SFU），单套 VPU 动态切换 GEMV / Min-Max 页摘要 / 距离打分三种模式；（b）TP→DP 免归约异构并行——GPU 侧 FC 沿用张量并行（TP），而多张 CXL-PNM 侧 Attention 改用数据并行（DP）按请求分片独立完成本地 Top-K，彻底消除 CXL 缺乏卡间直连导致的 (N−1)× 跨设备归约消息；（c）算法 1（PnG-KV 混合稳态令牌选择）——在保留全 Batch B 喂饱 GPU FC 的前提下，通过位掩码比对仅将持续高相关的少量稳态令牌 T_Steady（T_Steady × B ≤ |P|，比例设 #GPU / (#GPU + #PNM)）常驻 GPU 与 PNM 并行算局部 FlashAttention，消除 PNM 计算期 GPU 闲置。",
        "扩展 Linux DAX（/dev/dax0.0 + /dev/mem）与 Python 零改码运行时；用 7 nm 综合时序/功耗参数校准周期精确模拟器，对比最多 8× NVIDIA A100-80GB DGX（FasterTransformer）与纯 CXL 内存扩展基线；评测 Llama3.1-8B / 70B / 405B 在 128K–1M 上下文（InfiniteBench En.Sum）下的单机与机架级吞吐、每 Token 能耗与 TCO。",
        "PnG-KV 较纯 PNM-KV 平均再提速 28.3%，较 GPU+CXL-Mem 基线实现最高 21.9× 吞吐提升、60× 每 Token 能耗下降（Llama3.1-70B 2 GPU + 8 PNM 下 Batch 从 1 扩至 96，FC 效率飙升 96×）与 7.3× TCO 效率提升。局限性：当 PNM 卡数仅等于 GPU 卡数时，低带宽 PNM Attention 可能抵消 FC Batch 增益，需按 2–4× 比例配置 PNM 卡。",
    ),
    *paper_deep_dive(
        f"14.1.3 CXL 介质谱系横评与云原生可组合调度：Samsung CXL KV Storage（IEEE Computer '26）{C('cxlkvstore2026')}、Evaluating CXL Pooling（HiPCW '25）{C('evalcxl2025')}、Composable CXL（arXiv:2609.10790）{C('composablecxl2026')} 与 Adaptive CXL（INFOCOM '26）{C('adaptivecxl2026')}",
        "系统厘清不同 CXL 介质形态、拓扑解析边界与 Kubernetes 集群编排能力：（1）Samsung 研究在统一 vLLM+LMCache（多线程改造）软件栈下横评四类真实 CXL Type-3 硬件——纯 DRAM 扩展卡 CMM-D、DDR+NAND 混合扩展卡 CMM-H、CXL 交换机池化 CMM-B 与 Samsung 原型 CMM-MP（PCIe Gen5 x8 + 双 200GbE + Agilex 7 FPGA + 48 GB 本地缓存）；（2）HiPCW '25 建立解析吞吐模型 K_work(L) = α·B·L，对比纯 HBM 重算、800GbE 远程 DDR（T_pipe = 5 µs, 重叠率 ψ = 0.05）与 CXL 3.1 池化（PCIe Gen6 x16 有效 100 GB/s, T_pipe = 1.11 µs, ψ = 0.25）；（3）Composable CXL 解决跨节点容器共享物理内存区的云原生调度与零外部元数据服务难题；INFOCOM '26 进一步建模内存池化云下的自适应 CXL KV 调度策略。",
        "（a）Samsung 零改码 NUMA 映射——将四类 CXL 设备统一暴露为无 CPU NUMA 节点，通过 mbind 绑定 LMCache 分配路径，精确隔离硬件介质差异；（b）Composable CXL 云原生全栈——实现 Kubernetes DRA（Dynamic Resource Allocation）驱动，按需通过 Fabric Manager 组合内存刀片区域并映射为跨节点 DAX 设备，经统一 CDI 名称注入多机 Pod；在共享介质内部直接嵌入“原子槽位位图 + 并行键数组”目录，完全省去 Redis/Mooncake 等外部元数据查询服务；（c）Adaptive CXL Scheduling（INFOCOM '26）——根据云集群多租户请求波峰与 CXL 池带宽压力自适应调节 KV 在 HBM 与 CXL 池间的迁移与驱逐策略。",
        "Samsung 实测 Llama-3.1-8B（512–122K Token，最高 64 并发 / 231 GB 聚合 KV）；Composable CXL 在双节点集群 + Seagate 原型 FPGA 可组合内存刀片（512 GiB 共享区，双口 CXL 1.1 over PCIe Gen5 x16）+ vLLM/llm-d 上评测 Qwen2.5-7B-Instruct，对比 100GbE RoCEv2 与节点本地前缀缓存。",
        "Samsung 实测 122K 上下文下 CMM-D / CMM-B / CMM-MP 均实现较纯 GPU 显存 9× 请求吞吐提升（与本地系统 DDR 持平，证明 CXL 交换/以太网池化几乎无损），而带 NAND 后端的 CMM-H 因闪存带宽较低仍获 2× 提升并显著降低每 GB 成本；HiPCW '25 模型证明越过 ~20K 拐点后 CXL 3.1 在 100K+ 上下文下仍稳守近基线吞吐；Composable CXL 实测读带宽 27–28 GB/s（延迟较 100GbE RoCEv2 低 2.4×、带宽高 2.2×），跨节点 Prefix 命中率达 95.4%–99.5%，将 TTFT 骤降 5.5×–36.6×，且跨节点与同节点复用的“共享差距（Sharing Gap）”仅 1%–4%。",
    ),

    h3("14.2 Agent 持久化记忆：文件系统范式（Filesystem-Based Memory 与 SMFS）"),
    *paper_deep_dive(
        f"14.2.1 Filesystem-Based Memory for LLM Agents（arXiv:2607.26637，Zhou, Yu, Han, McAuley et al.，UIUC / UCSD / Adobe，2026）{C('fsmem2026')}",
        "打破“Agent 长期记忆必须构建专用向量库/超图数据库”的学术默认，首次对工业界（如 Claude Code Auto Memory、Letta Context Repositories）广泛落地的“Markdown 目录树文件系统记忆”进行系统化形式建模与可持续性实证。形式化记忆库 ℳ 为带根路径层级的文件集合 f = (p_f, d_f, c_f)（路径、一行摘要描述、正文），提出良构分类树的五大契约（P1 兄弟可分、P2 兄弟相关、P3 父覆盖子、P4 树距映相关、P5 结构经济），并验证“Agent 能否随记忆增长维持目录健康、且组织成本能否回本”两大核心假设。",
        "将文件系统记忆抽象为围绕同一存储 ℳ 与可互换工具链 ℋ 的三角色闭环（式 1–3）：① 管理 Agent ℳ_t = m_π^ℋ(ι, x_t, ℳ_{t−1}) 负责增量写入、合并、拆分与重构；② 检索 Agent (a, Γ) = s_{π'}^{ℋ_r}(ι, q, ℳ) 通过只读文件/正则工具导航树结构并返回带行号引用 Γ 的答案；③ 执行 Agent (ξ_i, z_i) = e(τ_i, Γ_i) 消费技能文件并输出轨迹供管理 Agent 蒸馏为程序性技能（Skills），实现声明式对话记忆与程序性技能的“单库统一”。系统横评 6 种形态（Closed-book、BM25 切块、逐字转储 Verbatim Dump、目录归类、保留式重组、压缩式重组、Agent 自主策展）与 3 种工具链（6 操作记忆工具、+BM25、Bash Shell）。",
        "对话记忆评测覆盖 LoCoMo（158 题）、PersonaMem（32K / 128K 两档精确匹配）与 REALTALK（21 天真实人类对话）；程序技能评测覆盖 ALFWorld 140 个家庭具身任务链（全链路无泄漏累积）；主干模型跨越 gpt-5.4-nano / mini / gpt-5.4 阶梯与 gpt-4.1 执行阶梯，完整计量未缓存/缓存输入 Token、工具轮次、构建费用（$）与树健康度轨迹。",
        "五大反直觉实证结论：① 组织目录的明确红利是“检索经济性”——在 128K 大语料上，有序重组存储将单次查询成本较逐字转储压降超一半（PersonaMem 128K：1.6¢ vs 3.9¢），但并无任何 Agent 能仅靠目录组织直接换来更高回答准确率；② 自由重组默认会“静默丢细节”（REALTALK 准确率从 77.6% 暴跌至 41.2%），必须显式加入“保留每条事实”约束；③ 树结构由模型习惯而非规模决定，且随规模增长除最强管理模型外组织度均会退化；④ 工具链（如换为 Shell）对文件分片形态的塑形力度不亚于更换主干模型。这对底层 SSD 存储的启示在于：Agent 持久化记忆正演化为海量小 Markdown 文件的频繁原地追加、正则扫描与跨目录重命名，对文件系统元数据 IOPS 与小块写放大治理提出新要求。",
    ),
    *paper_deep_dive(
        f"14.2.2 SMFS —— Memory as a Filesystem（Supermemory Research，2026 年 5 月）{C('smfs2026')}",
        "直面传统朴素文件目录在大规模知识库（近万文件）中引发的 Agent 盲目 grep/全文件读取 Token 爆炸问题，SMFS 将语义抽取、实体关系图与时间衰减索引封装为标准 POSIX/虚拟文件系统视图（xAFS），使编码与通用 Agent 无需学习专用记忆 API，仍以熟悉的 ls / cat / grep 文件原语实现语义级精准按需加载。",
        "后端持续将多轮对话与文档流解析为带命名空间、时效演进与交叉链接的语义节点，动态投影为分层虚拟路径与轻量索引摘要；前端仅在 Agent 触发目录浏览或按需读取时物化高相关语义片段，避免把数万行原始日志塞入上下文窗口或触发底层 SSD 的全目录暴力扫描。",
        "在 xAFS 评测基准（9,988 文件大规模语料库）上对比朴素文件系统，分别驱动 Claude Code 与 Codex 执行长程检索与编码任务，统计累计上下文 Token 消耗与单题 API 成本。",
        "相比朴素文件系统，SMFS 在 Claude Code 上将累计 Token 消耗降低 3×、在 Codex 上降低 1.75×，单题推理成本降低 64%（降至 $7.79/题），在保持文件系统可审计性与工具兼容性的同时，大幅压降了 Agent 记忆层的端到端计算与存储 I/O 开销。",
    ),

    h3("14.3 跨对象联合刻画与新型稀疏记忆表：DeepSeek Engram 与 Strata 开源运行时"),
    *paper_deep_dive(
        f"14.3.1 DeepSeek Engram —— Conditional Memory via Scalable Lookup（arXiv:2601.07372v2，DeepSeek-AI & 北大，2026）{C('engram2026')}",
        "提出独立于 MoE（条件计算）的大模型第二稀疏轴——条件记忆（Conditional Memory）：指出自然语言中大量命名实体与固定搭配属于静态局部模式，标准 Transformer 被迫消耗前数层 Attention+FFN“用算力模拟查表”。论文通过构造固定总参 P_tot 与固定激活参 P_act 的稀疏分配问题（式 7）：P_MoE^(sparse) = ρ·P_sparse，P_Engram = (1−ρ)·P_sparse，首次发现清晰的 U 型缩放律——纯 MoE（ρ = 1）并非最优，将 20%–25% 稀疏参数预算分配给 O(1) 查表记忆（最优 ρ ≈ 75%–80%）在各算力规模下均实现最低验证损失，且在无限记忆区呈现对数线性幂律收益。",
        "（a）稀疏哈希检索（式 1–2）——先经规范化词表投影 𝒫: V → V' 将 128K 词表压缩 23% 合并同义变体，再对后缀 N-gram g_{t,n} 用 K 个独立乘-异或哈希头 φ_{n,k} 在素数大小嵌入表 E_{n,k} 中 O(1) 取向量拼接为 e_t；（b）上下文感知门控与卷积融合（式 3–6）——以当前隐状态 h_t 为 Query、检索向量 k_t = W_K e_t 为 Key，计算 RMSNorm 归一化标量门控 α_t = σ(RMSNorm(h_t)^⊤ RMSNorm(k_t) / √d) 抑制哈希冲突与多义噪声，再经核宽 w=4 因果深度卷积 Y = SiLU(Conv1D(RMSNorm(α_t·W_V e_t))) + α_t·W_V e_t 残差注入主干特定层（如 30 层模型的第 2、15 层，与 mHC 4 分支共享表与 W_V）；（c）基础设施感知解耦（系统级杀手锏）——与 MoE 依赖运行时隐状态动态路由截然不同，Engram 的查表地址仅由输入 Token ID 100% 确定性决定，推理期在进入目标层之前即可提前异步从 Host DRAM 经 PCIe 预取嵌入行，将通信完全隐藏在前面层的 GPU 计算中；且自然语言 N-gram 天然服从 Zipf 长尾分布，完美契合 HBM → Host DRAM → NVMe SSD 多级缓存分层。",
        "在 262B Token 上严格同激活参（3.8B）对比 Dense-4B、MoE-27B（72 路由专家）、Engram-27B（55 路由专家 + 5.7B Engram，ρ = 74.3%，N=3, K=8, d=1280）与 Engram-40B（18.5B Engram）；长上下文经 YaRN 扩至 32K 评测 LongPPL 与 RULER；系统效率实测将高达 100B 参数 Engram 表卸载至 Host DRAM 经 PCIe 异步预取。",
        "同参同算力下 Engram-27B 全面超越 MoE-27B：知识类 MMLU +3.0/+3.4、CMMLU +4.0，通用推理与代码增幅更大（BBH +5.0、ARC-C +3.7、HumanEval +3.0、MATH +2.4）；机制分析（LogitLens + CKA）证实 Engram 第 5 层表征已等效 MoE 第 12 层（等效加深网络），并释放注意力容量使 Multi-Query NIAH 从 84.2 飙升至 97.0；最震撼的系统结果：将 100B 参数 Engram 表卸载至 Host DRAM 的推理额外开销 < 3%，彻底突破 GPU 显存对模型知识容量的物理枷锁。",
    ),
    *paper_deep_dive(
        f"14.3.2 Strata 开源运行时（GitHub Niko1221/Strata，2026）与 SSD 上 N-gram/Engram 表按行读取 {C('strata2026')}",
        "将 DeepSeek Engram 揭示的“跨对象异构分层”率先推向消费级单机硬件（仅 12 GB 显卡 + 32–64 GB 内存 + NVMe SSD）运行 125B–180B+ 超大 MoE 模型的工程现实（如 Qwen3.8-Flash-Next 180B：48 层 × 512 专家 = 24,576 个细粒度专家，每 Token 仅激活 10 个，另附带独立 28.8 GB N-gram 查表文件；以及 DeepSeek-V4.1-Flash）。传统全显存运行时需 94–120 GB 显存，而 Strata 通过对四类存储对象的访问频率与粒度实施精准解剖，在不爆显存前提下压榨出高交互速率。",
        "四层跨对象联合放置运行时架构（C++/CUDA/Metal/HIP + Tauri）：（a）GPU VRAM（12 GB 起步）——常驻所有 Token 必经的核心层（Attention / DeltaNet、Router、共享专家、LM Head、KV Cache）并用剩余显存动态缓存最高频热专家（自适应会话热度，每增加 1 GB 显存多驻留 ~700 个专家）；（b）Host DRAM（48–64 GB）——驻留全量 MoE 温/冷专家权重，当某 Token 路由至未命中显存的专家时，由 CPU 在系统内存原位并行算完（免去经 PCIe 搬运大块专家权重），并与 GPU 侧计算重叠，同时在 <32 GB 显存卡上将 DSpark-3 草稿模型主权重置于内存实现“零抢占显存”的投机解码（1.5–2.8× 无损加速）；（c）NVMe SSD 按行细粒度读取——将庞大的 28.8 GB N-gram / Engram 查表完全留驻本地 NVMe SSD，每生成一个 Token 仅按确定性索引从 SSD 细粒度读取极少数目标行（完全不占用宝贵 DRAM/VRAM 容量），仅在内存不足时才降级从 SSD 流式读专家；（d）分块 Prefill（8,192 Token/块）与逐层 PCIe 流水预取。",
        "开源实机社区基准覆盖消费级 NVIDIA RTX 3060 / RTX 5070（12 GB VRAM + 32–64 GB RAM + NVMe SSD）、双卡无 NVLink RTX 3090 及 Apple Silicon 统一内存平台，运行 Qwen3.8-Flash-Next（Q2_0 / IQ3 / 4-bit）、Qwen3.6-35B-A3B 与 DeepSeek-V4.1-Flash-1214，提供 OpenAI / Anthropic 兼容 API 对接编码 Agent（注：同时期开源工作 Hibana 亦在统一内存 GB10 设备上验证了 SSD 直接承载 Engram 表与会话缓存）。",
        "在 12 GB RTX 5070 上运行 2-bit 量化 125B 模型达 94 tok/s，在 12–16 GB 显卡跑 DeepSeek-V4.1-Flash 达 29–39 tok/s（最高 256K 上下文零 OOM），双 RTX 3090 无 NVLink 提速最高 4.6×。核心存储启示：28.8 GB N-gram/Engram 表在 SSD 上呈现高确定性、极小粒度（数百字节至 4KB 按行读）、纯只读、强 Zipf 偏斜四大特征——这恰好是第 4 节 4KB/512B 原生细粒度 XL-FLASH Gen 3 最完美的天然负载！",
    ),

    h3("14.4 五大存储对象跨介质联合刻画与研究洞察"),
    p("表 19 打破“单一介质视角”，横向联合刻画大模型系统中五大核心存储对象的访问物理特征、最适配存储介质层与代表性学术/开源系统：", space_below=6),
    std_table([
        ["存储对象类别", "读写比与生命周期", "访问粒度与可预测性", "核心瓶颈与最适配介质层", "代表性论文与开源系统"],
        ["模型权重\n(Dense / FFN / MoE)", "纯只读（部署写一次）；生命周期数月", "稠密大块顺序（MB 级）；MoE/神经元稀疏（4KB–数 MB）；层级完全可预测", "瓶颈：容量墙与热读干扰刷新；适配：HBM + 封装内 HBF (FLINT) / 端侧 UFS·NVMe", f"ZeRO-Inference {C('zeroinfer2022')}、FlexGen {C('flexgen2023')}、LLM in a Flash {C('llmflash2024')}、FLINT {C('flint2026')}、KAIST CBD {C('hbmhbfpool2026')}"],
        ["热 / 共享 KV Cache\n(活跃解码 & Prefix)", "读极密集（每步全扫）+ 跨请求高复用；秒–分钟级", "页块 16–256 Token（数 KB–百 KB）；多机共享需低延迟 load/store", "瓶颈：带宽与跨机共享时延；适配：HBM（热集）+ CXL 2.0/3.x 内存池 / CXL-PNM", f"Beluga {C('beluga2026')}、CXL-PNM {C('cxlpnm2025')}、Samsung CXL {C('cxlkvstore2026')}、Composable CXL {C('composablecxl2026')}、Mooncake {C('mooncake2025')}"],
        ["冷 KV / 稀疏 Attention\n(暂停会话 & 长历史)", "一次追加写入、恢复/稀疏命中时读；分钟–小时级", "块稀疏（16–64 Token）或整会话大块（1.5–256 MB）；前瞻 2–4 层可预测", "瓶颈：日百 TB 写磨损 + 读写互扰 −60%；适配：XL-FLASH / pSLC / FDP SSD / HBF 冷池", f"Tutti {C('tutti2026')}、Janus {C('janus2026')}、MiniMax-M4 {C('minimaxm4_2026')}、Gandalf {C('gandalf2026')}、Hot–Cold HBF {C('hotcold2026')}、HiFC {C('hifc2026')}、InstAttention {C('instinfer2025')}"],
        ["Agent 持久化记忆\n(对话事实 & 技能树)", "读写混合、持续增量追加/改写/重组；天–月级", "小 Markdown 文件（KB 级）、目录元数据遍历 + 正则/语义检索；高度动态", "瓶颈：检索 Token 开销、目录退化与小文件元数据 IOPS；适配：NVMe SSD + 语义文件系统", f"Filesystem Memory {C('fsmem2026')}、SMFS {C('smfs2026')}、ConStore/PipeANN {C('constore2026')}"],
        ["N-gram / Engram 表\n(条件记忆稀疏查表)", "纯只读（训练固化）；强 Zipf 偏斜；生命周期数月", "极细粒度按行随机读（512B–4KB）；仅依赖输入 Token ID 100% 确定性可预取", "瓶颈：单次读放大与随机 IOPS；适配：HBM/DRAM 缓存热行 + XL-FLASH(512B)/NVMe SSD 存长尾表", f"DeepSeek Engram {C('engram2026')}、Strata 运行时 {C('strata2026')}"],
    ]),  # Table 14
    callout(
        "第 14 节核心洞察（从“单一闪存优化”跃迁至“跨对象语义分层架构”）：",
        "联合刻画表 19 揭示了下一代 AI 基础设施的终极分层版图：模型权重与热 KV 留在 HBM 与封装内 HBF（FLINT / Hot–Cold Tiering）；多机共享 Prefix KV 由 CXL 2.0/3.x 内存池与近内存 CXL-PNM 以微秒级 load/store 承接（Beluga / Composable CXL）；海量长程会话冷 KV 通过 GPU 直驱与前瞻稀疏下沉至高耐久 NVMe SSD/XL-FLASH（Tutti / MiniMax-M4 MFlashKV / Gandalf）；而新兴的 Engram/N-gram 条件记忆表凭借“100% 确定性地址 + 强 Zipf 分布 + 512B/4KB 按行只读”特征，成为 Host DRAM 异步预取与超低时延细粒度 NAND（XL-FLASH Gen 3）的天然绝配。",
        bg="#e6f4ea",
        label_color="#137333",
        font_size=9.5,
    ),

    # ================= SECTION 12: Synthesis, Selection & Open Challenges =================
    h2("15. 面向系统架构师的选型框架、商用盘实案对比与开放挑战"),
    h3("15.1 三类典型场景的介质与协议栈匹配"),
    get(115),
    get(116),
    get(117),
    get(118),

    h3("15.2 典型商用盘实案对比：Kioxia XL-FLASH vs. 华为 HWE72P453T8L007N（3.84TB Gen5 TLC）"),
    p(
        f"为将前文的介质分类、4KB 时延拆解、长尾 SLA 与大模型写寿命框架落地到具体硬件选型，本节选取一块实机识别到的华为企业级 NVMe SSD——VID/SSVID = 0x19e5、型号 HWE72P453T8L007N、固件 1073、NVMe 2.0、容量 3.84 TB（约 3.49 TiB）、当前命名空间 512B LBA（支持 4KB LBA）、9 档电源状态（25W–9W）、警告/临界温度 83°C/85°C、Volatile Write Cache Not Present——与 Kioxia XL-FLASH（FL6 商业盘与 Gen 3 / GP2 路线）{C('xlflash3_2026', 'benchmarks2026')} 进行逐项对标。依据华为企业盘编码规则（对照前代 PCIe 4.0 ES3500P V6 型号 HWE62P44...）及官方规格核验，HWE72P453T8L007N 属于华为第 7 代 PCIe 5.0 × 4 / NVMe 2.0 读密集型 3D TLC 企业盘（对应华为 OceanDisk 300P PCIe 5.0 3.84 TB 1 DWPD 规格族：工作温限 0–83°C、顺序读/写 14,800/8,200 MB/s、4K 随机读/写 3,000K/350K IOPS、QD1 读/写 58/7 µs）{C('huawei2026')}。",
        space_below=6,
    ),
    p("表 20 从底层介质、接口协议、4KB 读写时延、长尾 SLA、寿命与成本六个维度系统对比两者的本质定位差异：", space_below=6),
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
    ], font_size=8.2),  # Table 15
    callout(
        "针对 HWE72P453T8L007N 实机 NVMe 参数的三项关键工程解读：",
        f"（1）“无易失写缓存（VWC Not Present）”并非没有写缓存——恰恰相反，该盘配备了企业级硬件掉电保护（PLP），板载 DRAM 写缓存在断电时可安全落盘，因此协议层声明为非易失（VWC = 0），主机无需频繁下发 NVMe Flush，这也是其 QD1 写时延低至 7 µs 的原因 {C('huawei2026')}；（2）512B LBA vs. 4KB LBA 务必重格式化——当前命名空间运行在 512B 逻辑块下，对 16KB 物理页 / 4KB 映射粒度的 3D TLC 盘极易在非对齐小写入时诱发控制器内部 RMW（读-改-写），生产上线前建议优先执行 nvme format 切换至 4KB LBA（而 XL-FLASH Gen 3 才在物理层专门优化了 512B 读取）；（3）9 档电源（25W–9W）与 83°C/85°C 温控——PCIe 5.0 满载功耗高，9 档电源用于精细化功耗封顶与动态降频，高密机箱需保证风道充足，避免逼近 83°C 警告线触发热节流破坏尾时延；同时 3.84TB 1 DWPD 定位读密集，结合第 12 节 Gandalf {C('gandalf2026')} / HiFC {C('hifc2026')} 的写寿命洞察，若需高频 KV Cache 卸载或严苛混合 P99.9，应搭配 XL-FLASH 热层（或至少选用 3 DWPD 混合型大容量版）。",
        bg="#e6f4ea",
        label_color="#137333",
        font_size=9.5,
    ),

    h3("15.3 2027 年关键跟踪节点与开放挑战（Open Challenges）"),
    get(119),
    bullet_item(
        "挑战一 — 细粒度与成本的长期博弈：",
        "如何通过 CBA 混合键合与规模效应将 SLC 型 SCM 介质成本稳定压至 TLC 的 2.5–3× 以内，决定其能否从利基缓存扩张为 AI 推理标配内存扩展层。",
    ),
    bullet_item(
        "挑战二 — 跨层确定性 SLA 与多级池化协议的生态统一：",
        "NVMe FDP、PLM、Read Recovery Level、CXL 3.x 全局一致性与 GPU 直驱队列（gio_uring / UDMA）虽各自成熟，但上层大模型引擎（vLLM / SGLang / Strata）仍缺乏统一的跨介质自适应编排层。",
    ),
    bullet_item(
        "挑战三 — 短保持期（Relaxed Retention）与跨对象语义分级契约标准化：",
        "在 KV Cache、Engram 静态查表与 Agent 文件系统记忆共存的异构集群中，若能通过 NVMe/CXL 协议显式传递对象语义（只读查表 vs. 短寿可重算 KV vs. 持久化文档），可在不换介质的前提下大幅压低编程应力、Read Retry 尾时延与读干扰开销。",
        space_below=8,
    ),

    # ==========================================================================
    # Chapter 13 (NEW STANDALONE BEGINNER TUTORIAL): QLC / TLC / SLC / XL-FLASH
    # Latency Reduction & Access Granularity Refinement (Theory + Design + Refs)
    # ==========================================================================
    h2("16. 入门专题：QLC、TLC、SLC 与 XL-FLASH 降低时延与细化访存颗粒度的理论基础与技术设计分析"),
    p(
        "本章专为刚接触闪存芯片物理与 SSD 底层架构的工程师及初学者设计，系统承接前文第 2–5 节的介质参数/物理机理（含 XL-FLASH 与 Z-NAND）与第 10–14 节的大模型细粒度/低时延诉求，从晶体管电荷物理、阵列 RC 电路与纠错编码（ECC）的理论原点出发，逐层拆解两大核心命题：（1）闪存为什么天生“读得不如 DRAM 快”且“一次必须读一大块”？（2）针对 QLC、TLC、SLC 与 XL-FLASH 四类主流介质，下一代如何因地制宜推进“降时延”与“细化访存颗粒度”的技术改造？"
    ),
    callout(
        "初学者阅读导引（先记住一个核心类比）：",
        "可以把一颗 NAND 闪存单元（Cell）想象成一只“装电子的微型水杯”，水杯里电子越多，晶体管导通所需的阈值电压（Vth）就越高。读数据本质上是“拿不同刻度的标尺去量水位”；而同一行成千上万只水杯被同一根水平金属管（字线 Wordline）串联在一起——传统阵列一开闸就得同时量完一整行 16 KB 的全部水杯，这正是高读时延与粗访存颗粒度的物理根源。",
        bg="#e0f2f1",
        label_color="#00695c",
    ),

    h3("16.1 物理理论基础：电荷水位、RC 延迟平方律与“三层颗粒度锁死”机理"),
    bullet_item(
        "理论一 — 每单元比特数决定“量水位次数（N_ref）”与噪声余量：",
        f"单个存储单元存储的比特越多，单比特成本越低，但读取越慢且抗干扰能力越弱 {C('cai2017ieee')}：（a）SLC 与 XL-FLASH（1 bit/cell）仅有“空杯 1 / 满杯 0”2 档水位，只需 1 个参考电压 Vref 比对 1 次即可出结果，水位间隔宽达数伏特；（b）TLC（3 bit/cell）需区分 2³ = 8 档水位，设置 7 个参考电压门槛（通过 1-3-3 或 2-3-2 格雷码分页感测，不同页需比对 1–3 次），典型裸读 tR 升至 45–65 µs；（c）QLC（4 bit/cell）需区分 2⁴ = 16 档水位，设置高达 15 个电压门槛（平均每页比对 3–4 次），相邻水位安全窗口被压窄至百毫伏级，稍受电荷泄漏或读干扰影响即触发多轮重读（Read Retry），tR 达到 100–160 µs {C('cai2017ieee', 'readretry2021', 'readdisturb2026')}。",
    ),
    bullet_item(
        "理论二 — 读时延四段公式与分布式 RC 平方律：",
        f"一次完整的裸介质读操作 tR 由四个串行物理阶段构成：tR = t_WL斜坡 + t_BL预充 + N_ref × t_感测 + t_泄放传输 {C('kouchi2020', 'tagami2023cba')}。其中字线建立（含数百层非选字线充电）与位线预充严格受制于分布式 RC 延迟定律：τ ∝ R_wire × C_wire ∝ L²（L 为导线长度）。随着 3D NAND 堆叠突破 300 层，Kioxia 在 ISSCC '25 实证指出非选字线（Unselected WL）充电已成为推高读时延与读能耗的主导因素 {C('tagami2023cba')}。这也从物理上解释了为何同样是 1-bit 读取，借用 TLC 长位线阵列的伪 SLC（pSLC）读时延卡在 15–25 µs，而截短位线的 Kioxia 第一至三代 XL-FLASH 可压低至 3–4 µs {C('kouchi2020', 'xlflash3_2026')}。",
    ),
    bullet_item(
        "理论三 — 写/擦物理不对称为何引爆混合长尾：",
        f"写入不能一次性高压灌满电子（易过冲越界），必须采用“增量步进脉冲编程（ISPP）”逐级施加脉冲并验证水位，导致 TLC 页编程 tPROG 达 600–900 µs、QLC 超 2–3 ms；擦除则必须对整个物理块（Block，16–64 MB）统一加高压，耗时 tBERS 达 3–10 ms {C('cai2017ieee')}。当长耗时写/擦操作在 Die 内不可打断时，后续到达的微秒级读请求被迫阻塞排队，直接制造毫秒级尾延 {C('suspend2012')}。",
    ),
    bullet_item(
        "理论四 — 访存颗粒度为何被死锁在 16 KB 物理页与 4 KB 最小读？",
        f"初学者常见疑问：为何主机只需从 Engram 表或 Agent 文件读取 512B，SSD 却搬运 4–16 KB？这由三层刚性锁共同造成：（1）阵列锁（16 KB 物理页）：一条字线横穿约 131,072 个单元（16 KB 数据 + ECC 校验位），字线一加压整行同步导通，整排感测放大器全开；（2）纠错锁（2–4 KB ECC 码字）：TLC/QLC 原生误码率较高，强 LDPC 纠错通常以 2–4 KB 为码字单位，少读字节便无法译码 {C('ldpcssd2013')}；（3）协议与写放大锁：传统 NVMe 面向 4 KB 块优化，且 Kang 等人在 IEEE TC 实证指出 16 KB 物理页下子页写占比最高可达 61%，极易诱发额外读改写（RMW）与片内碎片 {C('subpage2018')}。",
    ),

    h3("16.2 降低读/写时延的四大通用底层技术设计机制"),
    bullet_item(
        "降延机制 1 — 阵列切片、超短位线与双边字线驱动（按 L² 削减 RC 延迟）：",
        f"将贯通整颗 Die 的长字线/位线切分为短子段，并在字线左右两端部署双边协同驱动器（Dual-Side WL Driver），等效将信号传播距离 L 减半，依据 τ ∝ L² 可把字线 RC 建立时间砍掉约 75%；结合非选字线电位摆幅压缩技术（Kioxia ISSCC '25 实证降低 tR 约 4 µs / 10% 并提升读能效 29%），直接压缩物理感测前导耗时 {C('kouchi2020', 'tagami2023cba')}。",
    ),
    bullet_item(
        "降延机制 2 — CBA 混合键合与 16–96 Plane 高并发架构：",
        f"通过 CBA（CMOS directly Bonded to Array）晶圆键合将译码器、页缓冲器与高压泵等外围逻辑全部移至存储阵列正下方，解除外围面积瓶颈，使单 Die 独立 Plane 数量从传统 4 个跃升至 16–96 个 {C('tagami2023cba', 'flashaccel2026')}，同步缩短单 Plane 走线（降单次 tR）与放大多请求并发度（降排队时延）。",
    ),
    bullet_item(
        "降延机制 3 — 快页分级映射与亚微秒硬件 P/E 挂起恢复：",
        f"利用 TLC/QLC 格雷码分页特性（如 Lower Page 仅需 1 次 Vref 比对），固件可将热元数据/热索引优先映射至快页；同时在 Die 与控制器状态机落地细粒度编程/擦除挂起恢复（P/E Suspend/Resume，USENIX FAST '12 奠基机制可将平均读时延降 50%–75% 且写开销 < 4%），演进至下一代 ≤ 5–10 µs 级原子挂起彻底消除写/擦阻塞读长尾 {C('suspend2012', 'cola2026')}。",
    ),
    bullet_item(
        "降延机制 4 — 弹性保持期短脉冲编程与 AI 位级非对称 ECC：",
        f"Liu 等人（USENIX FAST '12）率先证明，面向仅留存数小时至数天的瞬态数据放宽保持期（Retention Relaxation），增大 ISPP 步进脉冲可获得 1.8×–5.7× 写响应提速 {C('retrelax2012')}，高度契合大模型活跃 KV Cache；在读路径则结合动态读电压校准（ReMAR/ReNAC，ACM SIGMETRICS '18）减少 Read Retry {C('luo2018early', 'readretry2021')}，并针对 AI 张量低位尾数（LSB）引入非对称容错机制旁路耗时数百微秒的软判决重读 {C('nvllm2026', 'eccdnn2026')}。",
    ),

    h3("16.3 细化访存颗粒度（16 KB → 512B–2KB）的四大核心设计机制"),
    bullet_item(
        "细粒度机制 1 — 分段字线局部开关与选择性子页感测（Selective Sub-Page Sensing）：",
        "利用局部传输门开关将 16 KB 物理字线切分为 4–16 个独立子段（1 KB–4 KB），并对下方感测放大器分组供电。读取 512B/1KB 小数据时仅闭合目标子段开关与对应位线预充，其余 85%–93% 子阵列休眠，同时达成“有效读取粒度细化 4×–16×”与“单次读动态功耗下降 50%–75%”。",
    ),
    bullet_item(
        "细粒度机制 2 — 短码字与两级分层 ECC（Hierarchical Short-Codeword ECC）：",
        f"打破 4 KB 大码字限制 {C('ldpcssd2013')}：（a）在原始误码率极低的 SLC/XL-FLASH 上直接采用 512B–1KB 轻量 BCH 或极短块长 LDPC，实现“读 512B 即独立纠错”；（b）在误码率较高的 TLC/QLC 上设计“两级分层 LDPC”——常态下每个 2 KB 子块用独立硬判决码字即时返回，仅在寿命末期硬判决失败的极低概率事件下，才读取整页执行联合软判决兜底。",
    ),
    bullet_item(
        "细粒度机制 3 — 读写颗粒度物理与系统解耦（Write-Coalesced, Read-Fine-Grained）：",
        f"结合 Subpage-Aware SSD 思想与现代 FDP/PLP 写日志 {C('subpage2018', 'fdp2026')}：写路径在掉电保护非易失缓冲（MRAM/SLC）中聚合凑齐 16 KB–256 KB 大块顺序落盘（消除子页 RMW 并将 WAF 压至 ≤ 1.1×）；读路径则完全脱离大页束缚，原生按 512B–2KB 子页精准抽读。",
    ),
    bullet_item(
        "细粒度机制 4 — 64B 缓存行底座与 NVMe Row-Read 变长行读协议：",
        f"面向 DeepSeek Engram 稀疏查表、Strata SSD 按行读取与 AgentFS/SMFS 小文件检索 {C('engram2026', 'strata2026', 'fsmem2026', 'smfs2026')}，在 CBA 底座或控制器内嵌 64B–2KB SRAM 行缓存（支持 CXL.mem 64B 缓存行直访），并在 NVMe 协议层扩展变长行读与片上多哈希聚包命令（Scatter-Gather Row-Read），将数十路 512B 随机小读合并为一次高效总线事务。",
    ),

    h3("16.4 QLC、TLC、SLC 与 XL-FLASH 差异化改进路线全景拆解"),
    p(
        "四类介质的比特密度、噪声余量与成本定位差异悬殊，必须采取差异化而非一刀切的技术改造。图 13 面向初学者直观串联了电荷水位、RC 时延公式、分段子页感测原理与四类介质的演进阶梯，表 21 系统对比四类介质的物理边界、核心设计手段与 2030 年量化目标："
    ),
    p("图 13 面向初学者直观图解闪存读时延（Vth 水位比对 + RC 延迟公式）与细粒度感测原理，并给出 QLC → TLC → SLC → XL-FLASH 四级介质的差异化改造阶梯。", font_size=9.3, italic=True, text_color="#5f6368", space_above=4, space_below=6),

    bullet_item(
        "① QLC（4-bit/cell）— 守住 PB 级极致密度，以“快页分级 + 分层子块 ECC + 近存过滤”间接降延细粒度：",
        f"16 档极窄水位决定了 QLC 无法强行追求微秒级裸 tR。最优路径为：（a）降延侧采用快页分级映射（热索引进 Lower 快页）+ 动态读电压漂移校准（ReMAR/ReNAC）减少 Retry {C('luo2018early', 'readretry2021')} + 硬件 P/E 挂起 + 大容量 pSLC 写吸收，将裸 tR 由 100–160 µs 压至 65–90 µs、混载 P99.9 降至 250–400 µs；（b）细粒度侧采用 2–4 KB 分层子块硬判决 ECC + 通道级近存 Top-K 过滤（InstAttention 思路 {C('instinfer2025')}），不损密度即可将系统级有效 RAF 从 16× 降至 2×–4×。",
    ),
    bullet_item(
        "② TLC（3-bit/cell）— AI 确定性主力盘，主攻“100–200 µs 混载 SLA + 2 KB 子页感测”：",
        f"作为数据中心绝对主力，TLC 需在成本与确定性间取得最优平衡：（a）降延侧依托 CBA 16–32 Plane 缩短字线、双边驱动与非选 WL 降摆幅技术 {C('tagami2023cba')}，将裸 tR 由 45–65 µs 压至 25–35 µs；叠加弹性短保持期写区 {C('retrelax2012')}、标配 PLP 非易失写日志（补齐如华为 HWE72P453T8L007N 等无易失写缓存盘同步小写入短板 {C('huawei2026')}）与亚微秒 P/E 挂起，将 70/30 混载 P99.9 锁入 100–200 µs；（b）细粒度侧部署 2 KB 分段位线局部感测 + 2 KB 独立硬判决 LDPC 子码字，淘汰 512B 读改写税，压低 RAF ≤ 1.5×。",
    ),
    bullet_item(
        "③ 标准 SLC（1-bit/cell）— 摆脱 pSLC 寄生负担，构建“6–10 µs + 1 KB 子页”高并发基底：",
        f"当前大量商用“SLC 盘”实为 TLC 阵列跑 1-bit 的伪 SLC（pSLC），虽降至 1 次 Vref 比对，却仍背负 TLC 长位线的高 RC 电容（tR 15–25 µs）。下一代应转向独立中等短位线 SLC 阵列 + 16–32 Plane + 低 Vpass 抗 10⁹ 热读偏压 {C('ctdisturb2025')}，把裸 tR 压至 6–10 µs；并凭借极低原生误码率匹配 1 KB 短码 BCH/LDPC 与 1 KB 子页局部感测，成为 HBF 3D 堆叠 {C('flint2026', 'flashaccel2026')} 与企业盘 PLP 写日志池的最佳基底。",
    ),
    bullet_item(
        "④ XL-FLASH（专用超低时延 SLC）— 冲击 1.5–2.0 µs 物理极限与 512B 缓存行级直读：",
        f"Kioxia 第三代 XL-FLASH 已借短位线、16 Plane 与 4 KB 小页达成 3 µs 读时延 {C('kouchi2020', 'xlflash3_2026')}。下一代突破焦点转向字线斜坡建立、感测判决与 ECC 译码耗时：通过 CBA 下置更密子区块双边驱动 + 超短位线 + 32–64 Plane + 单周期硬件短码译码，将裸 tR 推向 1.5–2.0 µs；颗粒度进一步切分为 512B–1KB 原生 Sub-Page 局部感测并与 512B 极短码 ECC 一一对应，结合 CXL.mem 64B 缓存与片上多哈希聚包，达成热命中 ≤ 180–250 ns、未命中混载 P99.9 ≤ 20–35 µs 与小粒度 RAF ≈ 1.0–1.2× 的准内存体验 {C('beluga2026', 'engram2026')}。",
    ),

    p("表 21：QLC、TLC、SLC 与 XL-FLASH 降低时延与细化访存颗粒度的理论约束、设计方案与 2030 目标全景对比", font_size=10.0, bold=True, text_color="#065A82", space_above=6, space_below=3),
    std_table([
        ["介质类型", "核心物理约束（初学者速览）", "降时延核心技术设计", "细化访存颗粒度设计", "2026 基准 → 2030 演进目标", "面积/成本代价与最优定位"],
        ["QLC\n(4-bit/cell)", "16 档水位、最多 15 次 Vref；间隔极窄易 Retry；强依赖长码 LDPC", "快页分级放置热索引；动态读电压校准（ReMAR）防 Retry；硬件 P/E 挂起 + pSLC 写吸收", "2–4 KB 分层子块硬判决 ECC + 全页软判决兜底；通道近存 Top-K 过滤等效降 RAF", "tR: 100–160µs → 65–90µs\n混载 P99.9: 250–400µs\n有效粒度: 16KB → 2–4KB", "代价极低（<5% 面积增）；PB 级冷语料、冷 Prefix 归档、Checkpoint"],
        ["TLC\n(3-bit/cell)", "8 档水位（1-3-3 映射）；tPROG 长（600–900µs）；混写易爆 GC 长尾", "CBA 16–32 Plane 双边驱动与非选 WL 降摆幅；弹性短保持期降 tPROG 35%；PLP 日志 + 挂起", "2 KB 分段位线局部感测 + 2 KB 独立硬判决 LDPC 子码字；写侧 GroupWrite 解耦", "tR: 45–65µs → 25–35µs\n混载 P99.9 ≤ 100–200µs\n有效粒度: 4KB → 2KB（RAF≤1.5×）", "代价适中（~8–12% 面积增）；AI-Capacity 确定性主力盘"],
        ["标准 SLC\n(1-bit/cell)", "仅 2 档水位 1 次 Vref；但传统 pSLC 借用 TLC 长位线，RC 电容高", "独立短位线 SLC 阵列（摆脱 pSLC）；16–32 Plane；10⁹ 抗读干扰偏压；读绝对抢占", "利用低误码率原生配 1 KB 短码 BCH/LDPC + 1 KB 子页局部感测（省电 60%+）", "tR: 15–25µs → 6–10µs\n混载 P99.9 ≤ 50–80µs\n有效粒度: 4KB → 1KB 子页", "成本约为 TLC 3–4×；HBF 3D 堆叠基底、企业盘 PLP 写日志池"],
        ["XL-FLASH\n(超低延 SLC)", "Gen3 已达 3 µs；剩余瓶颈为字线斜坡建立、感测判决与 ECC 译码时间", "超短子区块位线 + CBA 32–64 Plane 双边驱动 + 单周期硬件短码译码 + CXL 64B 缓存", "512B–1KB 原生 Sub-Page 局部感测 + 512B 极短码 ECC 一一对应 + 片上哈希行聚包", "tR: 3–5µs → 1.5–2.0µs\n混载 P99.9 ≤ 20–35µs\n有效粒度: 4KB → 512B（RAF≤1.2×）", "成本约为 TLC 5–8×（仍远低于 DRAM）；AI-SCM、活跃 KV、Engram 热表"],
    ], font_size=7.6),
]

# ==============================================================================
# Build Section 14 (Auto-ordered References) & Appendix A (Paper Index by Object)
# ==============================================================================
# Sanity check: ensure EVERY key in REF_DB has been cited in body_ops!
uncited_keys = [k for k in REF_DB if k not in CITE_NUM]
assert not uncited_keys, f"Orphan uncited references found in REF_DB: {uncited_keys}"

total_refs = len(CITE_ORDER)

# Replace roadmap placeholder with exact verified counts
roadmap_op = callout(
    "综述阅读导览（Structure）：",
    f"第 1 节回顾 2008–2027 历史演进与核心矛盾（图 1–2，表 1）；第 2 节建立介质分类体系与四维工程指标（表 2–3）；第 3 节先通过科普图解厘清 NAND 的 Cell/Wordline/Page/Block 物理层级与读、写（ISPP）、擦除全过程，再从第一性原理推导读放大、写放大、时延抖动、寿命耗竭及小数据稀疏读取五大工程难点（图 3–5，表 4–5）；第 4 节深入芯片物理层拆解 Kioxia XL-FLASH 3 µs 降延机理，并横向剖析各介质单次 4KB 请求的基础时延组成与特长（图 6–7，表 6–7）；第 5 节专章深度剖析三星 Z-NAND——涵盖 SZ985/983 ZET 超通道微架构与实证短板、2025–2026 AI 双轨复兴（GIDS 与 3D TSV 堆叠 zNAND-O），并与 XL-FLASH / Optane 终极横评（图 8，表 8–9）；第 6 节承前启后解剖通用（非 AI-Native）SSD 盘体硬件与 FTL 架构，以核心事务为主线复盘 1995–2024 四大演进阶段与里程碑研究节点（图 9，表 10）；第 7 节横评全球五大原厂路线图（表 11）；第 8 节聚焦商业 SSD 长尾时延行业水位与 P99.9 ≤ 100–200 µs 全栈攻关（图 10，表 12–13）；第 9 节量化 2026 年底成本与 DDR4/DDR5/HBM 层级 TCO（图 11，表 14）；第 10–13 节分四章系统深挖大模型（LLM）下沉至 NAND 闪存的四维学术论文——长尾/Prefix/冷 KV（图 12，表 15）、权重卸载/带宽与 HBF（表 16）、写寿命与热冷分层（表 17）、可靠性/读干扰与容错（表 18）；第 14 节拓展至跨介质与跨对象前沿——CXL 内存池化/PNM、Agent 文件系统记忆与 DeepSeek Engram / Strata 稀疏查表（表 19）；第 15 节给出选型指南、华为 PCIe 5.0 商用盘实案对比（表 20）与开放挑战；第 16 节面向初学者从电荷水位、RC 公式与 ECC 原理剖析 QLC/TLC/SLC/XL-FLASH 降延与细粒度设计（图 13，表 21）；第 17 节汇总全文精确对齐的 {total_refs} 篇参考文献；附录 A（表 A-1）按存储对象与架构维度提供全景论文速查索引。",
    bg="#e8f0fe",
    label_color="#1a73e8",
    font_size=9.4,
)
body_ops = [roadmap_op if x == "__ROADMAP_PLACEHOLDER__" else x for x in body_ops]

refs_ops = [
    h2(f"17. 参考文献与公开资料来源（References，共 {total_refs} 篇，与正文 1:1 对齐）"),
    p("以下按正文首次出现顺序严格编号，汇总本综述引用的全部学术论文、原厂公开披露、第三方实测基准与开源运行时：", font_size=9.4, space_below=4, text_color="#5f6368"),
]
for idx, key in enumerate(CITE_ORDER, start=1):
    refs_ops.append(ref_item(f"[{idx}]", REF_DB[key]))

# Appendix A: Comprehensive Paper Catalog Indexed by Storage Object Type
appendix_rows = [
    ["存储对象类别", "论文 / 系统（年份·出处）", "目标存储/介质层", "核心机制 / 算法 / 公式要点", "正文章节与文献"],
    # 1. Model Weights (Dense / FFN / MoE)
    ["模型权重\n(Dense/FFN/MoE)", "ZeRO-Inference\n(Microsoft · SC '22)", "GPU + Host DRAM + NVMe SSD", "逐层权重流式驻留 DRAM/NVMe，大 Batch 摊薄带宽；单 A6000 跑通 530B（25× 扩容）", f"11.2.1 {C('zeroinfer2022')}"],
    ["模型权重\n(Dense/FFN/MoE)", "FlexGen\n(Berkeley/Stanford · ICML '23)", "GPU + Host DRAM + NVMe SSD", "9 变量线性规划（LP）三层放置求解 + Zig-Zag 块调度复用权重 + 4-bit 量化", f"11.2.1 {C('flexgen2023')}"],
    ["模型权重\n(Dense/FFN/MoE)", "LLM in a Flash\n(Apple · ACL '24)", "端侧 DRAM + NVMe SSD", "低秩神经元激活预测（r=128/1024）+ 滑窗复用 + 行列捆绑 2× 连续读块", f"11.2.2 {C('llmflash2024')}"],
    ["模型权重\n(Dense/FFN/MoE)", "PowerInfer-2\n(SJTU IPADS · SOSP '24)", "手机 LPDDR + UFS 4.0", "Z3 异构规划 + 5 级神经元簇流水线 + INT4 4KB+4KB 两步读；手机 47B 达 11.68 tok/s", f"11.2.3 {C('powerinfer2_2024')}"],
    ["模型权重\n(Dense/FFN/MoE)", "Cambricon-LLM / Smart-Infinity\n(MICRO '24 / HPCA '24)", "3D NAND Chiplet / SmartSSD CSD", "两步硬件分块 + 片上 ECC（70B 端侧 3.44 tok/s）；盘内 P2P Adam 更新与稀疏梯度压缩", f"11.2.5 {C('cambricon2024', 'smartinf2024')}"],
    ["模型权重\n(Dense/FFN/MoE)", "FLINT\n(Huawei/ETH · arXiv '26)", "封装内 HBM + SLC HBF", "硬件 Burst-Buffer 复用片内锁存 + N+1 幽灵 Plane 轮转刷新 + 1.8 MB 只读 FTL（超 H³ 6.2×）", f"11.2.6 {C('flint2026')}"],
    ["模型权重\n(Dense/FFN/MoE)", "HBM-HBF-Centric Pooling\n(KAIST · IEEE CAL '26)", "封装内 HBM + CBD + HBF", "定制基片（CBD）硬件承接确定性逐层预取与缓冲写回（BWB），极端压力提速 87.4×", f"11.2.6 {C('hbmhbfpool2026')}"],
    ["模型权重\n(Dense/FFN/MoE)", "FlashAccel\n(ICT CAS · arXiv '26)", "封装内 96-Plane SLC HBF", "2×BW×tR 双缓冲 SRAM 预取 + NandMmap + GroupArrange 破 52% Plane 倾斜（吞吐 2.54×）", f"11.2.7 {C('flashaccel2026')}"],
    # 2. KV Cache & CXL Pooling / PNM
    ["KV Cache\n(CXL 池化 / PNM)", "Beluga\n(Alibaba Cloud · SIGMOD '26)", "商用 CXL 2.0 交换机 8TB 内存池", "O1–O9 软件一致性（ntstore/UC/关 DDIO/定制 Copy 核）+ 2MB 交错；TTFT −89.6%、7.35× vs RDMA", f"14.1.1 {C('beluga2026')}"],
    ["KV Cache\n(CXL 池化 / PNM)", "CXL-PNM\n(Hanyang/Samsung · arXiv '25)", "LPDDR5X CXL-PNM (512G/1.1TB/s)", "7 nm 可重构 VPU 近内存页选与 Attention + TP→DP 免归约 + PnG-KV 稳态令牌（1M 提速 21.9×）", f"14.1.2 {C('cxlpnm2025')}"],
    ["KV Cache\n(CXL 池化 / PNM)", "LLM KV Storage Using CXL\n(Samsung · IEEE Computer '26)", "CMM-D / CMM-H(NAND) / B / MP", "统一 vLLM+LMCache NUMA 栈横评四类 CXL 硬件；122K 上下文 CMM-D/B/MP 提速 9×、CMM-H 2×", f"14.1.3 {C('cxlkvstore2026')}"],
    ["KV Cache\n(CXL 池化 / PNM)", "Composable CXL & Adaptive CXL\n(arXiv '26 / INFOCOM '26)", "K8s DRA 可组合 CXL 刀片池", "DRA+DAX 跨机注入 + 区内原子位图目录免外部元数据（TTFT 降 5.5–36.6×）；云端自适应调度", f"14.1.3 {C('composablecxl2026', 'adaptivecxl2026')}"],
    ["KV Cache\n(无损压缩/云 I/O)", "LoomKV & AITurbo\n(arXiv '26 / FAST '26)", "GPU HBM + DRAM + NVMe SSD", "BF16 高字节两级 3-bit 无损编码（压至 70.9%，1,182 GB/s 解压）；云端分组 I/O API", f"11.2.7 {C('loomkv2026')}"],
    # 3. Prefix Cache / Shared KV
    ["Prefix Cache\n/ 共享 KV", "Evaluating CXL Pooling\n(IEEE HiPCW '25)", "HBM + CXL 3.1 vs 800GbE DDR", "解析吞吐模型 K_work = αBL 对比 1.11 µs CXL 与 5 µs 远程 DDR，100K+ 维持近基线吞吐", f"14.1.3 {C('evalcxl2025')}"],
    ["Prefix Cache\n/ 共享 KV", "SolidAttention\n(SJTU IPADS · FAST '26)", "消费级 GPU + NVMe SSD", "预拼接 W_KV 输出交错 [K_t, V_t]（粒度翻倍零损）+ 跨步预取 + DAG 调度（128K 提速 3.1×）", f"10.2.1 {C('solidattn2026')}"],
    ["Prefix Cache\n/ 共享 KV", "MiniMax-M4 (MSA2 + MFlashKV)\n(MiniMax · arXiv Dec '26)", "GPU / Ascend 950DT + NVMe 池", "共享 KV MQA（降 4×）+ 提前 2 层前瞻索引 + 开源直驱引擎（47.6K tok/s，省 99.4% 成本）", f"10.2.4 {C('minimaxm4_2026')}"],
    ["Prefix Cache\n/ 共享 KV", "Mooncake\n(Moonshot/Tsinghua · FAST '25)", "集群 DRAM + NVMe SSD + RDMA", "KVCache 中心 PD 分离 + 逐层流式落盘 + 系统级预测早期拒绝（t_d），容量 +59%–498%", f"10.2.5 {C('mooncake2025')}"],
    # 4. Cold KV / Attention State
    ["冷 KV / Attention\n状态与写磨损", "Tutti\n(XMU/SJTU/HKUST · arXiv '26)", "GPU HBM + NVMe SSD（无 CPU 控盘）", "Tensor-Stripe 对象池 + NVMe SGL（15 MB）+ gio_uring + Slack 读写解耦（TTFT −78.3%）", f"10.2.2 {C('tutti2026')}"],
    ["冷 KV / Attention\n状态与写磨损", "Janus\n(SJTU/Infrawaves · arXiv '26)", "8×H200 + 8×PCIe 5.0 NVMe SSD", "免训练前瞻预测（d=2/4, Recall>96%）+ 无同步 Top-(k/N) + 512 MB/s 写限流（关键 I/O <6.5%）", f"10.2.3 {C('janus2026')}"],
    ["冷 KV / Attention\n状态与写磨损", "InstInfer / InstAttention\n(PKU/Huawei/HUST · HPCA '25)", "GPU + FPGA 计算存储盘 CSD", "SparF 双步稀疏 Attention + 双索引 KV-FTL + P2PDMA；PCIe 搬运降 94%，吞吐 11.1×", f"11.2.4 {C('instinfer2025')}"],
    ["冷 KV / Attention\n状态与写磨损", "Hot–Cold Tiering (HBM+HBF)\n(KAIST · IEEE CAL '26)", "B200 HBM(热) + 3 TiB SLC HBF(冷)", "Write-on-Evict 每块至多写 HBF 一次；会话扩 24×（3,900），恢复 +0.084 ms，省 7.6 kW/节点", f"12.2.2 {C('hotcold2026')}"],
    ["冷 KV / Attention\n状态与写磨损", "Gandalf (Flash Shall Not Die!)\n(UChicago/Samsung · arXiv '26)", "DRAM + 1 DWPD NVMe SSD", "混合注意力线性/全态语义分流 + 在线门控 h_d / move_cost > α + 惰性最小堆（延寿 7.3×）", f"12.2.1 {C('gandalf2026')}"],
    ["冷 KV / Attention\n状态与写磨损", "HiFC / KiF / KVNAND / Dict-KV\n(NeurIPS / CAL / arXiv '25–'26)", "pSLC 分区 / 3D NAND 存内计算", "GDS 隔离 200 GiB pSLC（TCO 降 4.5×）；过完备稀疏字典（M=32768）将动态 KV 流量降 15×", f"12.2.3–4 {C('hifc2026', 'kif2026', 'kvnand2025', 'dictkv2026')}"],
    # 5. Agent Memory & RAG
    ["Agent 持久化记忆\n与磁盘 RAG", "Filesystem-Based Memory\n(UIUC/UCSD/Adobe · arXiv '26)", "SSD 文件系统（Markdown 目录树）", "管理/检索/执行三角色闭环 + 5 项树契约；有序目录降检索费 ~50%，揭示组织退化与工具杠杆", f"14.2.1 {C('fsmem2026')}"],
    ["Agent 持久化记忆\n与磁盘 RAG", "SMFS\n(Supermemory · May '26)", "虚拟语义文件系统（xAFS）", "语义图谱挂载为标准文件视图按需物化，Claude Code 累计 Token 降 3×、单题成本降 64%", f"14.2.2 {C('smfs2026')}"],
    ["Agent 持久化记忆\n与磁盘 RAG", "PipeANN / OdinANN / ConStore\n(OSDI '25–'26 / arXiv '26)", "NVMe SSD 磁盘向量图 + 正文段", "束搜索流水线 + 候选队列稳定度内联预取 SICP + 8B/文档共检索分段 RPAG（时延降 25–48%）", f"10.2.6 {C('constore2026')}"],
    # 6. Cross-Object & Engram / N-gram Lookup
    ["跨对象联合\n/ Engram 稀疏表", "Engram (Conditional Memory)\n(DeepSeek-AI/PKU · arXiv '26)", "GPU HBM + Host DRAM (+SSD 缓存)", "词表压缩 + 多头哈希 + RMSNorm 门控 + U 型 MoE 分配律；确定性 PCIe 预取 100B 表开销 <3%", f"14.3.1 {C('engram2026')}"],
    ["跨对象联合\n/ Engram 稀疏表", "Strata 开源运行时\n(GitHub Niko1221 · 2026)", "12GB GPU + 64GB RAM + NVMe SSD", "VRAM 驻热专家/KV + DRAM 跑冷专家原位 CPU 算 + SSD 按行读 28.8 GB N-gram 表（29–94 tok/s）", f"14.3.2 {C('strata2026')}"],
    # 7. Reliability, Read Disturb, Media Physics & Granularity Foundations
    ["可靠性 / 读干扰\n/ 介质基础", "Read Disturb Study & NVLLM\n(POMACS '26 / arXiv '26)", "15 款商用 Gen4 SSD / W2W 3D NAND", "实证顺序读干扰掉速 22–84% 与 516 GB 隐式写；NVLLM OoO-ECDP 仅 2.7% 面积实现零损纠错", f"13.2.1–2 {C('readdisturb2026', 'nvllm2026')}"],
    ["可靠性 / 读干扰\n/ 介质基础", "NVMe FDP & 长尾全栈基础\n(FAST/SOSP/ASPLOS/DAC)", "商用 PM9D3a FDP / XL-FLASH / 云盘", "RUH 隔离（13 行改动 WAF→1.0、P99.99 −77%）；P/E Suspend、IODA、TinyTailFlash、RISTRETTO", f"8.3, 12.2.5 {C('fdp2026', 'aliyun2026', 'ioda2021', 'readretry2021')}"],
    ["介质物理与细粒度\n入门奠基文献", "NAND 物理/CBA/LDPC/子页奠基\n(Proc.IEEE/IEDM/ISSCC/FAST/TC)", "QLC / TLC / SLC / XL-FLASH 阵列", "Vth 分布与纠错综述、CBA 与非选 WL 降摆幅（ISSCC '25）、保持期放宽（1.8–5.7×）、LDPC 渐进感测、子页写解耦", f"3.1–4, 16.1–4 {C('cai2017ieee', 'tagami2023cba', 'retrelax2012', 'luo2018early', 'ldpcssd2013', 'subpage2018')}"],
    ["超低时延 SCM 介质\n三星 Z-NAND 专题", "Faster than Flash / FlashShare / Z-NAND-O\n(OSDI '18 / arXiv '19 / FMS '25–'26)", "48L SLC SZ985 / GIDS / 4-8L TSV zNAND-O", "2–4 KB 小页 + Super-Channel 并发（轮询 9.6 µs、QD=8 满带）；2025 GIDS 15×/省电 80%；2026 zNAND-O 经 UCIe 7× 带宽、Kimi K2-1T 降本 75%", f"5.1–4 {C('koh2019ull', 'znand_revival2025', 'znando2026')}"],
    # 8. Classic Non-AI General-Purpose SSD Architecture & Evolution Milestones (Ch 6)
    ["通用 SSD 架构\n与 FTL/并行奠基", "FAST / Agrawal / DFTL / 四级并行\n(TECS/ATC/ASPLOS/HPCA/ICS)", "2D/3D 企业级 SSD FTL 与后端阵列", "混合全相联日志 FTL、SSD 设计权衡框架、按需页级映射缓存、Channel>Chip>Die>Plane 四级并行优先级定理", f"6.1–2 {C('lee2007fast', 'agrawal2008', 'dftl2009', 'chen2009_2011', 'hu2011parallel')}"],
    ["通用 SSD 协议与\n软件栈去税化", "Multi-Stream / F2FS / WiscKey / ZNS\n(HotStorage/FAST/ATC '14–'21)", "通用企业级 SSD + OS/KV 软件栈", "多流冷热隔离（FDP 先驱）、闪存原生多头日志文件系统、LSM 键值分离降 WAF、Open-Channel 与 NVMe ZNS 去块接口税", f"6.2–3 {C('multistream2014', 'f2fs2015', 'wisckey2016', 'lightnvm2017', 'zns2021')}"],
]

appendix_ops = [
    h2("附录 A：大模型存储与闪存介质核心论文全景索引（按存储对象分类）"),
    p(
        "为便于系统架构师与研究人员按具体存储对象快速查阅，表 A-1 将本综述第 3 节、第 5–6 节、第 8 节、第 10–14 节及第 16 节深度剖析的全部重点论文与开源运行时按大模型存储对象、介质物理基础与通用 SSD 里程碑分类汇总，并给出精确的正文章节锚点与参考文献编号：",
        space_below=6,
    ),
    std_table(appendix_rows, font_size=7.6),  # Table A-1 (17th table)
    {"op": "horizontal-rule"},
    {
        "op": "append",
        "text": f"超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v17）  •  新增独立第 5 章三星 Z-NAND 深度剖析（13 图 22 表）  •  全量 {total_refs} 篇参考文献严格对齐（2026 年 12 月）",
        "alignment": "CENTER",
        "font_size": 8,
        "text_color": "#9aa0a6",
        "italic": True,
        "space_above": 4,
    },
]

ops = body_ops + refs_ops + appendix_ops

# ==============================================================================
# Strict Automated Audit Assertions (Tables, Citations, Headings)
# ==============================================================================
tables = [o for o in ops if o["op"] == "insert-table"]
assert len(tables) == 22, f"Expected 22 tables (21 main + Appendix A-1), got {len(tables)}"

# Audit every [n] citation in body + appendix against Section 13 [1..total_refs]
body_and_app = body_ops + appendix_ops
cited_nums = set()
for o in body_and_app:
    txt = o.get("text", "")
    if "runs" in o:
        txt += "".join(r.get("text", "") for r in o["runs"])
    if o.get("op") == "insert-table":
        txt += " ".join(" ".join(row) for row in o["table_data"])
    # Exclude math intervals like [0,1] or [10, 1600]
    for m in re.finditer(r"\[(\d+(?:[–,]\s*\d+)*)\]", txt):
        inner = m.group(1)
        if inner in ("0,1", "10, 1600"):
            continue
        if "–" in inner:
            a, b = [int(x) for x in inner.split("–")]
            for k in range(a, b + 1):
                cited_nums.add(k)
        else:
            for num in re.findall(r"\d+", inner):
                cited_nums.add(int(num))

defined_nums = set(range(1, total_refs + 1))
assert cited_nums == defined_nums, (
    f"Citation mismatch! Missing from body: {sorted(defined_nums - cited_nums)}; "
    f"Undefined in refs: {sorted(cited_nums - defined_nums)}"
)

# Verify monotonic H2 numbering
h2_texts = [o["text"] for o in ops if o.get("op") == "heading" and o.get("level") == "2"]
print("=== H2 OUTLINE ===")
for t in h2_texts:
    print(" ", t)

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ops, f, ensure_ascii=False, indent=2)

# Ensure no stray raw Markdown bold/backticks leak into Google Docs text
for o in ops:
    t = o.get("text", "") + "".join(r.get("text", "") for r in o.get("runs", []))
    assert "**" not in t and "`" not in t, f"Stray Markdown syntax found in op: {t[:120]}"

print(f"\nSUCCESS: Wrote {len(ops)} survey ops ({len(tables)} tables, {total_refs} strictly aligned refs) to {OUT_JSON}")
