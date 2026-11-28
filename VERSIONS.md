# EVA PCB 线稿版本归档

所有尝试全部保留。按人物/生成方法区分，均可用。

## 绫波零系列（女性驾驶员）

| 版本 | 方法 | 人物文件 | 预览文件 | 线稿观感 |
|---|---|---|---|---|
| v1 | 彩色图直接灰度阈值二值化 | `INK-rei-ayanami.png` | `PREVIEW-composite.png` | 碎块剪影，记录用 |
| v2 | Sobel 边缘检测（复现 kolorpage 算法） | `INK-rei-ayanami-v2.png` | `PREVIEW-composite-v2.png` | 碎线、毛刺，记录用 |
| v3 | AI 生成原生线稿 + 二值化配准 | `INK-rei-v3.png` | `PREVIEW-composite-v3.png` | 连续干净、五官清晰 |

## 凤凰院凶真系列（男性科学家，命运石之门）

源于一张动画截图（`assets/candidates/okabe-screenshot.jpg`）。截图带字幕和深色背景，Sobel 提取有残留。

| 版本 | 方法 | 人物文件 | 预览文件 | 线稿观感 |
|---|---|---|---|---|
| v1 | 截图 Sobel 提取 | （已清理） | （已清理） | 字幕/背景残留，弃用 |
| v2 | 纯文字 AI 生成 + 二值化配准 | （已清理） | （已清理） | 线稿干净但人物不像原角色，弃用 |
| **v3** | **图生图**（截图作输入 + 高保真）| `INK-okabe-v3.png` | `PREVIEW-okabe-v3.png` | 人物像原图 + 线条干净连续，无阴影 |
| v4 | 图生图 + screentone 网点阴影 | `INK-okabe-shaded.png` | `PREVIEW-okabe-shaded.png` | 层次丰富但 35% 是细网点，PCB 印不出，弃用 |
| **v5** | 图生图 + 版画块面阴影 | `INK-okabe-woodcut.png` | `PREVIEW-okabe-woodcut.png` | 人物像原图 + 块面明暗，工艺最优，但色块粗糙 |
| **v6** | 图生图 + **精细排线线稿** + 高密度排版 | `INK-okabe-detailed.png` | `PREVIEW-okabe-hd.png` | **人物发丝/褶皱/排线丰富 + 信息密度接近原版，观感最佳** |

关键教训：
- 纯文字生成只保证线稿质感，人物是泛化形象；要人物像原角色必须用 `image1` 传原图 + `input_fidelity=high` 做图生图。详见 `LINEART_PROMPT_GUIDE.md`。
- v4 的 screentone 网点在 PCB 上印不出（35% 是 <3px 细特征）；v5 改用大块实心阴影（木刻/版画风），95.3% 扛住 1px 腐蚀，观感与工艺兼顾但显粗糙。方法见 `SHADING_GUIDE.md`。
- **原版精细感的来源**：① 人物是密集的连续细线（发丝一根根、衣服褶皱），不是色块；② 信息密度高——数字屏、仪表、日文竖排、波形、设备框塞满留白。v6 按这两点重做，人物用精细排线提示词，UI 用 `compose_hd.py` 程序化绘制七段数码屏/雷达/设备堆栈/信息表。
- 做板稳妥性排序：v5 块面（95.3% 抗腐蚀，最稳）> v3 纯线稿 > v6 精细排线（48.4% 抗腐蚀，观感最好但细排线需过 DFM）。v4 弃用。

## Claude 娘系列（女性角色，Claude 二创拟人）

源于 ZipZipPipe 的经典 Claude 娘原图（`assets/candidates/claude/pixiv/zipzip-p02.jpg`，3072×5504 白底全身）。图生图保住角色长相 + 精细排线，UI 换 Claude 主题。来源与版权见 `CLAUDE_SOURCES.md`。

| 版本 | 方法 | 人物文件 | 预览文件 | 观感 |
|---|---|---|---|---|
| v1 | 图生图 + 二值化阈值 180 + NEAREST 放大 | `INK-claude.png` | `PREVIEW-claude.png` | 脸部糊成金块、线条有锯齿（二值化缺陷，弃用） |
| v2 | 图生图 + **阈值 140 + 先 LANCZOS 放大再二值化**（全身） | `INK-claude-v2.png` | `PREVIEW-claude-v2.png` | 五官清晰、花纹完整、线条平滑（全身版） |
| **v3** | v2 二值化 + **半身裁切**（去膝盖以下腿脚，人物放大到宽2300） | `INK-claude-half.png` | `PREVIEW-claude-half.png` | **人物更大更聚焦、裙摆荷叶边自然收尾，当前选用** |

- 三版人物源图相同（图生图 p02）。v1→v2 差异**只在二值化**，对比见 `COMPARE-claude-binarization.png`；v2→v3 差异**只在构图（裁切+放大）**，对比见 `COMPARE-claude-halfbody.png`。
- v1 的两个坑：① 阈值 180 把 20% 中间灰填实，脸部墨占比 39.8% → 糊成金块；② 先二值化再 NEAREST 放大 → 阶梯锯齿。
- v2 修正：阈值降到 140（脸部五官与裙摆花纹的最佳平衡）；先在灰度域 LANCZOS 放大再二值化（消除锯齿）。墨占比 8.7%，58.6% 扛住 1px 腐蚀。完整方法见 `BINARIZATION_GUIDE.md`。
- v3 半身：源图裁到 y=1350（裙摆荷叶边处，去掉下方腿脚），人物放大到宽 2300（全身版 2120）。裁切位置对比见 `diag-halfbody-cut.png`——1150/1250 会把裙摆硬切一半，1350 保留完整荷叶边。人物墨边界 x=268..2248、y=505..3501，两侧仪表与底部信息区均无重叠。墨占比 9.8%。
- UI 主题：`ELEMENTS-claude.png`（Claude 头像圆标、CTX 200K/SYNC 400% 仪表、日文竖排、Constitutional AI 信息表、claude-code 终端、对话气泡梗、条码），脚本 `compose_claude.py`。
- 版权：ZipZipPipe 版需署名、不可商用；Claude 是 Anthropic 商标。成品须标注作者，非商用。

## 元素图层

| 图层 | 搭配 | 脚本 |
|---|---|---|
| `ELEMENTS-selected.png` / `ELEMENTS-sheet.png` | v1/v2 绫波零 | `generate_elements.py` |
| `ELEMENTS-selected-v3.png` / `ELEMENTS-sheet-v3.png` | 绫波零 v3 | `compose_v3.py` |
| `ELEMENTS-okabe.png` | 凶真 v3（元素集中在顶部/底部留白，不压人物） | `compose_okabe.py` |
| `ELEMENTS-hd.png` | 凶真 v6（高密度排版：七段数码屏/雷达/设备堆栈/日文标题/信息表/条码/波形） | `compose_hd.py` |
| `ELEMENTS-claude.png` | Claude 娘（Claude 主题 UI：CTX/SYNC 仪表/日文竖排/信息表/终端/气泡/条码） | `compose_claude.py` |

所有元素图层都是 2494×4994 严格 0/255，可互换搭配任意人物线稿。

## 脚本对应

| 脚本 | 用途 |
|---|---|
| `prepare_v3.py` | 绫波零 AI 线稿 → 二值化 + 配准 |
| `prepare_okabe_v3.py` | 凶真图生图线稿（纯线稿）→ 二值化 + 配准 |
| `prepare_okabe_shaded.py` | 凶真图生图线稿（网点阴影，弃用）→ 二值化 + 配准 |
| `prepare_okabe_woodcut.py` | 凶真图生图线稿（块面阴影）→ 二值化 + 配准 |
| `prepare_okabe_detailed.py` | 凶真图生图线稿（精细排线）→ 二值化 + 配准，人物偏右留 UI 区 |
| `compose_v3.py` | 绫波零 v3 元素 + 预览合成 |
| `compose_okabe.py` | 凶真元素布局 + 预览合成 |
| `compose_hd.py` | 凶真 v6 高密度排版 + 预览合成 |
| `prepare_claude.py` | Claude 娘图生图线稿 → 二值化配准 v1（阈值180+NEAREST，弃用） |
| `prepare_claude_v2.py` | Claude 娘线稿二值化 v2（阈值140+先LANCZOS放大，全身） |
| `prepare_claude_half.py` | Claude 娘半身 v3（裁到y1350+放大到宽2300，选用） |
| `compose_claude.py` | Claude 主题 UI 排版 + 预览合成（全身） |
| `compose_claude_half.py` | Claude 主题 UI 排版 + 预览合成（半身，选用） |
| `extract_lineart.py` | Sobel 轮廓提取（可处理其他彩色图） |
| `generate_elements.py` | 早期元素图层生成 |

## 选用建议

- **Claude 娘板（女性角色，半身，观感最佳）**：`INK-claude-half.png` + `ELEMENTS-claude-half.png`，预览 `PREVIEW-claude-half.png`，来源见 `CLAUDE_SOURCES.md`，二值化方法见 `BINARIZATION_GUIDE.md`
- **Claude 娘板（全身版）**：`INK-claude-v2.png` + `ELEMENTS-claude.png`，预览 `PREVIEW-claude-v2.png`
- **绫波零板**：`INK-rei-v3.png` + `ELEMENTS-selected-v3.png`
- **凶真板（观感最佳，接近原版）**：`INK-okabe-detailed.png` + `ELEMENTS-hd.png`，预览 `PREVIEW-okabe-hd.png`。注意人物排线 48.4% 抗腐蚀，做板前需过 DFM 线宽检查
- **凶真板（稳妥做板）**：`INK-okabe-v3.png` + `ELEMENTS-okabe.png`，预览 `PREVIEW-okabe-v3.png`
- **凶真板（层次+工艺兼顾）**：`INK-okabe-woodcut.png` + `ELEMENTS-okabe.png`，预览 `PREVIEW-okabe-woodcut.png`，方法见 `SHADING_GUIDE.md`
- 所有图层都可直接进 `pcb_art.py split`，再做沉金 ROI 圈选。
- **回看方法演进**：彩色图二值化 → 边缘检测 → AI 原生线稿，原因见 `SOURCES.md`。
- **想换形象**：AI 生成新线稿 → 用 `prepare_*.py` 二值化配准 → 用 `compose_*.py` 布局元素。

所有版本均非官方、非商用。版权与素材来源见 `SOURCES.md`。
