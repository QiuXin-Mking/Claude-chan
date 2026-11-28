# PCB 艺术板如何实现"阴影"与层次

## 核心认知：PCB 没有灰度

普通图片靠灰阶表现明暗，但 PCB 是**二值**的——一个位置要么露铜沉金、要么阻焊、要么丝印，没有中间灰度。所以"阴影"必须换成**图案**：用黑点的疏密、线条的排布来骗过眼睛，让人看成明暗。这就是漫画的 **screentone（网点）** 和 **hatching（排线）** 技法。

关键点：**图案的"黑"必须是纯黑的线或点，不能是灰色块**。灰度在 PCB 上不存在，只会变成一坨实心铜或干脆丢失。

## 三条实现路线（实测结论）

### 路线 A：程序化网点（有序抖动 / Bayer dither）— 不推荐单独用

做法：从原截图取亮度 → 用 Bayer 矩阵做有序抖动生成网点 → 用线稿膨胀出人物 mask → 网点只铺在人物区域。

实测（`add_shading.py`，已清理）：
- **失败原因**：算法只能拿到"哪里暗"的像素值，拿不到"哪里该暗"的语义。网点只沿轮廓形成灰色描边，铺不进人物内部；调低密度则层次消失，调高则糊成灰块。
- 可用场景：给**大块纯色区域**加均匀网纹，或做背景装饰纹理。

### 路线 B：AI 排线（图生图 + screentone 提示词）— **推荐，效果最好**

做法：用原截图做 `image1` 图生图，提示词里**明确要求** screentone 阴影，让模型按它对画面的理解画排线——"手臂下方该暗、衣服褶皱处加密、头发实黑、脸的一侧排线"。这是像素算法做不到的语义判断。

**已验证提示词**（凶真 `INK-okabe-shaded.png`）：

```
Convert this exact character into a clean black and white manga line art illustration WITH screentone shading. Keep the SAME character, identical facial features, same messy dark hair, same dark buttoned jacket, same shouting expression and same raised-hands pose. Preserve the person's likeness and identity exactly. Render with classic manga screentone: use dot patterns and fine parallel hatching lines to shade the shadow areas under the arms, on the clothing folds, on the hair and on one side of the face. Pure black ink lines and black dot patterns on pure white background, comic book ink drawing, crisp confident continuous outlines, clean even line weight. NO smooth gradients, NO gray wash, NO airbrush, NO color, no background scenery, no text, no subtitles. Suitable for tracing, centered composition.
```

参数：`image1` = 原截图（先裁字幕），`input_fidelity=high`，`revise=false`，`quality=high`，`size=1024x1024`。

**注意**：和"纯线稿"版相反，这里的否定清单是 `NO smooth gradients, NO gray wash, NO airbrush`——**不能写 `NO shading`**，否则阴影会被一起禁掉。要让模型输出"黑色点线构成的阴影"，而不是"灰色渐变"。

### 路线 C：块面阴影（木刻/版画风）— **PCB 工艺最优，推荐做板用**

问题背景：路线 B 的 screentone 网点在 PCB 上印不出来——实测约 35% 的墨是 <3px 细特征。用户明确要求不用网点细线，改用**大块实心阴影**。

做法：图生图提示词要求 `large SOLID filled black shapes`、`like a woodcut print`，并显式禁止 `NO halftone dots, NO fine hatching, NO cross-hatching, NO thin lines, NO small patterns`。让模型按语义把阴影画成实心块（头发、衣服褶皱、手臂下方、脸侧），块与块之间留白分隔。

**已验证提示词**（凶真 `INK-okabe-woodcut.png`）：

```
Convert this exact character into a bold black and white woodcut style illustration with large SOLID shadow shapes. Keep the SAME character, identical facial features, same messy dark hair, same dark buttoned jacket, same shouting expression and same raised-hands pose. Preserve the person's likeness and identity exactly. Render shadows as LARGE SOLID FILLED BLACK SHAPES only - bold solid blocks of black under the arms, on the clothing folds, in the hair and on one side of the face, like a woodcut print or bold ink drawing. Thick confident outlines. NO halftone dots, NO fine hatching, NO cross-hatching, NO thin lines, NO small patterns, NO gradients, NO gray wash, NO airbrush, NO color, no background scenery, no text, no subtitles. Pure solid black shapes on pure white background, suitable for cutting, centered composition.
```

参数同路线 B（`image1` 原图、`input_fidelity=high`、`revise=false`）。二值化阈值 160；配准脚本 `prepare_okabe_woodcut.py`。

**工艺验证**：墨占比 11.7%，**95.3% 的墨像素能扛住 1px 腐蚀**（对比 screentone 版仅 64.9%）——几乎全是粗块面，PCB 沉金/丝印都能稳定做出来。大面积实心金块在沉金工艺里完全可靠，不存在细线断线问题。

### 路线 D：分层材质（轮廓沉金 + 阴影丝印）

思路：人物轮廓走沉金（金色），阴影走白丝印（白色），两种材质叠出层次。
- 现实难点：AI 输出的轮廓和阴影混在一张图里，很难精确分离。
- 可行做法：分别生成"纯线稿版"和"带阴影版"两张图，对齐相减得到阴影层；或对同一张图按灰度阈值分层，但阈值分割不总准确。
- 本次采用：全部作为沉金（金+黑底对比最强、最省事），效果已经不错。

## 产出与数据

| 文件 | 说明 | 工艺安全性 |
|---|---|---|
| `INK-okabe-v3.png` | 纯线稿，无阴影，墨占比 2.3% | 安全，但线条单一 |
| `INK-okabe-shaded.png` | screentone 网点阴影，墨占比 11.5% | **差**：35% 是 <3px 细特征，印不出 |
| `INK-okabe-woodcut.png` | **块面阴影（当前推荐）**，墨占比 11.7% | **优**：95.3% 扛住 1px 腐蚀 |

配套预览：`PREVIEW-okabe-woodcut.png`（金人物含块面阴影 + 白丝印元素）。
配准脚本：`prepare_okabe_woodcut.py`（阈值 160）。

## ⚠️ 工艺结论

- **不要用 screentone 网点/细排线**：实测 35% 的墨是 <3px 细特征，小于常见工厂最小线宽（约 0.15mm ≈ 7.5px @50px/mm），打板时印不出或断线。沉金工艺对细密图形尤其不友好。
- **用块面阴影**：大块实心形状没有细线问题，95.3% 能扛住 1px 腐蚀，观感也有明暗层次。大面积实心金块在沉金工艺里完全可靠。
- 做板前仍应跑 EDA 的 DRC 和工厂 DFM 确认，但块面版的风险远低于网点版。

## 复用流程

1. 准备原图（裁掉字幕/无关背景）。
2. **做板优先用路线 C（块面阴影）提示词**图生图；纯观赏可用路线 B。
3. `prepare_okabe_woodcut.py` 改源图路径 → 二值化（块面图阈值 160；网点图 180）+ 配准。
4. 合成预览 → 腐蚀测试检查细特征比例 → 做板前跑 DRC/DFM。

## 一句话总结

**PCB 上的"阴影"要用大块实心形状（版画风），不要用网点和细排线——前者工艺稳、有层次，后者印不出来。**

非官方、非商用，版权声明见 `SOURCES.md`。
