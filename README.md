# 爆款短视频教练 · viral-short-video-coach

按 Tuan Le（ShortsCut）的爆款短视频框架工作的 AI Skill：把一条短视频从 **诊断 → 文案改写 → 画面与分镜 → 发布前验收 → 衔接生成 → 数据复盘** 串成一条可执行的工作流。

## 快速安装

1. 下载本仓库（`Code → Download ZIP`，或 `git clone`）。
2. 把 `viral-short-video-coach/` 整个文件夹复制到你的 Agent 的 `workspace/.user_skills/` 目录下。
3. 确认技能列表里出现 **爆款短视频教练**（`viral-short-video-coach`），或用 `$viral-short-video-coach` 显式调用。

## 这个仓库里有什么

- [`01_制作故事与内容说明.md`](./01_制作故事与内容说明.md) — 这个 Skill 是怎么来的、它是做什么的、文件清单与使用方法
- [`02_宣传文案.md`](./02_宣传文案.md) — 一句话卖点、朋友圈短文案、公众号/小红书长文案、30 秒口播脚本、私信话术
- [`03_造教练_方法论来源与选题库.md`](./03_造教练_方法论来源与选题库.md) — 制作方法论、来源与边界、10 个视频选题和旗舰视频脚本骨架
- `viral-short-video-coach/` — 完整 Skill（16 个文件）
  - `SKILL.md` — 主工作流、铁律、输出格式
  - `references/` — Tuan Le 完整框架、钩子库、格式库、平台适配、评分卡、视频输入工具、生成 Prompt、完整 Before → After 样例
  - `assets/` — 制作单模板、产品事实卡、数据回填表、脚本规格示例
  - `scripts/check_script.py` — 机械红线检查脚本
  - `agents/` — 中文显示名配置

## 直接这样用

- “用 `$viral-short-video-coach` 把这段文案改成 30 秒竖屏脚本”
- “这条视频没播放，帮我按爆款短视频教练诊断一下”
- “按爆款框架给这个产品出 5 个 Hook 和分镜，然后生成视频”

## 说明

- 框架、案例与数字来自 Tuan Le 本人视频与 ShortsCut 官网，为自我报告口径，非第三方审计。
- 实际视频生成走 `doubao-creative-video` 的参数确认、额度与交付流程。
- 不承诺“必爆”；评分卡用于决策辅助，产品事实以产品事实卡为唯一定义来源。