"""
Render high-DPI schematic diagram `survey_fig8_samsung_znand.png` (Fig 8 for Survey v17 Ch 5):
  - Top: Samsung Z-NAND 10-year 3-phase evolution timeline (2016-2028)
  - Bottom Left: Gen 1 SZ985/983 ZET Super-Channel microarchitecture (4KB -> 2x2KB parallel striping)
  - Bottom Right: 2025-2026 AI Revival Dual-Track (Data-Center GIDS Z-NAND & On-Device 3D TSV zNAND-O via UCIe)
"""
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1120px;
    background: #ffffff;
    font-family: "Noto Sans CJK SC", "WenQuanYi Micro Hei", "Roboto", sans-serif;
    color: #1f2937;
    padding: 15px 20px 16px 20px;
  }
  .hdr {
    border-bottom: 2.5px solid #1428a0;
    padding-bottom: 7px;
    margin-bottom: 11px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .hdr-t { font-size: 16.5px; font-weight: 800; color: #1428a0; }
  .hdr-s { font-size: 11.1px; color: #5f6368; font-weight: 500; }

  /* Top Timeline */
  .timeline {
    display: grid;
    grid-template-columns: 1.05fr 0.85fr 1.15fr 1.2fr;
    gap: 9px;
    margin-bottom: 12px;
  }
  .era {
    border-radius: 8px;
    border: 1.3px solid;
    padding: 8px 10px;
    background: #ffffff;
    position: relative;
  }
  .e1 { border-color: #2563eb; background: #f8fbff; }
  .e2 { border-color: #9ca3af; background: #f9fafb; }
  .e3 { border-color: #7c3aed; background: #faf5ff; }
  .e4 { border-color: #0d9488; background: #f0fdfa; }
  .era-yr {
    display: inline-block;
    font-size: 9.8px;
    font-weight: 800;
    color: #fff;
    padding: 1.5px 7px;
    border-radius: 10px;
    margin-bottom: 4px;
  }
  .e1 .era-yr { background: #1d4ed8; }
  .e2 .era-yr { background: #6b7280; }
  .e3 .era-yr { background: #6d28d9; }
  .e4 .era-yr { background: #0f766e; }
  .era-name { font-size: 11.6px; font-weight: 800; color: #111827; margin-bottom: 3px; }
  .era-txt  { font-size: 10px; color: #374151; line-height: 1.42; }
  .era-txt b { color: #111827; }

  /* Bottom 2 Architecture Panels */
  .grid2 {
    display: grid;
    grid-template-columns: 1fr 1.18fr;
    gap: 13px;
  }
  .panel {
    border: 1.3px solid #cbd5e1;
    border-radius: 10px;
    background: #f8fafc;
    padding: 10px 12px;
  }
  .p-hdr {
    font-size: 12.6px;
    font-weight: 800;
    color: #0f3d7a;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .tag-b { background: #1d4ed8; color: #fff; font-size: 9.8px; padding: 1px 6px; border-radius: 4px; }
  .tag-t { background: #0f766e; color: #fff; font-size: 9.8px; padding: 1px 6px; border-radius: 4px; }
  .p-foot {
    margin-top: 6px;
    font-size: 10px;
    line-height: 1.42;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 3.5px solid #1d4ed8;
    border-radius: 5px;
    padding: 5px 8px;
    color: #334155;
  }
  .p-foot.teal { border-left-color: #0f766e; }
</style>
</head>
<body>
  <div class="hdr">
    <div class="hdr-t">图 8：三星 Z-NAND 十年演进脉络（2016–2028）与微架构解剖——从初代 Super-Channel 到 AI 双轨复兴（GIDS &amp; zNAND-O）</div>
    <div class="hdr-s">整合三星官方披露（FMS 2025/2026、GMIF 2026）、SZ985/983 ZET 实测与 KAIST/Yonsei（OSDI '18 / arXiv:1912.06998）微架构剖析</div>
  </div>

  <!-- Top 4-Stage Timeline -->
  <div class="timeline">
    <div class="era e1">
      <div class="era-yr">2016–2019 · Gen 1 商用</div>
      <div class="era-name">狙击 Optane：SZ985 / 983 ZET</div>
      <div class="era-txt">48L V-NAND SLC 魔改，页缩至 <b>2–4 KB</b>，裸读 <b>tR=3 µs / tPROG=100 µs</b>；整盘 750K IOPS、轮询 9.6 µs、SZ985 达 30 DWPD。</div>
    </div>
    <div class="era e2">
      <div class="era-yr">2019–2024 · Gen 2 &amp; 沉寂</div>
      <div class="era-name">MLC 试探与市场挤压期</div>
      <div class="era-txt">预览 2-bit MLC（1.6–3.2 TB）降本，但受 Optane 退场 + 主流 PCIe 4/5 TLC 降价双面挤压，Z-NAND 沉寂约 5 年。</div>
    </div>
    <div class="era e3">
      <div class="era-yr">2025 FMS · 云端 AI 复兴</div>
      <div class="era-name">AI Z-NAND + GIDS GPU 直连</div>
      <div class="era-txt">瞄准 AI GPU 集群重启：引入 <b>GIDS（GPU 发起直访存储）</b>绕过 CPU/DRAM，目标较传统 NAND <b>性能 15×、功耗降 80%</b>。</div>
    </div>
    <div class="era e4">
      <div class="era-yr">2026 FMS/GMIF → 2028</div>
      <div class="era-name">zNAND-O 3D 堆叠 + V10 底座</div>
      <div class="era-txt">4/8 层 <b>TSV 堆叠 SLC</b> 键合于逻辑芯片上方，经 <b>UCIe</b> 直连 NPU：<b>10× DRAM 密度、7× 读带宽/能效</b>，Kimi K2-1T 内存成本降 75%。</div>
    </div>
  </div>

  <!-- Bottom 2 Architecture Panels -->
  <div class="grid2">
    <!-- Left Panel: Gen 1 Super-Channel Architecture -->
    <div class="panel">
      <div class="p-hdr"><span class="tag-b">初代架构</span> SZ985 / 983 ZET “超通道（Super-Channel）”微架构</div>
      <svg viewBox="0 0 475 268" width="100%" height="262" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="ab" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#1d4ed8"/>
          </marker>
          <marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
          </marker>
        </defs>

        <!-- Host Request -->
        <rect x="132" y="6" width="212" height="32" rx="6" fill="#1e3a8a"/>
        <text x="238" y="20" text-anchor="middle" font-size="10.2" font-weight="800" fill="#ffffff">主机 4 KB 随机读/写请求（NVMe）</text>
        <text x="238" y="32" text-anchor="middle" font-size="8.6" fill="#bfdbfe">轮询模式仅 9.6 µs 读 / 9.2 µs 写（QD=8~16 即满带）</text>

        <line x1="238" y1="38" x2="238" y2="55" stroke="#1d4ed8" stroke-width="2" marker-end="url(#ab)"/>

        <!-- Controller + LPDDR4 -->
        <rect x="40" y="57" width="278" height="44" rx="7" fill="#eff6ff" stroke="#2563eb" stroke-width="1.6"/>
        <text x="179" y="74" text-anchor="middle" font-size="10.6" font-weight="800" fill="#1e40af">Samsung Phoenix 主控 + 超通道时序偏斜校正电路</text>
        <text x="179" y="90" text-anchor="middle" font-size="9.1" fill="#334155">将单次 4 KB 请求硬拆为 2×2 KB 同步发往配对双通道</text>

        <rect x="330" y="57" width="128" height="44" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="1.4"/>
        <text x="394" y="74" text-anchor="middle" font-size="10" font-weight="800" fill="#92400e">1.5 GB LPDDR4</text>
        <text x="394" y="90" text-anchor="middle" font-size="8.8" fill="#78350f">L2P 页表 + PLP 写缓存</text>
        <line x1="318" y1="79" x2="330" y2="79" stroke="#d97706" stroke-width="1.6"/>

        <!-- Split arrows into Super-Channel -->
        <path d="M 155 101 L 155 114 L 118 114 L 118 128" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#ab)"/>
        <path d="M 205 101 L 205 114 L 352 114 L 352 128" fill="none" stroke="#1d4ed8" stroke-width="2" marker-end="url(#ab)"/>
        <rect x="166" y="106" width="142" height="16" rx="8" fill="#dbeafe"/>
        <text x="237" y="117.5" text-anchor="middle" font-size="8.8" font-weight="800" fill="#1d4ed8">成对绑定 = 1 个超通道</text>

        <!-- Super-Channel Outer dashed box -->
        <rect x="14" y="130" width="446" height="128" rx="9" fill="#ffffff" stroke="#3b82f6" stroke-width="1.5" stroke-dasharray="5,3"/>

        <!-- Channel A -->
        <rect x="28" y="140" width="194" height="106" rx="7" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.4"/>
        <text x="125" y="156" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0369a1">Channel A（传输 2 KB 子页）</text>
        <rect x="42" y="164" width="166" height="34" rx="5" fill="#0284c7"/>
        <text x="125" y="178" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fff">48L Z-NAND SLC Die</text>
        <text x="125" y="191" text-anchor="middle" font-size="8.6" fill="#e0f2fe">2–4 KB 小页 · tR = 3 µs · tPROG = 100 µs</text>
        <text x="125" y="214" text-anchor="middle" font-size="9" font-weight="700" fill="#0369a1">短位线 + 低 RC 感测电路</text>
        <text x="125" y="229" text-anchor="middle" font-size="8.6" fill="#475569">高速 DDR 接口压缩 tDMA 传输</text>

        <!-- Channel B -->
        <rect x="252" y="140" width="194" height="106" rx="7" fill="#f0f9ff" stroke="#0284c7" stroke-width="1.4"/>
        <text x="349" y="156" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0369a1">Channel B（并行 2 KB 子页）</text>
        <rect x="266" y="164" width="166" height="34" rx="5" fill="#0284c7"/>
        <text x="349" y="178" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fff">48L Z-NAND SLC Die</text>
        <text x="349" y="191" text-anchor="middle" font-size="8.6" fill="#e0f2fe">2–4 KB 小页 · tR = 3 µs · tPROG = 100 µs</text>
        <text x="349" y="214" text-anchor="middle" font-size="9" font-weight="700" fill="#0369a1">双路并行带宽翻倍、传输减半</text>
        <text x="349" y="229" text-anchor="middle" font-size="8.6" fill="#475569">99.999% 读 QoS &lt; 90 µs</text>

        <!-- Sync badge -->
        <text x="237" y="185" text-anchor="middle" font-size="11" font-weight="800" fill="#1d4ed8">⇄</text>
        <text x="237" y="198" text-anchor="middle" font-size="8.2" font-weight="700" fill="#1d4ed8">同步</text>
      </svg>
      <div class="p-foot">
        <b>实测短板（为何被 Optane 拉开写入差距）：</b>纯读 IOPS 高达 750K–800K（反超 Optane P4800X 550K），但本质仍受制于 NAND“先擦后写 + GC”，983 ZET 稳态随机写跌至 60K–75K IOPS（QD128 写延升至 1.6–2 ms）。
      </div>
    </div>

    <!-- Right Panel: 2025-2026 Dual-Track AI Architecture -->
    <div class="panel">
      <div class="p-hdr"><span class="tag-t">2025–2028 AI 跃迁</span> 双轨布局：数据中心 GIDS 直连 &amp; 端侧 3D 堆叠 zNAND-O</div>
      <svg viewBox="0 0 560 268" width="100%" height="262" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="ap" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#7c3aed"/>
          </marker>
          <marker id="at" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#0d9488"/>
          </marker>
        </defs>

        <!-- TOP HALF: Track A (Data Center GIDS Z-NAND) -->
        <rect x="6" y="4" width="548" height="96" rx="8" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.5"/>
        <rect x="14" y="11" width="198" height="19" rx="4" fill="#6d28d9"/>
        <text x="113" y="24" text-anchor="middle" font-size="9.8" font-weight="800" fill="#ffffff">路线 A：数据中心 AI Z-NAND（FMS '25）</text>

        <!-- CPU bypassed (crossed out gray box) -->
        <rect x="226" y="10" width="128" height="22" rx="4" fill="#e5e7eb" stroke="#9ca3af" stroke-dasharray="3,2"/>
        <text x="290" y="24.5" text-anchor="middle" font-size="8.8" font-weight="700" fill="#6b7280" text-decoration="line-through">CPU + Host DRAM 旁路</text>

        <!-- GPU box -->
        <rect x="18" y="40" width="126" height="50" rx="6" fill="#4c1d95"/>
        <text x="81" y="61" text-anchor="middle" font-size="10.6" font-weight="800" fill="#ffffff">AI GPU 集群</text>
        <text x="81" y="77" text-anchor="middle" font-size="8.8" fill="#ddd6fe">直接发起存储请求</text>

        <!-- GIDS Arrow -->
        <line x1="146" y1="65" x2="296" y2="65" stroke="#7c3aed" stroke-width="3" marker-end="url(#ap)"/>
        <rect x="164" y="44" width="114" height="17" rx="4" fill="#ede9fe" stroke="#8b5cf6"/>
        <text x="221" y="55.5" text-anchor="middle" font-size="8.8" font-weight="800" fill="#5b21b6">GIDS GPU 直访链路</text>
        <text x="221" y="81" text-anchor="middle" font-size="8.6" font-weight="700" fill="#6d28d9">PCIe Gen6 / CXL 零拷贝</text>

        <!-- Revived Z-NAND SSD -->
        <rect x="302" y="40" width="240" height="50" rx="6" fill="#ffffff" stroke="#7c3aed" stroke-width="1.6"/>
        <text x="422" y="57" text-anchor="middle" font-size="10.2" font-weight="800" fill="#5b21b6">新一代数据中心 Z-NAND SSD</text>
        <text x="422" y="72" text-anchor="middle" font-size="9" font-weight="700" fill="#1f2937">目标：性能 15× · 功耗 −80%（较传统 NAND）</text>
        <text x="422" y="84.5" text-anchor="middle" font-size="8.4" fill="#6b7280">协同 PM1763 (Gen6 TLC) + BM1773 (256TB QLC)</text>

        <!-- BOTTOM HALF: Track B (On-Device 3D Stacked zNAND-O) -->
        <rect x="6" y="109" width="548" height="154" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
        <rect x="14" y="116" width="256" height="19" rx="4" fill="#0f766e"/>
        <text x="142" y="129" text-anchor="middle" font-size="9.8" font-weight="800" fill="#ffffff">路线 B：端侧 3D 堆叠 zNAND-O（FMS/GMIF '26）</text>
        <text x="544" y="129" text-anchor="end" font-size="9.2" font-weight="800" fill="#0f766e">目标量产：~2028 · 晶圆键合三剑客之一</text>

        <!-- Package substrate -->
        <rect x="18" y="236" width="328" height="19" rx="4" fill="#334155"/>
        <text x="182" y="249" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ffffff">先进封装基板（Co-Packaged Interposer · 支持 Scale-Up/Out）</text>

        <!-- NPU / MPU Die -->
        <rect x="28" y="176" width="104" height="58" rx="6" fill="#0f172a"/>
        <text x="80" y="198" text-anchor="middle" font-size="10.8" font-weight="800" fill="#ffffff">AI NPU / MPU</text>
        <text x="80" y="213" text-anchor="middle" font-size="8.6" fill="#94a3b8">边缘 / 端侧处理器</text>
        <text x="80" y="226" text-anchor="middle" font-size="8.3" fill="#5eead4">协同少量 DRAM</text>

        <!-- UCIe High-Speed Link -->
        <line x1="134" y1="212" x2="188" y2="212" stroke="#0d9488" stroke-width="3" marker-end="url(#at)"/>
        <rect x="136" y="191" width="52" height="16" rx="4" fill="#ccfbf1" stroke="#0d9488"/>
        <text x="162" y="202" text-anchor="middle" font-size="8.8" font-weight="800" fill="#115e59">UCIe</text>

        <!-- 3D Stacked zNAND-O Tower -->
        <rect x="192" y="206" width="144" height="28" rx="4" fill="#0f766e"/>
        <text x="264" y="219" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ffffff">Logic Base Die</text>
        <text x="264" y="230" text-anchor="middle" font-size="8.2" fill="#ccfbf1">控制器 (Ctrl) + UCIe PHY</text>

        <g fill="#ffffff" stroke="#0d9488" stroke-width="1.3">
          <rect x="196" y="191" width="136" height="13" rx="2"/>
          <rect x="196" y="176" width="136" height="13" rx="2"/>
          <rect x="196" y="161" width="136" height="13" rx="2"/>
          <rect x="196" y="146" width="136" height="13" rx="2"/>
        </g>
        <g stroke="#f59e0b" stroke-width="2">
          <line x1="212" y1="146" x2="212" y2="206"/>
          <line x1="316" y1="146" x2="316" y2="206"/>
        </g>
        <g text-anchor="middle" font-size="8.2" font-weight="800" fill="#0f766e">
          <text x="264" y="155.5">SLC BV-NAND Die 4 / 8</text>
          <text x="264" y="170.5">SLC BV-NAND Die 3</text>
          <text x="264" y="185.5">SLC BV-NAND Die 2</text>
          <text x="264" y="200.5">SLC BV-NAND Die 1 (TSV)</text>
        </g>

        <!-- Right-side Metrics Box for zNAND-O (valid SVG tspan only!) -->
        <rect x="354" y="143" width="192" height="112" rx="7" fill="#ffffff" stroke="#0d9488" stroke-width="1.3"/>
        <text x="450" y="159" text-anchor="middle" font-size="10" font-weight="800" fill="#0f766e">官方实证与仿真指标（GMIF '26）</text>
        <text x="362" y="176" font-size="9.1" fill="#1f2937">• <tspan font-weight="800">10× DRAM 位密度</tspan>（破 UMA 墙）</text>
        <text x="362" y="192" font-size="9.1" fill="#1f2937">• <tspan font-weight="800">7× 读带宽 &amp; 7× 读能效</tspan>（vs NAND）</text>
        <text x="362" y="208" font-size="9.1" fill="#1f2937">• <tspan font-weight="800">Kimi K2-1T 仿真</tspan>：同等性能下</text>
        <text x="370" y="222" font-size="9.2" font-weight="800" fill="#0f766e">内存成本降至 1/4（省 75%）</text>
        <text x="370" y="236" font-size="9.2" font-weight="800" fill="#0f766e">且可容纳近 2× 更大模型！</text>
        <text x="362" y="249" font-size="8.2" fill="#64748b">底座：V10 BV-NAND 400+ 层 5.6 GT/s</text>
      </svg>
      <div class="p-foot teal">
        <b>战略分野：</b>不同于 Kioxia 将 XL-FLASH Gen 3 继续打磨为 PCIe 6.0 独立超快盘（GP2 18M IOPS），三星将 Z-NAND 分化为“云端 GIDS 直连盘 + 端侧 TSV 堆叠封装（zNAND-O）”双轨，正面卡位封装级近存赛道。
      </div>
    </div>
  </div>
</body>
</html>"""

def main():
    html_path = os.path.join(SCRATCH, "survey_fig8_samsung_znand.html")
    png_path = os.path.join(SCRATCH, "survey_fig8_samsung_znand.png")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1120, "height": 600}, device_scale_factor=2)
        page.goto(f"file://{html_path}", wait_until="networkidle")
        box = page.evaluate("() => ({w: document.body.scrollWidth, h: document.body.scrollHeight})")
        page.set_viewport_size({"width": 1120, "height": box["h"]})
        page.screenshot(path=png_path, full_page=True)
        b.close()
    print(f"Rendered survey_fig8_samsung_znand.png: 1120x{box['h']} (@2x)")

if __name__ == "__main__":
    main()
