# 超低时延与主流 3D NAND 闪存介质技术综述（Survey 版 v12）

面向存储架构师与 AI 系统研究者的学术综述报告，系统覆盖 XL-FLASH、Z-NAND、SLC/pSLC、TLC、QLC 及 HBF（High Bandwidth Flash），整合 Kioxia/SanDisk、Samsung、SK hynix、Micron、YMTC 五大厂商路线图、企业级长尾时延（P99.9 ≤ 100–200 µs）攻关、DDR4/DDR5/HBM 与 NAND TCO 对比、华为 PCIe 5.0 商用盘实案对比，以及大模型负载（模型权重、KV Cache、Prefix 共享、冷 KV/Attention、Agent 文件系统记忆、N-gram/Engram 条件记忆）在 NAND 与 CXL/HBF 存储层级上的 56 篇学术前沿文献深度解析。

## 内容结构（共 13 章 + 附录 A，51 页，7 张图表，16 张对照表，56 篇 1:1 对齐参考文献）
- **第 1–4 章**：2008–2027 NAND/SSD 演进曲线（图 1–2）、介质分类与 4KB 读时延微秒级拆解（图 4）、XL-FLASH 突破 3 µs 读时延底层物理机制（图 3）与五大厂商路线图
- **第 5–6 章**：SSD P99.9 ≤ 100–200 µs 长尾时延行业现状与 SLA 攻关（图 5）、2026 年底闪存与 DDR4/DDR5/HBM 内存层级成本 TCO 对比（图 6）
- **第 7–10 章**：大模型负载下 NAND 学术研究四维深挖（图 7）——（一）长尾时延、Prefix 共享与冷 KV 调度（Gandalf、Tutti、SolidAttention、MiniMax-M4/MFlashKV、NVLLM 等）；（二）模型权重卸载、读写带宽与 I/O 放大治理（ZeRO-Inference、FlexGen、LLM in a Flash、InstInfer/InstAttention、FlashAccel/LoomKV/AITurbo、FLINT 与 HBM-HBF-Centric）；（三）写寿命耗竭、热冷分层与磨损治理（HiFC、Hot–Cold Tiering、FDP/ZNS）；（四）介质可靠性、读干扰与容错协同
- **第 11 章**：跨介质与跨对象前沿——CXL 内存池化/PNM（Beluga、CXL-PNM、Samsung/Composable/Adaptive/Evaluating CXL）、Agent 文件系统记忆（Filesystem-Based Memory、SMFS）、N-gram/Engram 稀疏查表（DeepSeek Engram、Strata 开源运行时）及跨对象联合刻画（表 14）
- **第 12–13 章 & 附录 A**：架构选型框架与 Kioxia XL-FLASH vs 华为 HWE72P453T8L007N（OceanDisk 300P）实案对比（表 15）、全量 56 篇与正文 1:1 对齐参考文献、以及按 6 大存储对象分类的核心论文全景索引（附录 A，表 A-1）

## 文件清单
| 路径 | 说明 |
|---|---|
| `report.md` | 报告正文（从 Google Doc v12 导出的干净 Markdown，引用本地 `figures/`） |
| `report.pdf` / `report_v12_survey.pdf` | 报告 PDF（Survey 版 v12，51 页） |
| `figures/` | 图 1–7 高清原图 |
| `ssd_flash_evolution.html` | 2008–2027 交互式发展曲线 |
| `scripts/` | 图表渲染脚本与 Google Doc Survey v12 生成脚本（`build_survey_batch.py`） |

原文档（与本仓库同步）：https://docs.google.com/document/d/1p9erjLPw0cTXUP-7QhOTiKEJq_rAj1klAY98l_0IX5Y/edit

> 价格数据截至 2026 年 12 月，来自公开的现货价、合约价和零售报价，属于估算，仅供参考。
