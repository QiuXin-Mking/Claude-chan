# Claude 娘二创素材检索结果（PCB 黑金板用）

用户需求：换女性角色（PCB 受众判断），用 Claude 的二创拟人形象，契合黑板底 + 金色沉金配色。
检索方法：中英双语 WebSearch + 站点直连下载，按 Skill `pcb-lineart-source-finder` 流程登记。

## 一、什么是 Claude 娘

Claude 娘（Claude-chan / 克劳德娘 / Claude 拟人）是网友对 Anthropic Claude 的**社区拟人化形象**，非官方角色。流传最广的版本出自画师 **ZipZipPipe**：橙色长发、日芒花（向日葵状）发饰、白黑橙配色长裙、手持书本，气质一本正经。常见梗是「我编的，别信」「上下文丢了？」等心虚/失忆名场面。

## 二、版权红线（重要）

- Claude 娘是**社区二创、非官方角色**；Claude / Anthropic 商标归 Anthropic 所有。
- 各版本版权归各自画师，**以原作者声明为准**；本站仅做出处标注，不代授权。
- 本次定位仍是**个人兴趣向、非商用**的技术交流；实物或公开分享前请自行确认权利方态度。
- 三个可追溯来源版本见下表，其中 **MX1951 版是 CC0 公共领域**，商用风险最低。

## 三、形象版本与作者（来源登记）

| 版本 | 作者 | 外貌 | 许可状态 | 来源 |
|---|---|---|---|---|
| **ZipZipPipe 版（经典）** | ZipZipPipe | 橙色长发、日芒花饰、白黑橙长裙、持书 | **需署名、不可商用** | [Pixiv 作品 148186519](https://www.pixiv.net/artworks/148186519) · [作者主页](https://www.pixiv.net/users/18604994) |
| MX1951 黄礼裙版 | MX1951 | 黑色长双马尾、金黄蝴蝶结、琥珀眼、黄礼裙 | **CC0 1.0 公共领域** | [GitHub](https://github.com/MX1951) · [CC0 声明](https://creativecommons.org/publicdomain/zero/1.0/) |
| Ninon 女仆设定 | Ninon | 橘发、黑底女仆裙、白围裙、几何头饰 | 授权未明（改编自 ZipZipPipe） | [GitHub](https://github.com/ninondev) |
| yamamemo 版 | yamamemo | 锈橙发、眼镜、文学少女 | 授权未明 | [Zenn](https://zenn.dev/yamamemo/articles/gen-ai-personification#claude) |
| OpenPet 桌宠版 | AwesomeHou | 桃橙发、白裙橙缎带 | 开源仓库 | [GitHub](https://github.com/AwesomeHou/openpet-ai-girls/tree/main/claude) |
| Clawd 像素桌宠 | KebeliSamet0 | 像素风 | 开源仓库 | [GitHub](https://github.com/KebeliSamet0/clawd) |

聚合站（索引与出处标注）：[梗鲸 Claude娘百科](https://aigengtu.com/zh-Hant/tag/claude-chan)

## 四、下载候选与评估

素材存于 `assets/candidates/claude/`。

| 文件 | 来源 | 分辨率 | 白底 | 线稿适配评估 |
|---|---|---|---|---|
| **`pixiv/zipzip-p02.jpg`** | ZipZipPipe 原图 | 3072×5504 | 是 | **最佳**：全身站姿、发丝/裙摆印花/褶皱细节极丰富、橙黑白配色天然对应黑金 |
| `turnaround.webp` | 三视图（AI 生成二创参考） | 1536×1024 | 是 | 好：角色一致性参考，但三角度并排需裁切 |
| `yellow-dress.webp` | MX1951（CC0） | 384×512 | 是 | 好：黑发+黄裙更直接对应黑金，但分辨率低、细节较少 |
| `orange-white-dress.webp` | Ninon 橘白礼服设定 | 512×341 | 是 | 中：设定图多表情小图，单立绘偏小 |
| `maid.webp` | Ninon 女仆设定 | 512×341 | 是 | 中：黑裙契合，但为设定合集 |
| `reading.webp` | 插画 | 296×512 | 否（灰底+暗部） | 差：背景复杂、大面积深色，二值化会糊 |
| `library.webp` | 插画 | 465×512 | 否（金色图书馆背景） | 差：背景极复杂 |
| `rain.webp` | 插画 | 384×512 | 否（夜景霓虹） | 差：暗背景 |
| `claude-code-stage.webp` | 舞台立绘 | 278×512 | 否（色块背景） | 差：背景色块需抠图 |

注：ZipZipPipe 的 Pixiv 作品含 17 张图（p00–p16），但其中多为**其他 AI 娘**（蓝发女仆、紫发魔法少女等），只有 **p02 是经典橙发 Claude 娘全身立绘**；p09/p15 是橙发其他主题，非标准形象。`CONTACT.png` 是 17 张联系表，`pixiv/CONTACT.png` 同。

## 五、推荐结论

**首选 `assets/candidates/claude/pixiv/zipzip-p02.jpg`**（ZipZipPipe 经典版）。理由：

1. 纯白背景、全身竖版构图，可直接配准到 2494×4994 PCB 画布；
2. 线条细节是所有候选里最丰富的——发丝、花朵发饰、裙摆印花、蕾丝、褶皱、书本纹样，转为线稿后能保留原版那种"密集连续细线"的细腻感；
3. 橙色在二值化后变成中等灰度的细线区，白裙留空、黑裙成实心，**黑底 + 金色线稿/块面**的效果天然成立；
4. 高清原图 3072×5504，缩放到底板 50px/mm 仍有足够精度。

**备选 `yellow-dress.webp`（MX1951）**：黑长双马尾 + 黄裙更贴合"黑金"字面配色，且 **CC0 商用最安全**，但分辨率和细节都弱于 p02；若要做可以图生图放大补细节。

## 六、已完成的 PCB 版本

用 p02 做了图生图（`image1` + `input_fidelity=high`，原图 10MB 超过输入限制，压缩到 1536×2752 后可用），提示词按 `DETAIL_GUIDE.md` 的精细排线方法：保留角色长相（橙发花饰/白黑裙/持书），要中等宽度排线，不要实心块和网点。

| 产出 | 说明 |
|---|---|
| `INK-claude.png` | 二值线稿，2494×4994 严格 0/255，阈值 180，墨占比 11.0%，64.4% 扛住 1px 腐蚀 |
| `ELEMENTS-claude.png` | Claude 主题白丝印 UI（CTX 200K / SYNC 400% 仪表、日文竖排、Constitutional AI 信息表、claude-code 终端、对话气泡梗、条码），严格二值 |
| `PREVIEW-claude.png` | 黑金配色预览：金色人物线稿 + 白色丝印 UI |
| `prepare_claude.py` / `compose_claude.py` | 配准与排版脚本，可复跑 |

人物线稿细节丰富（发丝、花朵发饰、裙摆印花、蕾丝、褶皱），整体观感接近原版精细成品。

## 七、下一步

1. 目检线稿断线、细线，必要时人工修补；
2. 走 `pcb-art-workflow.md` 完成 `split`（圈沉金 ROI）、`audit`、SVG 导出、EDA/DRC/Gerber；
3. 做板前过 DFM 线宽检查（人物 35.6% 是细线，细排线可能需膨胀）；
4. **成品必须标注原作者 ZipZipPipe 与来源链接，非商用**。若需商用，改用 CC0 的 MX1951 版重做。
