# 如何让 PCB 艺术板"细腻"：对照原版的拆解

用户反馈 v5 块面版"不够细腻，比起原版差了很多"。把原版（`assets/candidates/orig-front.png`，牧濑红莉栖）和 v5 放在一起对照，找到细腻感的两个真正来源，v6 按这两点重做。

## 一、细腻感的来源（对照原版得出）

| 维度 | 原版做法 | v5 块面版的问题 |
|---|---|---|
| **人物线稿** | 发丝一根根平行细线、衣服细褶皱、五官精确线条——是"密集的连续线"，不是色块 | 大块实心金色剪影，人物内部几乎无线条，像填空游戏 |
| **信息密度** | 数字屏、圆形仪表、日文竖排、条形码、波形图、设备图标、信息表塞满留白，整个画面是"满"的 | 只有 10 个大图标散在留白区，大量空黑底 |
| **材质分工** | 人物走金色线稿，UI 文字/框线走白丝印，两种材质叠出层次 | 元素虽是白丝印，但种类太少、尺寸太小 |

**结论**：细腻 ≠ 更细的线，而是 **线条密度 + 信息密度**。两个都到位，观感才接近原版。

## 二、人物：精细排线提示词

关键是把 v5 的 `NO fine hatching` 反过来——要排线，但要**中等粗细、清晰可见**的排线，不是细小点阵。

### 已验证提示词（v6，`INK-okabe-detailed.png`）

```
Convert this exact character into a highly detailed manga line art illustration
with intricate linework. Keep the SAME character, identical facial features,
same messy dark hair, same dark buttoned jacket, same shouting expression and
same raised-hands pose. Preserve the person's likeness and identity exactly.
Render with rich fine detail: draw individual hair strands as clean parallel
lines, detailed clothing folds, collar and button details, expressive face
with precise eye lines. Add classic manga shading using clearly visible
MEDIUM-WIDTH parallel hatching lines in the shadow areas under the arms, on
clothing folds and in the hair - the hatch lines must be bold enough to see,
like a woodcut engraving, NOT tiny dots. Pure black ink lines on a pure white
background, crisp confident continuous strokes, high contrast. NO smooth
gradients, NO gray wash, NO airbrush, NO halftone dots, NO fine cross-hatching,
NO solid black blobs, NO color, no background scenery, no text, no subtitles.
Highly intricate delicate linework suitable for tracing, centered composition.
```

参数：`image1` = 裁掉字幕的原截图，`input_fidelity=high`，`revise=false`，`size=1024x1536`。

### 三个要点

1. **`draw individual hair strands as clean parallel lines`** — 明确要求"一根根发丝"，否则模型只画轮廓。
2. **`MEDIUM-WIDTH parallel hatching ... like a woodcut engraving, NOT tiny dots`** — 要排线但锁住粗细，避免退化成印不出的细网点。
3. **`NO solid black blobs`** — 防止模型退回 v5 那种大实心色块。

## 三、排版：程序化高密度 UI（`compose_hd.py`）

原版的信息密度靠几十个元素堆出来。这些**全部用 PIL 程序绘制**，不消耗积分、可精确控制位置和线宽。

### 元素清单（按原版结构映射到 EVA 主题）

| 区域 | 原版 | v6 实现 |
|---|---|---|
| 顶部左 | SCIENCE ADVENTURE SERIES | NERV 圆标 + HUMAN INSTRUMENTALITY SERIES |
| 顶部中 | 七段数码 DIVERGENCE METER | **手工七段数码管** SYNC RATE 400.0% |
| 顶部右 | 圆形仪表盘 | 同心圆雷达 + 24 格刻度 + 指针 |
| 左侧竖排 | STEINS;GATE 大字 | EVANGELION 旋转 90° 大字 |
| 左侧设备列 | Future Gadget 显示器三连 | MAGI / AT FIELD / LCL LINK 三屏（柱状图+波形） |
| 左侧下 | 猫玩偶 + 条码 | 使徒标记 + 条码 |
| 右上竖排 | 日文竖排标语 | 使徒迎撃作戦 |
| 底部标题 | 残酷な天使のテーゼ | 残酷な天使のテーゼ（msgothic.ttc） |
| 底部信息框 | Lab Member 表 | LCL // PILOT REGISTRY 七行信息表 |
| 底部右 | 签名 + 波形 + WORLD LINE | NERV 斜体签名 + 波形 + COMMAND LINE |

### 实现要点

- **七段数码管要手画**：用普通粗体字写数字不像仪表；`SEG` 字典定义 0-9 的 7 个段，逐段画线，段宽 9px。
- **日文字体用 `msgothic.ttc`**：`msyhbd.ttc` 粗体渲染假名会出方块（实测），换 msgothic 正常。
- **人物偏右留 UI 区**：`prepare_okabe_detailed.py` 把人物放在 `X_OFF=560`，左侧约 560px 给设备堆栈，上下留白给标题/信息框。
- **丝印线宽**：主框线 4-6px、细标注 3px；二值化用 `point(lambda v: 0 if v<128 else 255)` 去抗锯齿。

## 四、工艺权衡（重要）

精细排线带来了观感，但牺牲了工艺稳健性：

| 版本 | 抗 1px 腐蚀的墨比例 | 工艺 |
|---|---|---|
| v5 块面 | 95.3% | 几乎全粗块，最稳 |
| **v6 精细排线** | **48.4%** | 约一半是细线，需过 DFM |
| v4 网点 | 64.9% | 细点印不出，弃用 |

v6 的细排线在 50px/mm 画布上有相当一部分 <3px。做板前：
1. 跑 `pcb_art.py audit` + EDA DRC + 工厂 DFM 线宽检查；
2. 若工厂最小线宽 0.15mm（≈7.5px），需要对人物层做膨胀或删细线；
3. 或者接受"细排线是装饰，印不出也没关系"，但需和工厂确认。

**选择建议**：追求观感/接近原版 → v6；稳妥打板 → v5 块面或 v3 纯线稿。

## 五、复用流程

1. 准备原图（裁字幕/背景）→ 图生图，用上面精细排线提示词 → 得到人物线稿。
2. `prepare_okabe_detailed.py` 改源图路径 → 二值化（阈值 165）+ 偏右配准。
3. `compose_hd.py` 改元素文字/位置 → 生成 `ELEMENTS-hd.png` + 预览。
4. 检查：日文是否正常、元素是否溢出、人物是否被遮挡。
5. 做板前过 DFM 线宽检查（见第四节）。
