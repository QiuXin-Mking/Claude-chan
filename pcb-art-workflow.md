# PCB 艺术板：从图片到生产图层的可复用流程

> 适用对象：把单色人物/图案做成黑阻焊 + 沉金 + 白丝印效果的装饰 PCB。
> 核心认知：**工具不生成线稿**。人物单色稿由人工完成，脚本只做二值化、分层、审计和矢量导出。任何"照片一键转线稿"的期待都不适用于这套流程。
> 方法来源：`observer0703/-kurisu-enig-pcb` v1.0.0 的 `tools/`、`docs/` 与仓库 README。

---

## 0. 流程总览

```
人工单色线稿 → 显式二值化 → 人工圈选沉金 ROI → split 分层
    → audit 栅格审计 → （可选 transfer/compare 微调）→ preview 配色预览
    → mask_svg 像素边界导出 → verify_svg 回渲校验
    → 导入 EDA → DRC → Gerber → 工厂 DFM → 打样
```

**三条不可妥协的原则**

1. **人工决定语义**：哪些区域是金色、哪些是白墨，由人眼审核，脚本不做图像识别。
2. **禁止隐式变换**：不自动缩放、不自动猜阈值、不自动翻转底层、不静默覆盖已有输出。
3. **预览不是生产层**：配色预览和 SVG 只用于沟通与核对，最终以 EDA 工程导出的 Gerber 为准。

---

## 1. 环境与目录准备

### 1.1 依赖

Python 3.10+，依赖见 `tools/requirements.txt`（numpy、Pillow 等，以文件实际内容为准）。可选 Node.js + Sharp/librsvg 用于 SVG 回渲校验。

```bash
python -m pip install -r tools/requirements.txt
```

若 Sharp 不在默认模块路径，用环境变量指定：

```bash
export PCB_ART_SHARP_PATH=/path/to/existing/sharp
```

### 1.2 建议目录结构

```text
project/
  tools/                    # 从原项目复制 pcb_art.py、mask_svg.py、verify_svg.cjs
  art/                      # 人工线稿（彩色/灰度原稿，不进生产层）
  roi/                      # 人工圈选的沉金区域 mask（黑白 PNG）
  hardware/
    layers/                 # 六个生产图层 PNG + SVG
    mechanical/             # board-outline.dxf、solid-board-mask.png
    project/                # EDA 工程
  work/                     # 中间输出；每次用新版本名，禁止覆盖
  images/                   # 配色预览
```

`pcb_art.py` 的 `new_path()` 会对已存在文件直接报错，因此所有输出必须换新目录或新文件名。这是刻意的版本保护，不要绕过。

---

## 2. 确定画布与工艺规格

在动笔之前先锁定以下参数，后续所有图层必须共用同一画布：

| 项目 | 本项目实例值 | 说明 |
|---|---|---|
| 画布像素 | 2494 × 4994 px | 所有六个 PNG 必须完全一致 |
| 成品尺寸 | 49.87 × 99.87 mm | 约 50 px/mm，SVG 按此声明物理尺寸 |
| 板材 / 层数 | FR-4 / 2 层 | "六图层"是六个文件，不是六层板 |
| 板厚 / 铜厚 | 1.6 mm / 1 oz | 按工厂能力确认 |
| 阻焊 / 丝印 | 黑色 / 白色普通丝印 | 编辑器配色 ≠ 实物颜色 |
| 表面处理 | 沉金 ENIG | 露铜区域呈金色 |
| 机械件 | ⌀3.56 mm 圆孔 ×2；24.13 × 2.832 mm 长圆槽 | 见 `board-outline.dxf` |

**配色原理**：铜层与阻焊开窗逐像素一致 → 该处阻焊被开窗、露铜后沉金呈金色；丝印层 → 白墨；其余为黑阻焊底色。

---

## 3. 逐步操作

### Step 1 — 人工制作单色线稿

- 从参考图手工整理出单色墨迹稿（线稿/剪影），不要用自动描摹结果直接投产。
- 保留细发丝、文字、日文标题等细节，但在后续审计时重点核查它们。
- 线稿和所有后续 mask 必须放在**同一全板画布**上，坐标不可裁剪、不可平移。
- 原角色素材不随工程发布时注意版权：项目仅对板框、版式、图层处理等原创部分主张权利。

### Step 2 — 显式二值化

```bash
python tools/pcb_art.py binarize art/lineart.png work/INK.png --threshold 128
```

规则：

- 透明像素先合成到白底，再转灰度。
- 灰度 **小于阈值** 的像素成为有效图形（输出为黑）；需要反相时加 `--invert`。
- 必须手动给 `--threshold`，工具不接受省略。
- 结果必须是严格 0/255 二值图；`load_mask()` 遇到彩色或非二值输入会直接拒绝。

### Step 3 — 人工圈选沉金 ROI

- 复制一份 INK，人工把"想做成金色"的区域涂黑，其余留白，保存为 `roi/GOLD_ROI.png`。
- 这一份 mask 完全靠人工审美判断：人物主体、主标题通常选金色；背景纹理、小字通常留给白丝印。
- 工具不会识别人物、文字或形状，ROI 归属错误只能人工发现。

### Step 4 — 拆分为生产图层

```bash
python tools/pcb_art.py split \
  --ink work/INK.png \
  --gold-roi roi/GOLD_ROI.png \
  --remainder silk \
  --out-dir work/v1-split
```

输出（`work/v1-split/`）：

| 文件 | 内容 |
|---|---|
| `COPPER.png` | `ink & roi`，铜层 |
| `MASK_OPEN.png` | 与 COPPER 完全相同，阻焊开窗 |
| `SILK.png` | `ink & ~roi`，丝印层 |
| `split_check.json` | 哈希、合并墨迹差异、`semantic_classification_verified: false` |

检查 `merged_ink_difference_pixels` 必须为 0，即拆分前后"墨迹总和"没有丢失或新增。

### Step 5 — 栅格审计

```bash
python tools/pcb_art.py audit \
  --copper work/v1-split/COPPER.png \
  --opening work/v1-split/MASK_OPEN.png \
  --silk work/v1-split/SILK.png \
  --board hardware/mechanical/solid-board-mask.png \
  --width-mm 49.87 --height-mm 99.87 \
  --require-equal-opening \
  --output work/v1-front-audit.json
```

审计项与判定：

| 检查 | 判定 |
|---|---|
| 铜 == 开窗 | `--require-equal-opening` 下必须完全一致 |
| 丝印 ∩ 露铜 | 必须为 0 像素 |
| 丝印与露铜 8 邻域接触 | 计数记录，需人工评估工艺风险 |
| 开窗无铜 | 必须为 0 像素 |
| 图案越出实体板 / 落入孔槽 | 必须为 0 像素 |

报表字段说明：`bbox_px_exclusive` 是像素边界几何，**不是** EDA 属性坐标；`pixel_pitch_mm` 给出每像素毫米数。报表明确声明：只做栅格检查，不含最小线宽、完整间距、CAD、Gerber 或工厂批准。

### Step 6 — 局部材料迁移（可选）

需要把某块区域从金色改成白墨（或反向）时，不要手工改 PNG，用受控迁移：

```bash
python tools/pcb_art.py transfer \
  --copper work/v1-split/COPPER.png \
  --opening work/v1-split/MASK_OPEN.png \
  --silk work/v1-split/SILK.png \
  --roi roi/REVIEW_ROI.png \
  --direction copper-to-silk \
  --protected roi/PROTECTED.png \
  --out-dir work/v2-transfer
```

前置条件：铜/开窗必须 1:1、当前无重叠。迁移后断言 `merged_ink_difference_pixels`、`material_changes_outside_roi`、`overlap_pixels` 均为 0。

迁移前后对比：

```bash
python tools/pcb_art.py compare \
  --before-copper work/v1-split/COPPER.png \
  --before-silk work/v1-split/SILK.png \
  --after-copper work/v2-transfer/COPPER.png \
  --after-silk work/v2-transfer/SILK.png \
  --allowed roi/REVIEW_ROI.png \
  --protected roi/PROTECTED.png \
  --output work/v2-compare.json
```

`changed_outside_allowed_pixels` 或 `changed_protected_pixels` 非零会返回退出码 2。

### Step 7 — 配色预览

```bash
python tools/pcb_art.py preview \
  --copper work/v2-transfer/COPPER.png \
  --opening work/v2-transfer/MASK_OPEN.png \
  --silk work/v2-transfer/SILK.png \
  --board hardware/mechanical/solid-board-mask.png \
  --output images/front-preview.png \
  --board-color '#111410' --gold-color '#d8b86e' --silk-color '#ffffff'
```

背面需要"从背面阅读"的预览时加 `--back-readable`，它会把整张图（含孔）一起镜像；**绝不**用它去改生产 mask。

### Step 8 — 像素边界 SVG 导出

```bash
python tools/mask_svg.py work/v2-transfer/COPPER.png hardware/layers/F_Cu.svg \
  --width-mm 49.87 --height-mm 99.87 \
  --report work/F_Cu-svg-check.json
```

导出策略：

- 沿像素边界提取闭合轮廓，保留孤岛和孔洞。
- 只删除共线顶点，**不平滑、不过滤小特征**。
- SVG 声明物理尺寸为 49.87 × 99.87 mm，viewBox 对应原像素画布。
- 报表的 `external_renderer_verified` 默认是 `false`，必须靠下一步独立验证。

### Step 9 — 回渲校验

```bash
node tools/verify_svg.cjs hardware/layers/F_Cu.svg work/v2-transfer/COPPER.png work/F_Cu-roundtrip.json
```

在源分辨率下把 SVG 重新栅格化并逐像素对比，`binary_difference_pixels` 必须为 0。该检查只证明"二值图像等价"，不证明 EDA 导入或制造可行。

### Step 10 — 导入 EDA、DRC、Gerber

1. 优先导入完整 `.epro` / `.epro2` 工程，保留图层、尺寸和镜像设置。
2. 3D 预览核对文字阅读方向、孔槽贯通、正反面图案。
3. 跑原生 DRC，逐项核查细线、露铜、丝印与板边/槽边间距。
4. 导出 Gerber ZIP，在 Gerber 查看器或工厂 DFM 中复查六层、板框、钻孔。
5. **不要**用配色预览或 SVG 代替 Gerber 验收；仓库本身也可以不含最终 Gerber。

### Step 11 — 打包交付

```bash
python tools/pcb_art.py pack hardware work/release-v1.zip
```

生成带 `MANIFEST.sha256.json` 的压缩包，脚本会校验 CRC 与每个文件的 SHA-256。输出包不能放在被打包目录内部。

---

## 4. 六个图层与坐标约定

| 文件前缀 | EDA 图层 | 含义 |
|---|---|---|
| `F_Cu` / `B_Cu` | 顶层/底层铜 | 金色图案 |
| `F_Mask` / `B_Mask` | 顶层/底层阻焊层 | 开窗，与对应铜层逐像素相同 |
| `F_Silkscreen` / `B_Silkscreen` | 顶层/底层丝印层 | 白墨图案 |

- 背面生产层存放在**共同顶视板坐标**中，直接看文字会镜像，这是正常的；不要"顺手"翻转底层文件。
- 手工导入 PNG 时，EDA 可能自动裁白边，导致各层包围盒和起点不一致。导入后必须在同一板框中检查实际叠合。
- SVG 从 PNG 像素边界导出，EDA 再次描摹后可能存在细微差异，完整工程中的轮廓与 PNG 素材不是逐字节相同的对象。

---

## 5. 参考基线（本项目实测值）

可作为自检参照，不要直接当作通用阈值：

| 指标 | 数值 |
|---|---|
| 铜 / 开窗 | 逐像素相同（SHA-256 一致） |
| 丝印 ∩ 露铜 | 0 px |
| 板外 / 孔内图案 | 0 px |
| 六份 SVG 回渲差异 | 0 px |
| 轮廓数 | F_Cu 582、F_Silk 1141、B_Cu 194、B_Silk 218 |
| 正面日文标题 | 已从丝印移入铜 + 开窗，呈沉金 |
| 发布时未做 | 原生 3D、DRC、最终 Gerber 验证 |

---

## 6. 避坑清单

- [ ] 阈值是手给的，不要指望脚本自动选。
- [ ] 所有 mask 画布尺寸一致；`same_grid()` 拒绝自动缩放。
- [ ] ROI 必须人工目检；脚本不认识人物和文字。
- [ ] 铜与开窗必须 1:1，否则沉金区域不会正确露出。
- [ ] 丝印不要压在露铜上，含 8 邻域接触也要评估。
- [ ] 图案不能进入孔槽或跑出板框，用实体板 mask 检查。
- [ ] 背面不要统一翻转；镜像预览只用于看图。
- [ ] 每次输出换新版本名；脚本拒绝覆盖。
- [ ] 预览图不是生产层；SVG 不等于 Gerber。
- [ ] 细发丝、小字、金白相邻边界要人工和工厂双重确认。
- [ ] 角色 IP 授权与原创部分分开声明，同人作品不要误用许可。

---

## 7. 常用命令速查

```bash
python tools/pcb_art.py binarize <in> <out> --threshold N [--invert]
python tools/pcb_art.py split --ink <mask> --gold-roi <mask> --remainder silk --out-dir <dir>
python tools/pcb_art.py audit --copper <m> --opening <m> --silk <m> [--board <m>] \
  --width-mm W --height-mm H [--require-equal-opening] --output <json>
python tools/pcb_art.py transfer --copper <m> --opening <m> --silk <m> --roi <m> \
  --direction copper-to-silk|silk-to-copper [--protected <m>] --out-dir <dir>
python tools/pcb_art.py compare --before-copper <m> --before-silk <m> \
  --after-copper <m> --after-silk <m> [--allowed <m>] [--protected <m>] --output <json>
python tools/pcb_art.py preview --copper <m> --opening <m> --silk <m> --board <m> \
  --output <png> [--back-readable] [--board-color HEX] [--gold-color HEX] [--silk-color HEX]
python tools/mask_svg.py <mask.png> <out.svg> --width-mm W --height-mm H [--report <json>]
node tools/verify_svg.cjs <out.svg> <reference.png> <report.json>
python tools/pcb_art.py pack <staging-dir> <output.zip>
```

各工具 `--help` 与源文件开头注释是最终依据；参数或工艺能力随厂家和版本变化，投产前重新确认。
