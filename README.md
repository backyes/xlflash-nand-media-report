# 超低时延与主流 3D NAND 闪存介质技术综述 & 下一代 AI-Native SSD 演进白皮书

本仓库同步维护两份深度技术文档：
1. **基线学术综述（Survey 版 v17）**：采用连贯的“宏观曲线 → 介质分类 → 第 3 章 NAND 第一性原理（含 3.1 节结构与读/写/擦全过程图解科普）→ 第 4 章 Kioxia XL-FLASH 3 µs 机理与 4KB 拆解 → **第 5 章三星 Z-NAND 深度专题剖析（SZ985/983 ZET 超通道微架构与实测短板、2025–2026 AI 双轨复兴 GIDS 与 3D 堆叠 zNAND-O、对比 XL-FLASH/Optane）** → 第 6 章通用 SSD 盘体架构与 1995–2024 演进史 → 第 7–9 章五大原厂/长尾 SLA/成本 TCO → 第 10–14 章大模型 6 大存储对象深挖 → 第 15 章选型与华为 PCIe 5.0 商用盘实案对比 → 第 16 章四类介质降延细粒度入门专题 → 第 17 章参考文献与附录 A”全景结构，共 **17 章 + 附录 A、22 张表格、13 幅高清图表、75 篇严格 1:1 对齐参考文献**。
2. **新文档：下一代 AI-Native SSD 演进白皮书（2027–2030，17 页）**：综合提出五大系统新思维、8 大类 24 项重构指标体系、L1–L5 全栈改进思路、六大 AI 对象硬件热力映射，以及三大分化形态（AI-SCM / HBF / AI-Capacity）2027–2030 量化路线图与分阶段落地里程碑。

## 文件清单
| 路径 | 说明 |
|---|---|
| `nextgen_ssd_whitepaper.md` | **新文档**：下一代 AI-Native SSD 演进白皮书（2027–2030，Markdown 版） |
| `nextgen_ssd_whitepaper.pdf` | **新文档**：下一代 AI-Native SSD 演进白皮书 PDF（17 页，7 表 6 图，含第 6 章 QLC/TLC/SLC/XL-FLASH 理论入门专题） |
| `report.md` | 基线综述正文（Survey 版 v17，干净 Markdown 版） |
| `report.pdf` / `report_v17_survey.pdf` | 基线综述 PDF（Survey 版 v17，17 章 + 附录 A，22 表 13 图，75 篇对齐参考文献） |
| `figures/` | 基线综述图 1–13 与下一代 SSD 白皮书图 1–6 高清原图 |
| `ssd_flash_evolution.html` | 2008–2027 交互式发展曲线 |
| `scripts/` | 图表渲染脚本与两份 Google Doc 自动化构建脚本 |

## 在线 Google 文档（与本仓库同步）
- **下一代 AI-Native SSD 演进白皮书（新文档）**：https://docs.google.com/document/d/1AKC0g3-4vEGWEOskIxBcy4OW9NfFtqSUe-DRPolT6lI/edit
- **基线学术综述（Survey 版 v17）**：https://docs.google.com/document/d/1p9erjLPw0cTXUP-7QhOTiKEJq_rAj1klAY98l_0IX5Y/edit

> 价格数据截至 2026 年 12 月，来自公开的现货价、合约价和零售报价，属于估算，仅供参考。
