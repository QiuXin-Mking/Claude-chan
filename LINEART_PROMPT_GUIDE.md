# AI 生成 PCB 线稿：有效提示词梳理

"画一张线稿"这种简单要求达不到效果——模型会把"线稿"理解成带阴影、带排线、带网点、带灰度的漫画页，出来的不是能直接二值化的纯描线图。另外，**纯文字生成只保证线稿质感，人物会是泛化形象、不像原角色**；要像原角色必须用图生图。下面是从实践中提炼的方法。

想要带阴影/明暗层次的版本，见 **`SHADING_GUIDE.md`**——核心是把否定清单里的 `NO shading` 换成明确的 screentone 要求。

## 〇、两条路线：先选对再写提示词

| 路线 | 怎么做 | 线稿质感 | 人物像不像原角色 |
|---|---|---|---|
| **纯文字生成** | 只写提示词，不传图 | 可控、干净 | **不像**，是泛化形象 |
| **图生图** | `image1` 传原图 + `input_fidelity=high` + 转线稿提示词 | 可控、干净 | **像**，保留原人物长相/服装/姿势 |

**结论**：只要你有原角色参考图（截图、立绘、原画），一律走图生图。纯文字生成只适合"我要一个泛化的某类角色"、不在乎具体长相的场景。

图生图提示词要点：开头用 `Convert this exact character...`、`Keep the SAME character, identical facial features, same hair, same clothes, same pose`、`Preserve the person's likeness and identity exactly` 明确锁定人物身份；后半段照常用第 6 层否定清单 + 第 7 层用途锚定。原图先裁掉字幕/无关背景再传入，效果更干净。

图生图参数：`image1` = 预处理后的参考图，`input_fidelity=high`（高保真，人物更像），`revise=false`，`quality=high`，`size` 按参考图比例选（方形截图用 `1024x1024`，立绘用 `1024x1536`）。

## 一、已验证成功的提示词原文

### 1. 绫波零风格（纯文字生成，`INK-rei-v3.png`）

```
Clean black and white anime line art illustration, pure black continuous ink outlines on a pure white background, manga lineart style. A serene young female pilot with short silver-white hair and red eyes, wearing a tight futuristic plugsuit with a high collar and interface headgear, upper body portrait, calm expression. Crisp confident continuous strokes, clean even line weight, NO shading, NO gradients, NO grayscale, NO tone, NO color, NO cross-hatching, no background scenery. Simple elegant outline drawing suitable for tracing, high contrast, centered composition with clear margins.
```

### 2. 凤凰院凶真风格（**图生图**，`INK-okabe-v3.png`）

```
Convert this exact character into a clean black and white line art illustration. Keep the SAME character, identical facial features, same messy dark hair, same dark buttoned jacket, same shouting expression and same raised-hands pose. Preserve the person's likeness and identity exactly. Render as pure black continuous ink outlines on a pure white background, manga lineart style, crisp confident continuous strokes, clean even line weight. NO shading, NO gradients, NO grayscale, NO tone, NO color, NO cross-hatching, no background scenery, no text, no subtitles. Simple elegant outline drawing suitable for tracing, centered composition.
```

生成参数（两者一致的部分）：

| 参数 | 值 | 作用 |
|---|---|---|
| `size` | `1024x1536` / `1024x1024` | 立绘用竖版，方形截图用方形 |
| `quality` | `high` | 线条细节更完整 |
| `background` | `opaque` | 保证纯白底，不透明 |
| `revise` | `false` | **关键**：禁止模型自行改写提示词、添加它认为"好看"的元素 |
| `image1` | 参考图路径 | **图生图专用**：传入原角色图 |
| `input_fidelity` | `high` | **图生图专用**：高保真，人物更像原图 |

## 二、为什么简单要求不行

| 简单要求的问题 | 本提示词的对策 |
|---|---|
| "线稿"太宽泛，模型会脑补成完整漫画页 | 开头就锁定 `Clean black and white anime line art illustration` + `pure black continuous ink outlines on a pure white background`，并在结尾再次强调 `outline drawing suitable for tracing` |
| 模型默认爱加阴影、网点、排线美化画面 | 用一串显式否定 `NO shading, NO gradients, NO grayscale, NO tone, NO color, NO cross-hatching` 逐项堵死 |
| 线条可能断断续续、粗细不匀 | `Crisp confident continuous strokes, clean even line weight` 明确要求连续、均匀 |
| 背景可能混入场景/文字 | `no background scenery, no text, no subtitles` |
| 模型会"优化"你的提示词 | `revise=false` 关闭改写 |

 negate 清单里的每一项都对应一个模型常见的"自作主张"，缺一项就可能漏出对应的杂质。

## 三、提示词结构（7 层公式）

把上面两条原文对齐，可以看出固定的 7 段结构：

| 层 | 内容 | 示例（英文原文用引号内） |
|---|---|---|
| 1 | 媒介声明 | "Clean black and white anime line art illustration," |
| 2 | 核心约束（前置） | "pure black continuous ink outlines on a pure white background," |
| 3 | 风格标签 | "manga lineart style." / "high-contrast anime lineart style." |
| 4 | 主体描述 | 外貌 + 服装 + 表情 + 姿势 + 构图（见下方"主体描述模板"） |
| 5 | 线条质量 | "Crisp confident continuous strokes, clean even line weight," |
| 6 | 否定清单 | "NO shading, NO gradients, NO grayscale, NO tone, NO color, NO cross-hatching, no background scenery, no text, no subtitles." |
| 7 | 用途锚定 + 构图 | "Simple elegant outline drawing suitable for tracing, high contrast, centered composition with clear margins." |

**顺序有讲究**：核心约束（第 2 层）放在最前面，用途锚定（第 7 层）放在最后——首尾都强调"纯线条描稿"，中间夹主体描述，模型不易跑偏。

## 四、可复用模板

填空即可（主体描述按角色改，其余保持不变）：

```
Clean black and white anime line art illustration, pure black continuous ink outlines on a pure white background, high-contrast manga lineart style. [主体：外貌 + 服装 + 表情 + 姿势 + 构图]. Crisp confident continuous strokes, clean even line weight, NO shading, NO gradients, NO grayscale, NO tone, NO color, NO cross-hatching, no background scenery, no text, no subtitles. Simple elegant outline drawing suitable for tracing, high contrast, centered composition with clear margins.
```

### 主体描述模板

```
A/[anime character description], [hair/eyes], wearing [clothing with distinctive details], [expression], [pose/action], [composition type], upper body portrait.
```

要点：
- **服装写具体细节**（high collar / buttons / interface headgear / plugsuit），这会让线条有结构感，出来更像正经线稿。
- **姿势写动作而非静态**（both hands raised... fingers spread / shouting），动态姿势更有版画张力。
- **限定 `upper body portrait`**，避免全身小人缩小后线条太细。

### 反例（不要这样写）

```
画一个动漫人物的线稿，黑白风格。
```
→ 模型会补阴影、排线、背景、灰阶，出来是漫画插画而不是能二值化的纯线稿。

## 五、生成后处理同样关键

提示词决定线条质量，后处理决定能不能进 `pcb_art.py`：

```
阈值二值化(threshold≈210) → 裁掉底部 AI 水印 → 最近邻放大到画布宽度 → 配准到 2494×4994 → 严格 0/255 校验
```

两个坑（已踩过）：

1. **不能用 LANCZOS 缩放**——会把细线插值成灰点，线条断成虚线。必须用 `Image.NEAREST`。
2. **不能用闭运算（膨胀+腐蚀）补线**——会把细线整个吃掉。如果线条连续就不做形态学操作。

对应脚本：`prepare_v3.py`（绫波零）、`prepare_okabe_v2.py`（凶真），可直接复用改源图路径。

## 六、已知局限

- **衣服可能出现大面积实心黑块**（凶真版就有），PCB 上是整片实心沉金。若想避免，在否定清单里加 `no filled black areas, outline only, no solid dark regions`。
- **水印**：生成图底部可能有 AI 标识，后处理裁掉底部约 90px。
- **积分成本**：每张约 5-10 积分，改提示词重生成会计费。

## 七、复用流程

1. 用第四节模板写提示词 → 生成（输出目录 `assets/generated/`）。
2. 看图：线条是否连续、有无阴影/水印/背景。
3. 不满意 → 针对性加否定项或改主体描述，重新生成（计费）。
4. 满意 → 复制 `prepare_v3.py` 改源图路径 → 二值化配准。
5. 复制 `compose_v3.py` 或 `compose_okabe.py` 调整元素布局 → 合成预览。
6. 严格 0/255 校验 → 进 `pcb_art.py split`。

所有版本均非官方、非商用，版权声明见 `SOURCES.md`。
