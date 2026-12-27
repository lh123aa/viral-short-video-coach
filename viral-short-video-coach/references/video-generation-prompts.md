# 分镜 → 视频生成（Video Generation Prompts）

本文件只解决“怎么把已优化的脚本变成生成规格和逐镜 Prompt”。**实际调用视频生成工具必须走当前环境的 `doubao-creative-video` 技能**：它负责参数确认、预估额度、用户确认、生成分工与交付。不绕过它直接调用视频工具。

**进生成前先过闸门**：QC 总分 ≥16 且无红线；`scripts/check_script.py` 无阻断项（见 `scorecard-and-metrics.md`）。没过就回炉改脚本，不生成。

## 1. 先选路线

| 条件 | 路线 | 注意 |
|---|---|---|
| 有真人出镜/实拍素材 | 实拍 + 剪辑 | 先给拍摄/补拍清单；不要用 AI 替换真实人物证言 |
| 只有产品图/产品视频 | 图生视频 / 媒体参考生成 | 原产品图作为参考输入，保持 logo、外形、颜色真实 |
| 全 AI 概念片 | 文生视频，或先文生图关键帧 → 图生视频 | 先写连续性设定；关键帧能锁住人物/场景一致性 |
| 口播 / UGC | 真人出镜优先；否则用人物参考图生成 | 口型、手部、快速动作容易崩，镜头要短 |
| 图文/清单/数据 | 不用视频生成，走剪辑或动效 | 信息型画面用后期做，不靠模型渲染文字 |

## 2. 从脚本到分镜的拆分规则

1. **1 个生成片段 = 1 个镜头 = 1 个动作 / 1 个信息**。不要在一个 Prompt 里塞“先展示、再转头、再说话、再切全景”。
2. 单段生成时长按实际工具能力；通常 4–8 秒一段，最终成片靠剪辑压到 1–3 秒/镜（Tuan 原则：没有新信息就剪）。
3. 长口播拆成多个镜头：一句一个镜头，句子之间用 b-roll 或切机位。
4. **屏幕文字/字幕永远后期加**：Prompt 里写 “no text, no subtitles, no watermark”。
5. 先写 **Continuity Bible（连续性设定）**，每条 Prompt 复用：
   - 人物：年龄、脸型、发型、服装、配饰（有参考图就引用）
   - 产品：外形、颜色、材质、logo 位置（用真实产品图作为参考）
   - 场景：地点、时间、天气、道具
   - 画风：写实 / 纪录片 / 广告感；镜头语言；色调
   - 禁止变化项：产品外形、logo、人物服装

## 3. Prompt 公式

**单镜结构**（英文更容易稳定；中文也可）：

```
[Shot size + angle], [subject + key details], [one clear action], [setting + props],
[camera movement], [lighting + palette], [style], [time/weather],
[aspect ratio], [quality notes], no on-screen text, no subtitles, no watermark.
```

中文版：
`[景别+机位]，[主体+关键细节]，[一个明确动作]，[环境+道具]，[镜头运动]，[光线+色调]，[风格]，[时间/天气]，[画幅]，[画质]，无字幕无水印。`

**示例（产品图生视频）**：

> Vertical 9:16, close-up product hero shot of the exact concrete planter from the reference image on a sunlit Riyadh courtyard; slow dolly-in; warm golden-hour light; shallow depth of field; realistic commercial photography; no text, no subtitles, no watermark.

**示例（口播 UGC）**：

> Vertical 9:16, handheld selfie-style medium close-up of a 30-year-old Middle Eastern man wearing a white thobe, standing in a bright modern office, speaking energetically to camera; slight natural camera shake; soft window light; authentic UGC look; no text, no subtitles.

**示例（专家挑战 / Hey Chef）**：

> Vertical 9:16, documentary-style medium shot of a chef in a white uniform and apron in a professional stainless-steel kitchen, looking surprised at a concrete planter placed on the counter; quick handheld push-in; bright kitchen lighting; realistic; no text, no subtitles.

**示例（工厂 b-roll）**：

> Vertical 9:16, slow push-in across a factory yard filled with rows of large concrete planters, workers in the background, dusty golden afternoon light, industrial documentary style, realistic; no text, no subtitles.

## 4. 逐镜生成表（交付模板）

| 镜号 | 时间 | 段落 | 画面 Prompt | 镜头运动 | 参考图/素材 | 屏幕字（后期） |
|---|---|---|---|---|---|---|
| 1 | 0–2s | Hook | | | | |
| 2 | 2–5s | Problem | | | | |
| 3 | 5–9s | Story | | | | |
| 4 | 9–15s | Story | | | | |
| 5 | 15–20s | Payoff | | | | |

**生成参数确认**：模型、时长、比例、分辨率、条数，按 `doubao-creative-video` 的要求展示；先 `video_token_compute` 预估消耗，再 `interaction.ask` 请用户确认。

## 5. 常见坑

- 一个 Prompt 里多个动作 / 多个场景 → 跳变、脸崩、手崩。
- 让模型生成字幕或 logo → 文字扭曲；字幕后期加，logo 用真实参考图。
- 用 AI 生成“客户证言 / 使用结果”却不说明 → 视为伪造，不可用。
- 生成片段直接当最终成片 → 忘了剪：没有新信息的帧都要删。
- 不同镜头人物服装不一致 → 先定 Continuity Bible；必要时先出关键帧再图生视频。
- 忘记交代画幅 → 竖屏社媒用 9:16；官网/横版 16:9；电商主图 1:1 / 3:4。

## 6. 后期与验收

- 字幕：全片；短句；关键词放大/变色；避开平台 UI 安全区。
- 音效/音乐：每个 cut 有轻微 SFX 或节拍点（micro-reset）。
- 节奏：按脚本时间线剪，每镜 1–3 秒；删掉无新信息画面。
- 输出前过 `scorecard-and-metrics.md` 的 10 条 QC 清单。
- 交付：成功生成/编辑的视频必须通过 RichMediaCard 立即交付；多个片段逐项交付，不筛掉候选。