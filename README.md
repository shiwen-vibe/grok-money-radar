# Grok Money Radar

> **把 Grok 免费网页（搜 X）+ 免费社媒接口（扫 Reddit/YouTube）配合使用，自动挖全网“折腾报错、嫌软件贵、想花钱买现成”的真实变现需求。**  
> An open-source AI Agent Skill & zero-dependency Python radar that mines real willingness-to-pay complaints across X, Reddit, and YouTube — and turns them into shippable micro-products in 2 hours.

![Grok Money Radar Workflow](docs/workflow.png)

---

## 10 秒看懂这是干什么的

很多人问 AI “做什么副业赚钱”，AI 只会吐出空泛废话。真正能变现的切口，藏在全网真实评论区里——比如一张普通记账表在 Gumroad 标价 `$21+` 卖出 `1,251` 单（约 19 万人民币），而两条合计 `518` 万播放的免费教程底下，大批新手因为 `SUMIF` 公式报错和耗时太长直接认输去买现成的。

**Grok Money Radar** 把这套经过市场验证的找需求流程打包成免费开源工具：

- **不会写代码**：直接打开 `prompts/` 复制 3 段中文指令，配合 Grok 免费网页 + 支持代码执行和文件下载的 AI 对话框（如 ChatGPT / Kimi / Claude），今晚就能走完 4 步核心闭环。
- **会用命令行 / AI Agent**：克隆本仓库，装进 Claude Code / Grok Build / Codex / Antigravity，一行命令每天自动扫 Reddit & YouTube 痛点并踢掉广告和大项目。

---

## 仓库目录

```text
grok-money-radar/
├── SKILL.md                                  # Claude Code / Grok Build / Codex / Antigravity 技能入口
├── docs/
│   └── workflow.png                          # 4 步核心闭环总览图
├── prompts/
│   ├── 01_grok_pain_finder.md                # Step 1：Grok 免费网页实时抓吐槽指令
│   ├── 02_filter_and_product_spec.md         # Step 2：3 刀踢假需求 + 输出产品改造清单
│   └── 03_generate_excel_product.md          # Step 3：30 分钟生成 0 报错可下载 .xlsx 成品表
├── scripts/
│   └── find_real_demand.py                   # 零外部依赖 Python 3.10+ 自动抓评论与过滤脚本
├── examples/
│   ├── 2027_ZeroError_Budget_Template.xlsx   # 示范成品：2027 版 3 标签页下拉防错 + 已保护自动看板记账表
│   └── sample_radar_report.md                # 离线重放 2026-12-08 实采线索的过滤样本（65 → 13，$0.00）
├── references/
│   └── free_53_endpoints.md                  # Free Social API（Monid）53 项永久 $0 能力速查表
└── LICENSE                                   # MIT License
```

---

## 快速上手（三选一）

### 方式 1：零代码（推荐新手，15 分钟跑通）
1. 打开 [prompts/01_grok_pain_finder.md](prompts/01_grok_pain_finder.md)，复制到 `grok.com`（免费账号开联网搜索即可，不用买任何付费会员）。
2. 同时去 B 站 / 小红书 / YouTube 高播实操教程评论区截 2 张热评图。
3. 复制 [prompts/02_filter_and_product_spec.md](prompts/02_filter_and_product_spec.md) 踢掉假需求，得到 3 个核心改进点。
4. 复制 [prompts/03_generate_excel_product.md](prompts/03_generate_excel_product.md) 让带代码执行功能的 AI 直接吐出可下载的 `.xlsx` 成品（可先打开 `examples/2027_ZeroError_Budget_Template.xlsx` 参考结构）。

### 方式 2：命令行自动批量扫评论（Python 3.10+，零第三方依赖）
1. 克隆本仓库：
```bash
git clone https://github.com/shiwen-vibe/grok-money-radar.git
cd grok-money-radar
```
2. 前往 Free Social API（`https://freeapi.so`）免绑卡领取免费 API Key（`$0` 余额可直跑，每天 200 次免费额度）。
3. 把 Key 设为环境变量（**绝不要明文写进代码或聊天框**），执行：

```bash
# macOS / Linux
export MONID_API_KEY="你的免费Key"
python scripts/find_real_demand.py \
  --keywords "notion template,adobe alternative" \
  --seen-file seen.json \
  --out radar_report.md
```

```powershell
# Windows PowerShell
$env:MONID_API_KEY="你的免费Key"
python scripts/find_real_demand.py `
  --keywords "notion template,adobe alternative" `
  --seen-file seen.json `
  --out radar_report.md
```

**真实终端输出格式示例**（完整筛选样本见 [examples/sample_radar_report.md](examples/sample_radar_report.md)）：
```text
OK | raw=65 | kept=13 | drops={'DROP_SELLER': 3, 'DROP_GIANT': 3, 'DROP_FREEBIE': 4, 'DROP_LOW': 42, 'DROP_SEEN': 0} | calls=10 | cost=$0.00 | elapsed=14.2s -> radar_report.md
```

### 方式 3：装进 Claude Code / Grok Build / Codex / Antigravity
把本仓库克隆到你的 Skills 目录，直接对 Agent 说：
> “用 `grok-money-radar` 帮我围绕【你的细分方向】抓一轮真实吐槽，踢掉假需求，并输出一份产品改造清单。”

---

## 明确不做的 3 条边界

1. **不做自动私信或评论区群发引流**——仅做公开干货解答与平台商品卡合规售卖。
2. **不拿个人 X 主号挂第三方爬虫**——X 实时信息一律走 Grok 免费网页。
3. **不追个人一周做不出样品的大工程**——再热也跳过。

---

## License

MIT © 2026 [@heyshiwen](https://x.com/heyshiwen)
