"""
Render two crisp, textbook-grade introductory diagrams for Survey v16 Section 3.1:
  - Fig 3 (`survey_fig3_nand_hierarchy.png`): NAND physical hierarchy anatomy
    (Cell -> NAND String -> Wordline/Bitline -> Page 16KB -> Block 16-64MB -> Plane -> Die)
  - Fig 4 (`survey_fig4_nand_rwe_ops.png`): NAND Read (Page), Program/ISPP (Page, 1->0),
    and Erase (Block, all->1) voltage biasing & Fowler-Nordheim tunneling schematics.
"""
import os
from playwright.sync_api import sync_playwright

SCRATCH = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/5c529547-edde-47b1-b2d2-49dc76273183/scratch"

FIG3_HTML = """<!DOCTYPE html>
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
    border-bottom: 2.5px solid #1a73e8;
    padding-bottom: 7px;
    margin-bottom: 12px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .hdr-t { font-size: 16.5px; font-weight: 800; color: #0f3d7a; }
  .hdr-s { font-size: 11.2px; color: #5f6368; font-weight: 500; }
  .grid {
    display: grid;
    grid-template-columns: 1.32fr 1fr;
    gap: 14px;
    align-items: stretch;
  }
  .panel {
    border: 1.2px solid #d2e3fc;
    border-radius: 10px;
    background: #f8fbff;
    padding: 11px 13px;
  }
  .panel-title {
    font-size: 13px;
    font-weight: 800;
    color: #174ea6;
    margin-bottom: 7px;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .badge {
    display: inline-block;
    background: #1a73e8;
    color: #fff;
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 4px;
  }
  .tier-stack {
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .tier {
    border-radius: 7px;
    padding: 7px 10px;
    border-left: 4px solid;
    background: #ffffff;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
  }
  .t-cell { border-color: #7c3aed; }
  .t-wl   { border-color: #1a73e8; }
  .t-page { border-color: #0d9488; }
  .t-blk  { border-color: #d97706; }
  .t-pln  { border-color: #dc2626; }
  .tier-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2px;
  }
  .tier-name { font-size: 12px; font-weight: 800; color: #111827; }
  .tier-tag {
    font-size: 10px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 10px;
    background: #eef2ff;
    color: #3730a3;
  }
  .t-page .tier-tag { background: #ccfbf1; color: #115e59; }
  .t-blk  .tier-tag { background: #fef3c7; color: #92400e; }
  .t-pln  .tier-tag { background: #fee2e2; color: #991b1b; }
  .t-wl   .tier-tag { background: #dbeafe; color: #1e40af; }
  .tier-desc { font-size: 10.6px; color: #374151; line-height: 1.42; }
  .foot-note {
    margin-top: 10px;
    background: #fef7e0;
    border: 1px solid #f6c967;
    border-left: 4px solid #b06000;
    border-radius: 6px;
    padding: 7px 11px;
    font-size: 10.8px;
    line-height: 1.45;
    color: #3c2a00;
  }
  .foot-note b { color: #92400e; }
</style>
</head>
<body>
  <div class="hdr">
    <div class="hdr-t">图 3：科普图解——NAND 闪存物理组织层级解剖（Cell → String / Wordline → Page → Block → Plane）</div>
    <div class="hdr-s">一图厘清“为什么按 Page 读写、必须按 Block 擦除，以及 Word / Wordline / Page / Block 的精确包含关系”</div>
  </div>

  <div class="grid">
    <!-- Left: Crisp SVG Architecture Schematic of a NAND Block -->
    <div class="panel">
      <div class="panel-title"><span class="badge">阵列剖面</span> 单个 NAND Block 内部电路拓扑（位线纵向串联 × 字线横向共用）</div>
      <svg viewBox="0 0 605 378" width="100%" height="370" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <marker id="arrB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#1a73e8"/>
          </marker>
          <marker id="arrO" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
          </marker>
        </defs>

        <!-- Block Outer Frame -->
        <rect x="64" y="42" width="388" height="248" rx="10" fill="#fffbeb" stroke="#d97706" stroke-width="2.2" stroke-dasharray="7,4"/>
        <rect x="74" y="29" width="272" height="23" rx="5" fill="#d97706"/>
        <text x="210" y="44.5" text-anchor="middle" font-size="11.2" font-weight="800" fill="#ffffff">1 个物理块 Block（16–64 MB · 擦除最小单位）</text>

        <!-- Page Highlight Band on WL1 -->
        <rect x="72" y="138" width="372" height="34" rx="6" fill="#ccfbf1" stroke="#0d9488" stroke-width="1.8"/>
        <rect x="462" y="134" width="136" height="52" rx="6" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.3"/>
        <text x="530" y="149" text-anchor="middle" font-size="10.2" font-weight="800" fill="#0f766e">1 条字线 Wordline</text>
        <text x="530" y="163" text-anchor="middle" font-size="9.8" font-weight="700" fill="#0f766e">= 1~4 个逻辑 Page</text>
        <text x="530" y="177" text-anchor="middle" font-size="9.2" fill="#374151">(16KB 数据 + ECC)</text>
        <line x1="462" y1="155" x2="445" y2="155" stroke="#0d9488" stroke-width="1.8"/>

        <!-- Vertical Bitlines (x = 120, 185, 250, 395) -->
        <g stroke="#1a73e8" stroke-width="2.2">
          <line x1="120" y1="62" x2="120" y2="275"/>
          <line x1="185" y1="62" x2="185" y2="275"/>
          <line x1="250" y1="62" x2="250" y2="275"/>
          <line x1="395" y1="62" x2="395" y2="275"/>
        </g>
        <!-- BL Labels cleanly spaced -->
        <text x="120" y="19" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1a73e8">BL 0</text>
        <text x="185" y="19" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1a73e8">BL 1</text>
        <text x="250" y="19" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1a73e8">BL 2</text>
        <text x="323" y="19" text-anchor="middle" font-size="9.6" font-weight="800" fill="#6b7280">··· 131K 列 ···</text>
        <text x="395" y="19" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1a73e8">BL N</text>

        <!-- SSL (String Select Line) top -->
        <line x1="74" y1="76" x2="442" y2="76" stroke="#64748b" stroke-width="1.6" stroke-dasharray="3,2"/>
        <text x="58" y="80" text-anchor="end" font-size="10" font-weight="700" fill="#475569">SSL</text>
        <g fill="#e2e8f0" stroke="#475569" stroke-width="1.3">
          <rect x="110" y="68" width="20" height="15" rx="3"/>
          <rect x="175" y="68" width="20" height="15" rx="3"/>
          <rect x="240" y="68" width="20" height="15" rx="3"/>
          <rect x="385" y="68" width="20" height="15" rx="3"/>
        </g>

        <!-- Wordlines WL0, WL1 (highlighted), WL2, WL_M -->
        <line x1="74" y1="112" x2="442" y2="112" stroke="#2563eb" stroke-width="1.8"/>
        <text x="58" y="116" text-anchor="end" font-size="10.5" font-weight="800" fill="#1e40af">WL 0</text>
        <line x1="74" y1="155" x2="442" y2="155" stroke="#0d9488" stroke-width="2.6"/>
        <text x="58" y="159" text-anchor="end" font-size="11" font-weight="800" fill="#0f766e">WL 1 ★</text>
        <line x1="74" y1="198" x2="442" y2="198" stroke="#2563eb" stroke-width="1.8"/>
        <text x="58" y="202" text-anchor="end" font-size="10.5" font-weight="800" fill="#1e40af">WL 2</text>
        <text x="38" y="222" text-anchor="middle" font-size="10.5" font-weight="800" fill="#6b7280">⋮ (百层)</text>
        <line x1="74" y1="236" x2="442" y2="236" stroke="#2563eb" stroke-width="1.8"/>
        <text x="58" y="240" text-anchor="end" font-size="10.5" font-weight="800" fill="#1e40af">WL M</text>

        <!-- Cells at intersections -->
        <g fill="#ffffff" stroke="#7c3aed" stroke-width="1.6">
          <rect x="107" y="101" width="26" height="22" rx="4"/>
          <rect x="172" y="101" width="26" height="22" rx="4"/>
          <rect x="237" y="101" width="26" height="22" rx="4"/>
          <rect x="382" y="101" width="26" height="22" rx="4"/>
        </g>
        <g fill="#ffffff" stroke="#0f766e" stroke-width="2.1">
          <rect x="106" y="144" width="28" height="22" rx="4"/>
          <rect x="171" y="144" width="28" height="22" rx="4"/>
          <rect x="236" y="144" width="28" height="22" rx="4"/>
          <rect x="381" y="144" width="28" height="22" rx="4"/>
        </g>
        <text x="120" y="159" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0f766e">1(空)</text>
        <text x="185" y="159" text-anchor="middle" font-size="9.5" font-weight="800" fill="#7c3aed">0(e⁻)</text>
        <text x="250" y="159" text-anchor="middle" font-size="9.5" font-weight="800" fill="#7c3aed">0(e⁻)</text>
        <text x="395" y="159" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0f766e">1(空)</text>

        <g fill="#ffffff" stroke="#7c3aed" stroke-width="1.6">
          <rect x="107" y="187" width="26" height="22" rx="4"/>
          <rect x="172" y="187" width="26" height="22" rx="4"/>
          <rect x="237" y="187" width="26" height="22" rx="4"/>
          <rect x="382" y="187" width="26" height="22" rx="4"/>
        </g>
        <g fill="#ffffff" stroke="#7c3aed" stroke-width="1.6">
          <rect x="107" y="225" width="26" height="22" rx="4"/>
          <rect x="172" y="225" width="26" height="22" rx="4"/>
          <rect x="237" y="225" width="26" height="22" rx="4"/>
          <rect x="382" y="225" width="26" height="22" rx="4"/>
        </g>
        <g font-size="8.5" fill="#6d28d9" text-anchor="middle" font-weight="700">
          <text x="120" y="115">Cell</text><text x="185" y="115">Cell</text><text x="250" y="115">Cell</text><text x="395" y="115">Cell</text>
          <text x="120" y="201">Cell</text><text x="185" y="201">Cell</text><text x="250" y="201">Cell</text><text x="395" y="201">Cell</text>
          <text x="120" y="239">Cell</text><text x="185" y="239">Cell</text><text x="250" y="239">Cell</text><text x="395" y="239">Cell</text>
        </g>

        <text x="323" y="116" text-anchor="middle" font-size="13" font-weight="800" fill="#6b7280">···</text>
        <text x="323" y="159" text-anchor="middle" font-size="13" font-weight="800" fill="#0f766e">···</text>
        <text x="323" y="201" text-anchor="middle" font-size="13" font-weight="800" fill="#6b7280">···</text>
        <text x="323" y="239" text-anchor="middle" font-size="13" font-weight="800" fill="#6b7280">···</text>

        <!-- GSL bottom -->
        <line x1="74" y1="262" x2="442" y2="262" stroke="#64748b" stroke-width="1.6" stroke-dasharray="3,2"/>
        <text x="58" y="266" text-anchor="end" font-size="10" font-weight="700" fill="#475569">GSL</text>
        <g fill="#e2e8f0" stroke="#475569" stroke-width="1.3">
          <rect x="110" y="254" width="20" height="15" rx="3"/>
          <rect x="175" y="254" width="20" height="15" rx="3"/>
          <rect x="240" y="254" width="20" height="15" rx="3"/>
          <rect x="385" y="254" width="20" height="15" rx="3"/>
        </g>

        <!-- Common Source Line / Substrate -->
        <rect x="74" y="274" width="368" height="15" rx="4" fill="#fde68a" stroke="#b45309" stroke-width="1.3"/>
        <text x="258" y="285" text-anchor="middle" font-size="9.3" font-weight="800" fill="#92400e">公共源极线 / 共享硅衬底沟道（整 Block 共用 → 擦除必须整块加 20V）</text>

        <!-- Callout: NAND String -->
        <rect x="462" y="64" width="136" height="58" rx="6" fill="#eff6ff" stroke="#2563eb" stroke-width="1.3"/>
        <text x="530" y="80" text-anchor="middle" font-size="10.4" font-weight="800" fill="#1e40af">NAND 串 (String)</text>
        <text x="530" y="95" text-anchor="middle" font-size="9.4" fill="#374151">百余个 Cell 纵向串联</text>
        <text x="530" y="109" text-anchor="middle" font-size="9.4" fill="#374151">省导线换 4F² 极致密度</text>
        <line x1="462" y1="92" x2="411" y2="108" stroke="#2563eb" stroke-width="1.5" marker-end="url(#arrB)"/>

        <!-- Callout: Why Erase = Whole Block -->
        <rect x="462" y="216" width="136" height="68" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="1.3"/>
        <text x="530" y="232" text-anchor="middle" font-size="10.4" font-weight="800" fill="#92400e">整块擦除根源</text>
        <text x="530" y="247" text-anchor="middle" font-size="9.3" fill="#374151">同一 Block 共用衬底</text>
        <text x="530" y="261" text-anchor="middle" font-size="9.3" fill="#374151">一加反向 20V 全清零</text>
        <text x="530" y="275" text-anchor="middle" font-size="9.3" font-weight="800" fill="#b45309">无法只擦单个 Page!</text>
        <line x1="462" y1="268" x2="444" y2="279" stroke="#d97706" stroke-width="1.5" marker-end="url(#arrO)"/>

        <!-- Page Buffer & Sense Amplifiers at Bottom -->
        <path d="M 120 290 L 120 315 M 185 290 L 185 315 M 250 290 L 250 315 M 395 290 L 395 315" stroke="#1a73e8" stroke-width="1.6" stroke-dasharray="3,2"/>
        <rect x="64" y="316" width="388" height="38" rx="7" fill="#1e40af"/>
        <text x="258" y="332" text-anchor="middle" font-size="11.2" font-weight="800" fill="#ffffff">页缓冲器 &amp; 感测放大器排（Page Buffer · 16 KB 并行锁存）</text>
        <text x="258" y="347" text-anchor="middle" font-size="9.1" fill="#dbeafe">每条 Bitline 配 1 个 Sense Amp → 同步感测整页，经 Toggle/ONFI 总线传给主控</text>

        <!-- Bottom note on Word vs Wordline -->
        <text x="302" y="371" text-anchor="middle" font-size="9.9" font-weight="700" fill="#4b5563">注：外部 I/O 位宽为 8-bit（Byte/Word），而阵列内部最小水平选通单位是一整条 Wordline（16 KB Page）</text>
      </svg>
    </div>

    <!-- Right: 5-Level Hierarchy Breakdown Cards -->
    <div class="panel">
      <div class="panel-title"><span class="badge">由微到宏</span> 五级物理组织与“Word / Wordline / Page / Block”精确界定</div>
      <div class="tier-stack">
        <div class="tier t-cell">
          <div class="tier-top">
            <span class="tier-name">1. 存储单元（Cell，最小“电子水杯”）</span>
            <span class="tier-tag">1 / 3 / 4 bit</span>
          </div>
          <div class="tier-desc">3D 氮化硅电荷俘获晶体管（CTF）。水杯内电子越多，晶体管导通门槛电压 Vth 越高：空杯=逻辑 <b>1</b>，满杯=逻辑 <b>0</b>（SLC 2 档、TLC 8 档、QLC 16 档）。</div>
        </div>

        <div class="tier t-wl">
          <div class="tier-top">
            <span class="tier-name">2. 字线（Wordline, WL）与 Word 辨析</span>
            <span class="tier-tag">水平共享栅极</span>
          </div>
          <div class="tier-desc">芯片中“Word”泛指一次并行选通的一组位宽；在 NAND 阵列里，同一水平排上 131K+ 个 Cell 共用一根控制栅极金属线，称为<b>字线（Wordline）</b>——一加压整排同步激活，无法单点开闸。</div>
        </div>

        <div class="tier t-page">
          <div class="tier-top">
            <span class="tier-name">3. 物理页（Page）— 读 / 写最小原子单位</span>
            <span class="tier-tag">典型 16 KB（XL-FLASH 4 KB）</span>
          </div>
          <div class="tier-desc">1 条 Wordline 承载的水平数据行（含 ~2 KB ECC 校验位）。TLC 每条 WL 复用为 Lower / Middle / Upper 共 3 个逻辑 Page；QLC 复用为 4 个。<b>读和写都必须按整 Page 进行。</b></div>
        </div>

        <div class="tier t-blk">
          <div class="tier-top">
            <span class="tier-name">4. 物理块（Block）— 擦除最小原子单位</span>
            <span class="tier-tag">1,024–2,816 Page · 16–64 MB</span>
          </div>
          <div class="tier-desc">由数百层 Wordline 与数万条串联 NAND String 共享同一块衬底/源极构成。擦除必须对整块统一加 20V 反向高压，因此<b>粒度比写粗 1,000–4,000 倍</b>，是写放大（WAF）的物理源头。</div>
        </div>

        <div class="tier t-pln">
          <div class="tier-top">
            <span class="tier-name">5. 平面（Plane）→ 晶圆（Die）→ 整盘 SSD</span>
            <span class="tier-tag">4–16 Plane / Die</span>
          </div>
          <div class="tier-desc">数百至数千个 Block 共享一套 Page Buffer 组成 1 个 Plane；单 Die 内置多个独立 Plane 并行吞吐；SSD 通过多通道（8–16 Channel）× 多 Die 将并发度放大百倍。</div>
        </div>
      </div>
    </div>
  </div>

  <div class="foot-note">
    <b>生活类比速记：</b>把 1 个 <b>Block</b> 想象成一栋“写字楼”，里面有上千个房间（<b>Page</b>，16 KB），每间房里排着十几万只装电子的水杯（<b>Cell</b>）。<b>读/写</b>可以精确到单个房间（按 Page 操作），但<b>擦除（清零）</b>没有单间开关，必须整栋楼拉总闸统一清空（按 Block 擦除），且房间写满后不许直接涂改，必须搬到空房间重写！
  </div>
</body>
</html>"""

FIG4_HTML = """<!DOCTYPE html>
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
    border-bottom: 2.5px solid #0d9488;
    padding-bottom: 7px;
    margin-bottom: 12px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .hdr-t { font-size: 16.5px; font-weight: 800; color: #0f3d7a; }
  .hdr-s { font-size: 11.2px; color: #5f6368; font-weight: 500; }
  .cols {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 12px;
  }
  .card {
    border-radius: 10px;
    border: 1.4px solid;
    overflow: hidden;
    background: #ffffff;
    display: flex;
    flex-direction: column;
  }
  .c-read  { border-color: #3b82f6; }
  .c-prog  { border-color: #8b5cf6; }
  .c-erase { border-color: #f59e0b; }
  .c-head {
    padding: 8px 11px;
    color: #ffffff;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .c-read  .c-head { background: linear-gradient(90deg, #1d4ed8, #2563eb); }
  .c-prog  .c-head { background: linear-gradient(90deg, #6d28d9, #7c3aed); }
  .c-erase .c-head { background: linear-gradient(90deg, #b45309, #d97706); }
  .c-title { font-size: 13px; font-weight: 800; }
  .c-meta  { font-size: 10px; font-weight: 700; background: rgba(255,255,255,0.2); padding: 2px 7px; border-radius: 10px; }
  .c-svg {
    background: #f8fafc;
    border-bottom: 1px solid #e5e7eb;
    padding: 6px 8px 4px 8px;
  }
  .c-body {
    padding: 9px 11px 10px 11px;
    font-size: 10.6px;
    line-height: 1.46;
    flex: 1;
  }
  .step { margin-bottom: 5px; }
  .step b { color: #111827; }
  .c-read  .step-num { color: #1d4ed8; font-weight: 800; }
  .c-prog  .step-num { color: #6d28d9; font-weight: 800; }
  .c-erase .step-num { color: #b45309; font-weight: 800; }
  .key-box {
    margin-top: 6px;
    padding: 5px 8px;
    border-radius: 6px;
    font-size: 10.2px;
    font-weight: 700;
    line-height: 1.38;
  }
  .c-read  .key-box { background: #eff6ff; color: #1e40af; border-left: 3px solid #2563eb; }
  .c-prog  .key-box { background: #f5f3ff; color: #5b21b6; border-left: 3px solid #7c3aed; }
  .c-erase .key-box { background: #fffbeb; color: #92400e; border-left: 3px solid #d97706; }
  .asym-bar {
    margin-top: 11px;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
  }
  .asym-item { display: flex; align-items: center; gap: 6px; font-weight: 700; }
  .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
</style>
</head>
<body>
  <div class="hdr">
    <div class="hdr-t">图 4：科普图解——NAND 闪存读（Read）、写（ISPP Program）与擦除（Block Erase）核心操作原理解析</div>
    <div class="hdr-s">电压偏置、Fowler-Nordheim 量子隧穿与“读写擦千倍不对称”的物理根源</div>
  </div>

  <div class="cols">
    <!-- PANEL 1: READ -->
    <div class="card c-read">
      <div class="c-head">
        <div class="c-title">① 怎么读（Read）</div>
        <div class="c-meta">按 Page · 40–100 µs</div>
      </div>
      <div class="c-svg">
        <svg viewBox="0 0 330 190" width="100%" height="186" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#16a34a"/>
            </marker>
          </defs>
          <!-- String 1 (Logic 1) -->
          <rect x="12" y="8" width="146" height="174" rx="7" fill="#f0fdf4" stroke="#86efac" stroke-width="1.3"/>
          <text x="85" y="22" text-anchor="middle" font-size="10" font-weight="800" fill="#166534">目标态 = 1（空杯/低 Vth）</text>
          <line x1="85" y1="30" x2="85" y2="156" stroke="#16a34a" stroke-width="2.6" marker-end="url(#arBlue)"/>
          <rect x="35" y="40" width="100" height="20" rx="4" fill="#dbeafe" stroke="#2563eb"/>
          <text x="85" y="53" text-anchor="middle" font-size="8.8" font-weight="700" fill="#1e40af">未选 WL: VPASS 7V</text>
          <rect x="35" y="75" width="100" height="27" rx="4" fill="#22c55e" stroke="#15803d" stroke-width="1.6"/>
          <text x="85" y="87" text-anchor="middle" font-size="9.1" font-weight="800" fill="#ffffff">目标 WL: Vread</text>
          <text x="85" y="98.5" text-anchor="middle" font-size="8.4" fill="#ecfdf5">Vth &lt; Vread → 导通</text>
          <rect x="35" y="117" width="100" height="20" rx="4" fill="#dbeafe" stroke="#2563eb"/>
          <text x="85" y="130" text-anchor="middle" font-size="8.8" font-weight="700" fill="#1e40af">未选 WL: VPASS 7V</text>
          <text x="85" y="173" text-anchor="middle" font-size="9.4" font-weight="800" fill="#15803d">BL 电压泄放 → 判读 “1”</text>

          <!-- String 2 (Logic 0) -->
          <rect x="172" y="8" width="146" height="174" rx="7" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.3"/>
          <text x="245" y="22" text-anchor="middle" font-size="10" font-weight="800" fill="#991b1b">目标态 = 0（满 e⁻/高 Vth）</text>
          <line x1="245" y1="30" x2="245" y2="75" stroke="#dc2626" stroke-width="2.2"/>
          <line x1="245" y1="103" x2="245" y2="152" stroke="#9ca3af" stroke-width="1.8" stroke-dasharray="3,2"/>
          <rect x="195" y="40" width="100" height="20" rx="4" fill="#dbeafe" stroke="#2563eb"/>
          <text x="245" y="53" text-anchor="middle" font-size="8.8" font-weight="700" fill="#1e40af">未选 WL: VPASS 7V</text>
          <rect x="195" y="75" width="100" height="27" rx="4" fill="#ef4444" stroke="#b91c1c" stroke-width="1.6"/>
          <text x="245" y="87" text-anchor="middle" font-size="9.1" font-weight="800" fill="#ffffff">目标 WL: Vread</text>
          <text x="245" y="98.5" text-anchor="middle" font-size="8.4" fill="#fee2e2">Vth &gt; Vread → 截止✕</text>
          <rect x="195" y="117" width="100" height="20" rx="4" fill="#dbeafe" stroke="#2563eb"/>
          <text x="245" y="130" text-anchor="middle" font-size="8.8" font-weight="700" fill="#1e40af">未选 WL: VPASS 7V</text>
          <text x="245" y="173" text-anchor="middle" font-size="9.4" font-weight="800" fill="#b91c1c">BL 保持高电平 → 判读 “0”</text>
        </svg>
      </div>
      <div class="c-body">
        <div class="step"><span class="step-num">Step 1 位线预充：</span>所有 Bitline 预充至 ~1V，打开串选通管 SSL/GSL。</div>
        <div class="step"><span class="step-num">Step 2 偏压选通：</span>目标 WL 施精确标尺电压 <b>Vread</b>；同串其余百条未选 WL 施 <b>VPASS (6–8V)</b> 强行导通当“导线”。</div>
        <div class="step"><span class="step-num">Step 3 感测锁存：</span>有电流泄放判 <b>1</b>、截止判 <b>0</b>；TLC 需切换多档 Vread 测 1–3 轮，最后将 16KB 整页送入 Page Buffer。</div>
        <div class="key-box">隐患伏笔：高频热读反复施加 6–8V VPASS，会悄悄给未选单元注入杂散电子 → 诱发“读干扰（Read Disturb）”。</div>
      </div>
    </div>

    <!-- PANEL 2: PROGRAM (WRITE) -->
    <div class="card c-prog">
      <div class="c-head">
        <div class="c-title">② 怎么写（Program）</div>
        <div class="c-meta">按 Page · 0.4–3 ms</div>
      </div>
      <div class="c-svg">
        <svg viewBox="0 0 330 190" width="100%" height="186" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arPurp" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#7c3aed"/>
            </marker>
          </defs>
          <rect x="10" y="6" width="310" height="86" rx="6" fill="#ffffff" stroke="#ddd6fe" stroke-width="1.2"/>
          <text x="18" y="20" font-size="9.8" font-weight="800" fill="#5b21b6">ISPP 增量步进脉冲编程 + 交替微读校验（Verify）</text>
          <line x1="28" y1="80" x2="306" y2="80" stroke="#94a3b8" stroke-width="1.2"/>
          <line x1="28" y1="26" x2="28" y2="80" stroke="#94a3b8" stroke-width="1.2"/>
          <text x="12" y="34" font-size="8.2" fill="#64748b">20V</text>
          <text x="14" y="79" font-size="8.2" fill="#64748b">0V</text>
          <polyline fill="none" stroke="#7c3aed" stroke-width="2.2"
            points="32,80 42,80 42,58 64,58 64,80 76,80 76,68 92,68 92,80 106,80 106,50 128,50 128,80 140,80 140,68 156,68 156,80 170,80 170,42 192,42 192,80 204,80 204,68 220,68 220,80 234,80 234,34 256,34 256,80 268,80 268,68 284,68 284,80 300,80"/>
          <text x="53" y="54" text-anchor="middle" font-size="8" font-weight="700" fill="#6d28d9">P1</text>
          <text x="84" y="65" text-anchor="middle" font-size="7.5" fill="#0d9488">V</text>
          <text x="117" y="46" text-anchor="middle" font-size="8" font-weight="700" fill="#6d28d9">P2</text>
          <text x="148" y="65" text-anchor="middle" font-size="7.5" fill="#0d9488">V</text>
          <text x="181" y="38" text-anchor="middle" font-size="8" font-weight="700" fill="#6d28d9">P3</text>
          <text x="212" y="65" text-anchor="middle" font-size="7.5" fill="#0d9488">V</text>
          <text x="245" y="31" text-anchor="middle" font-size="8" font-weight="700" fill="#6d28d9">P4 +ΔV</text>
          <text x="276" y="65" text-anchor="middle" font-size="7.5" fill="#0d9488">V✓</text>

          <rect x="10" y="99" width="150" height="83" rx="6" fill="#f5f3ff" stroke="#a78bfa" stroke-width="1.3"/>
          <text x="85" y="112" text-anchor="middle" font-size="9.5" font-weight="800" fill="#5b21b6">写 0：BL=0V（强电场注入）</text>
          <rect x="30" y="118" width="110" height="15" rx="3" fill="#7c3aed"/>
          <text x="85" y="129" text-anchor="middle" font-size="8.6" font-weight="700" fill="#fff">目标 WL: +18~20V</text>
          <rect x="30" y="136" width="110" height="16" rx="3" fill="#ede9fe" stroke="#7c3aed"/>
          <text x="85" y="147.5" text-anchor="middle" font-size="8.6" font-weight="800" fill="#5b21b6">CTF 俘获层（e⁻ 进驻）</text>
          <rect x="30" y="160" width="110" height="16" rx="3" fill="#e2e8f0" stroke="#64748b"/>
          <text x="85" y="171" text-anchor="middle" font-size="8.5" font-weight="700" fill="#334155">沟道 0V（电子源）</text>
          <line x1="65" y1="160" x2="65" y2="152" stroke="#7c3aed" stroke-width="2" marker-end="url(#arPurp)"/>
          <line x1="105" y1="160" x2="105" y2="152" stroke="#7c3aed" stroke-width="2" marker-end="url(#arPurp)"/>

          <rect x="170" y="99" width="150" height="83" rx="6" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
          <text x="245" y="112" text-anchor="middle" font-size="9.5" font-weight="800" fill="#334155">保 1：BL=VDD（写禁止）</text>
          <rect x="190" y="118" width="110" height="15" rx="3" fill="#7c3aed"/>
          <text x="245" y="129" text-anchor="middle" font-size="8.6" font-weight="700" fill="#fff">目标 WL: +18~20V</text>
          <rect x="190" y="136" width="110" height="16" rx="3" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="2,2"/>
          <text x="245" y="147.5" text-anchor="middle" font-size="8.6" font-weight="700" fill="#64748b">无电子隧穿（保持 1）</text>
          <rect x="190" y="160" width="110" height="16" rx="3" fill="#fef3c7" stroke="#d97706"/>
          <text x="245" y="171" text-anchor="middle" font-size="8.4" font-weight="700" fill="#92400e">沟道自升压 ~8V（阻断）</text>
        </svg>
      </div>
      <div class="c-body">
        <div class="step"><span class="step-num">Step 1 仅限 1→0：</span>编程只能把电子“灌进”水杯（1 变 0），无法把 0 变回 1；目标 Page 写前必须为空白擦除态。</div>
        <div class="step"><span class="step-num">Step 2 量子隧穿注入：</span>目标 WL 施 15–20V 高压；需写 0 的 BL 拉至 0V 触发 FN 隧穿注入电子，保 1 的 BL 升压实现沟道自升压禁止注入。</div>
        <div class="step"><span class="step-num">Step 3 脉冲-校验循环：</span>为防电子灌过头，须用 ISPP 逐级加压并每步校验（Verify），导致 TLC/QLC 写耗时长达 0.6–3 ms！</div>
        <div class="key-box">物理限制：不能原地把 0 改回 1 → 想改写旧数据，必须先整块擦除或“异地写到新页”！</div>
      </div>
    </div>

    <!-- PANEL 3: ERASE -->
    <div class="card c-erase">
      <div class="c-head">
        <div class="c-title">③ 怎么擦（Erase）</div>
        <div class="c-meta">按整 Block · 3–10 ms</div>
      </div>
      <div class="c-svg">
        <svg viewBox="0 0 330 190" width="100%" height="186" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arOrg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
            </marker>
          </defs>
          <rect x="12" y="8" width="306" height="174" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
          <text x="165" y="23" text-anchor="middle" font-size="10.2" font-weight="800" fill="#92400e">整块 Block 反向 20V 高压抽离全部电子（全员重置为 1）</text>

          <rect x="28" y="31" width="274" height="21" rx="4" fill="#334155"/>
          <text x="165" y="45" text-anchor="middle" font-size="9.4" font-weight="800" fill="#ffffff">该 Block 全部 WL 0 ~ WL M 统一接地（0 V）</text>

          <g fill="#fef3c7" stroke="#d97706" stroke-width="1.3">
            <rect x="32" y="59" width="78" height="30" rx="4"/>
            <rect x="126" y="59" width="78" height="30" rx="4"/>
            <rect x="220" y="59" width="78" height="30" rx="4"/>
          </g>
          <g text-anchor="middle" font-size="8.6" font-weight="800" fill="#92400e">
            <text x="71" y="71.5">Page 0 CTF</text><text x="71" y="83.5" fill="#dc2626">e⁻ 向下抽离</text>
            <text x="165" y="71.5">Page 1 CTF</text><text x="165" y="83.5" fill="#dc2626">e⁻ 向下抽离</text>
            <text x="259" y="71.5">Page K CTF</text><text x="259" y="83.5" fill="#dc2626">e⁻ 向下抽离</text>
          </g>

          <!-- Clean short arrows ABOVE and BELOW oxide band so text is NEVER crossed -->
          <line x1="71" y1="89" x2="71" y2="100" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>
          <line x1="165" y1="89" x2="165" y2="100" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>
          <line x1="259" y1="89" x2="259" y2="100" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>

          <!-- Tunneling Oxide Layer (crisp readable text!) -->
          <rect x="28" y="102" width="274" height="17" rx="3" fill="#fee2e2" stroke="#ef4444" stroke-width="1.1"/>
          <text x="165" y="113.5" text-anchor="middle" font-size="8.6" font-weight="800" fill="#991b1b">~7–9 nm 极薄隧穿氧化层（每次 20V 擦写累积永久陷阱损伤！）</text>

          <line x1="71" y1="119" x2="71" y2="130" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>
          <line x1="165" y1="119" x2="165" y2="130" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>
          <line x1="259" y1="119" x2="259" y2="130" stroke="#d97706" stroke-width="2.2" marker-end="url(#arOrg)"/>

          <!-- Common Substrate +20V -->
          <rect x="28" y="132" width="274" height="25" rx="5" fill="#d97706"/>
          <text x="165" y="148" text-anchor="middle" font-size="10.1" font-weight="800" fill="#ffffff">共享硅衬底 / 沟道施加反向高压 +20 V（Vera）</text>

          <text x="165" y="173" text-anchor="middle" font-size="9.4" font-weight="800" fill="#b45309">Erase-Verify 通过 → 整块 16–64 MB 全员归“1”待写</text>
        </svg>
      </div>
      <div class="c-body">
        <div class="step"><span class="step-num">Step 1 反向高压抽电子：</span>将整个 Block 内所有字线统一接地（0V），在整块共享的基底/沟道施加 <b>+20V 反向高压</b>。</div>
        <div class="step"><span class="step-num">Step 2 整块清空归 1：</span>在强反向电场下，上千个 Page 中全部 Cell 的电子集体反向隧穿回沟道，整体复位为逻辑全 <b>1</b>。</div>
        <div class="step"><span class="step-num">Step 3 擦除校验：</span>验证整块 Vth 均回落至安全擦除分布，耗时高达 <b>3–10 ms</b>（比读慢 100 倍！）。</div>
        <div class="key-box">双重大代价：① 必须先搬走块内有效页才能擦（GC 写放大）；② 高压反复冲击氧化层导致 P/E 寿命耗竭！</div>
      </div>
    </div>
  </div>

  <div class="asym-bar">
    <div class="asym-item"><span class="dot" style="background:#2563eb"></span> 读（Read）：16 KB Page · 40–100 µs（基准 1×）</div>
    <div class="asym-item"><span class="dot" style="background:#7c3aed"></span> 写（Program）：16 KB Page · 0.4–3.0 ms（慢 10–30×，仅 1→0）</div>
    <div class="asym-item"><span class="dot" style="background:#d97706"></span> 擦（Erase）：16–64 MB Block · 3–10 ms（慢 100×，粒度粗 1,000–4,000×）</div>
  </div>
</body>
</html>"""

def render(html_str, out_name):
    html_path = os.path.join(SCRATCH, out_name.replace(".png", ".html"))
    png_path = os.path.join(SCRATCH, out_name)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_str)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1120, "height": 600}, device_scale_factor=2)
        page.goto(f"file://{html_path}", wait_until="networkidle")
        box = page.evaluate("() => ({w: document.body.scrollWidth, h: document.body.scrollHeight})")
        page.set_viewport_size({"width": 1120, "height": box["h"]})
        page.screenshot(path=png_path, full_page=True)
        b.close()
    print(f"Rendered {out_name}: 1120x{box['h']} (@2x)")

if __name__ == "__main__":
    render(FIG3_HTML, "survey_fig3_nand_hierarchy.png")
    render(FIG4_HTML, "survey_fig4_nand_rwe_ops.png")
