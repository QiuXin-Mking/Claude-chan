# Claude 娘 · PCB 黑金艺术板

把社区二创角色「Claude 娘」（ZipZipPipe 版）转成 **黑阻焊 + 沉金 + 白丝印** 装饰 PCB 的图案工程。

**当前版本：v1.0**（2026-11-28） · 标签 `v1.0`

![v1.0 预览](PREVIEW-claude-bold-fixed.png)

---

## v1.0 交付文件

| 文件 | 层 | 说明 |
|---|---|---|
| `GOLD-claude-bold-fixed.svg` | 沉金层 | 矢量贝塞尔路径，664 个子路径，缩放无损、边缘平滑 |
| `ELEMENTS-claude-bold.png` | 白丝印层 | 2494×4994，严格 0/255，文字/边框/仪表 UI |
| `PREVIEW-claude-bold-fixed.png` | 预览 | 黑底 + 金图 + 白丝印的合成效果 |
| `INK-claude-bold-fixed.png` | 中间层 | 二值化人物遮罩（0=墨，255=空），SVG 的源 |
| `claude-lineart-solo.png` | 线稿单图 | 纯人物白底黑线，2253×3360，无 UI/板框 |
| `claude-lineart-solo.svg` | 线稿矢量单图 | 上面单图的矢量版，裁 viewBox 后缩放无损 |
| `PREVIEW-claude-main.png` | 纯主图预览 | 去掉全部 UI 子元素，人物放大 1.081 倍居中，只剩黑底金图 |
| `GOLD-claude-main.svg` | 纯主图金层 | 上面纯主图对应的矢量沉金层 |

**画布**：2494 × 4994 px ↔ 49.87 × 99.87 mm，约 50 px/mm。
**极性**：人物层与丝印层均为黑=有效图形、白=空。

## 场景背景实验（替换星芒花纹）

不再使用平铺星芒，改用 AI 生成的雨后屋顶场景：云层、月亮、城市天际线、围栏与积水反光。裁掉底部水印后转成两层沉金底图，中央留空给人物，背景压暗不与人物抢层次。

| 文件 | 层 | 说明 |
|---|---|---|
| `BG-claude-scene-line.png` | 沉金背景线 | 2494×4994，严格 0/255，场景轮廓与反光细线，约 5px 线宽 |
| `BG-claude-scene-block.png` | 沉金背景块 | 2494×4994，严格 0/255，云层与地面大面积暗块 |
| `PREVIEW-claude-scene-main.png` | 预览 | 场景背景 + 亮金人物，无丝印组件 |
| `PREVIEW-claude-scene.png` | 预览 | 上面再加白丝印梗组件 |
| `gen_background_scene.py` | 脚本 | 从 AI 场景图确定性生成上述层与预览 |

复现：`python gen_background_scene.py`。源图在 `assets/generated/Vertical_monochrome_anime_back_2026-11-30T01-23-54.png`，因版权原因未纳入仓库。

## 带脚主图（全身版）

在 v1.0 bold 参数不变的前提下，把人物裁切从 `y=0..1410` 扩到完整 `y=0..1536`，保留靴子；同时把 bold→bold-fixed 的嘴角补线 diff 原样贴回，五官不倒退。

| 文件 | 层 | 说明 |
|---|---|---|
| `INK-claude-main-feet.png` | 中间层 | 严格 0/255 的带脚人物遮罩，人物 2400×3600，bbox 到 y=4019 |
| `GOLD-claude-main-feet.svg` | 沉金层 | 702 个路径合并到同一 `<path>`，evenodd 挖孔，矢量无损 |
| `PREVIEW-claude-main-feet.png` | 预览 | 纯黑底 + 亮金带脚人物 |
| `PREVIEW-claude-scene-feet-main.png` | 预览 | 场景背景 + 带脚人物，无丝印组件 |
| `PREVIEW-claude-scene-feet.png` | 预览 | 上面再加白丝印梗组件 |
| `make_main_feet.py` | 脚本 | 从源图确定性生成上述层与预览 |

复现：`python make_main_feet.py`。它与 `PREVIEW-claude-main.png`（半身）并存，未覆盖 v1.0。

打样时把 `GOLD-*.svg` 作为沉金图形导入 EDA，`ELEMENTS-*.png` 作为白丝印图形；`PREVIEW-*` 只用于沟通，不是生产层。

---

## v1.0 是怎么来的

主图定稿走了四步，每一步都是为了解决上一版的具体缺陷：

1. **图生图保角色**：用原图作 `image1` + `input_fidelity=high`，避免纯文字生成把人物画成泛化形象。
2. **粗线条 + 大块面**：prompt 明确「头发用大块面和粗曲线、禁止细发丝/网点/排线」，从源头消除放大后断成毛刺的细线。
3. **实心沉金阴影**：头发内层、裙摆深褶皱、披风下摆用大面积实心黑块，正好对应 PCB 的全沉金工艺，也避开二值化噪点。
4. **矢量化**：`vectorize.py` 用 potrace 把人物遮罩拟合成贝塞尔曲线，边缘平滑、任意缩放无锯齿；五官处只补了嘴巴的一处断线。

与早期版本相比：路径数从木刻版的 1163 降到 664（碎毛刺减少约 43%），矢量回渲与位图形状保真度 IoU≈0.985。

## 与其它版本的关系

仓库根目录保留了全部探索版本，便于回溯：

| 版本 | 文件后缀 | 状态 |
|---|---|---|
| 早期二值化实验 | `-claude`, `-claude-v2` | 面部糊/锯齿，弃用 |
| 半身放大版 | `-claude-half` | 细节多但排线噪点明显 |
| 图生图干净版 | `-claude-clean` | 无噪点但偏单薄 |
| 木刻实心块版 | `-claude-wood` | 沉金块强但发丝毛刺多 |
| **粗线条矢量版** | `-claude-bold(-fixed)` | **v1.0 定稿** |

完整版本谱系见 `VERSIONS.md`，二值化踩坑记录见 `BINARIZATION_GUIDE.md`，提示词方法见 `LINEART_PROMPT_GUIDE.md`。

## 复现

```bash
python -m pip install pillow numpy scipy potracer resvg-py

python prepare_claude_bold.py     # 源图 → 二值化人物遮罩
python compose_claude_bold.py     # 绘制丝印 UI + 位图预览
python vectorize.py bold          # 遮罩 → SVG + 矢量预览
```

`vectorize.py` 支持传入其它版本后缀（如 `wood`），会生成对应的 `GOLD-*` 与 `PREVIEW-*-vector.png`。
注意：源文件 `assets/generated/` 与 `assets/candidates/` 因版权原因未纳入仓库，复现需要自备同尺寸输入图。

## 打样前检查

v1.0 尚未做 DFM 线宽审计。实心块本身工艺最稳，但眼睛、睫毛、花朵纹样处仍有细线，建议先按板厂最小线宽/间距跑一遍检查再下单。

## 版权与授权

见 `NOTICE.md`。**本仓库内容仅供个人非商用技术交流**；Claude 娘是社区二创形象，原画版权归画师所有，Claude / Anthropic 商标归 Anthropic 所有。
