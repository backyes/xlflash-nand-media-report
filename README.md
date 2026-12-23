# XL-FLASH 与 SLC/TLC 介质对比调研报告

XL-FLASH 与 SLC / pSLC / TLC / QLC 的对比调研，覆盖 Kioxia/SanDisk、Samsung、SK hynix、Micron、YMTC。

## 内容
- 各介质的寿命、读写带宽、读写时延、读写颗粒度对比，以及"3 µs"读时延的核实
- XL-FLASH 为什么时延低：tR 四个阶段的耗时压缩与六种硬件降延手段（图 1）
- 2008–2027 年 SSD/Flash 核心指标的发展曲线及解读（图 2、图 3）
- 2026 年底成本预估：QLC / TLC / pSLC / XL-FLASH / Z-NAND / SLC，与 DDR4 / DDR5 / HBM 对比（图 4、表 6）
- 选型建议与 2027 年值得跟踪的事项

## 文件
| 路径 | 说明 |
|---|---|
| `report.md` | 报告正文（从 Google Doc 导出的 Markdown） |
| `report.pdf` | 报告 PDF（14 页） |
| `figures/` | 图 1–4 原图 |
| `ssd_flash_evolution.html` | 交互式发展曲线 |
| `scripts/` | 出图脚本（Playwright + Chrome 无头渲染）和 Google Doc 生成脚本 |

原文档（与本仓库同步）：https://docs.google.com/document/d/1p9erjLPw0cTXUP-7QhOTiKEJq_rAj1klAY98l_0IX5Y/edit

> 价格数据截至 2026 年 12 月，来自公开的现货价、合约价和零售报价，属于估算，仅供参考。
