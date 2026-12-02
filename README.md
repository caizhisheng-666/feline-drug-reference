# feline-drug-reference

> **English** | [中文说明](#中文说明)

## What Is This?

`feline-drug-reference` is an open-source Agent Skill package designed for AI assistants answering cat medication and home-care questions. Instead of letting an LLM guess feline doses from memory, it grounds every answer in a verified, offline dataset and a zero-dependency Python dose calculator script.

## Dataset Overview

All structured data lives in `references/`:

- **289** feline drugs in the dictionary (`references/dictionary.json`) — indications, dosing instructions, contraindications, warnings, and risk tags (including controlled substances).
- **70** drugs in the dose calculator dataset (`references/calculator.json`) — 54 weight-based drugs and 16 fixed per-cat (`fx`) drugs, with common tablet/liquid/sachet specs.
- **11** never-use / red-list entries (`references/red-list.json`) — drugs and substances toxic to cats or proven ineffective, checked first before any dosing.
- **36** common feline diseases & critical-care guides (`references/diseases.json`) — plain-language symptoms, care guidance, and red-flag warnings.
- **17** dictionary category labels (`references/categories.json`).

## Data Sources & Verification

Every entry was verified item by item by the author against the **Merck Veterinary Manual**, **Plumb's Veterinary Drug Handbook**, and **ABCD (European Advisory Board on Cat Diseases)** guidelines. The author has also written a 329-chapter plain-language book on feline diseases.

## Installation

Copy the entire `feline-drug-reference/` folder into your AI tool's skills directory, then restart your session:

- **Global skills directory**: `~/.claude/skills/feline-drug-reference/`
- **Project-level skills directory**: `<your-project>/.agents/skills/feline-drug-reference/`

The included dose calculator script (`scripts/calc_dose.py`) uses only the Python 3 standard library—no internet access or extra packages required.

## Usage Examples

Once installed, you can ask your AI assistant questions in plain language (Chinese or English):

1. **Check whether a drug is safe for cats**
   > "Can I give acetaminophen (paracetamol) to my cat for a fever?" / "猫发烧能吃对乙酰氨基酚（扑热息痛）吗？"
   - The assistant checks `references/red-list.json` first, flags it as strictly forbidden for cats with the recorded reason, and refuses to provide any dosage.
2. **Calculate a dose by body weight**
   > "My cat weighs 4 kg and the vet prescribed doxycycline. What is the reference dose?" / "我家猫 4 公斤，多西环素参考剂量是多少？"
   - Runs `python3 scripts/calc_dose.py 多西环素 4` (for example, using the verified entry in `calculator.json`: 10 mg/kg × 4 kg = 40 mg per dose, about 2/5 of a 100 mg tablet, once daily), along with course duration and full safety warnings (such as giving with food or water to prevent esophageal stricture, and avoiding in pregnant cats).
3. **Home care for common feline symptoms**
   > "My cat has diarrhea—what should I look out for and when do I need the vet?" / "猫拉稀怎么办？"
   - Looks up the diarrhea entry in `references/diseases.json`, checks for emergency red flags, and summarizes the verified nursing steps and precautions.

## Directory Structure

```text
feline-drug-reference/
├── SKILL.md              # Main Agent Skill instructions (Chinese body, English frontmatter)
├── README.md             # Bilingual documentation (English / Chinese)
├── LICENSE               # MIT License
├── references/           # Verified read-only JSON datasets
│   ├── dictionary.json   # 289 feline drugs
│   ├── calculator.json   # 70 calculator drugs
│   ├── red-list.json     # 11 never-use drugs
│   ├── diseases.json     # 36 common feline diseases
│   └── categories.json   # 17 dictionary categories
└── scripts/
    └── calc_dose.py      # Offline dose calculator (Python stdlib only)
```

## Disclaimer

This skill package is a general reference compilation for informational use only and does **not** replace an in-person veterinary examination, diagnosis, or prescription. Actual drug selection and dosing vary with diagnosis, age, pregnancy/lactation, organ function, and concurrent medications. Chemotherapy agents, anesthetics, and controlled substances in the dataset are for veterinary reference only. If a cat shows emergency signs (difficulty breathing, inability to urinate, seizures, or suspected toxin ingestion such as lilies or rodenticide), seek emergency veterinary care immediately.

**Author**: DS / Miaomiao Software Studio
**Website**: https://miaomiaosw.com

---

## 中文说明

### 这是什么？

`feline-drug-reference` 是一个给 AI 助手用的开源猫药技能包。把经过核证的猫药字典、禁用红榜、剂量计算数据和常见猫病大白话参考直接交给 AI，让 AI 查猫药、算剂量时有据可依，不靠印象乱编数字，并自带不联网、零依赖的本地 Python 算剂量脚本。

### 数据规模

全部定稿数据存放在 `references/` 目录下：

- **289 条**猫药字典（`references/dictionary.json`）：治什么、用法用量、禁忌注意与风险标记（含管制药、禁用/不推荐等标签）。
- **70 条**剂量计算器数据（`references/calculator.json`）：54 条按体重计算、16 条按只固定给药，附带常见片/液/袋规格。
- **11 条**猫药禁用红榜（`references/red-list.json`）：对猫剧毒致命或经指南证实无效的药与成分，查药前优先拦截。
- **36 条**常见猫病与重病护理参考（`references/diseases.json`）：症状标签、大白话处理思路与就医时机提醒。
- **17 个**字典分类（`references/categories.json`）。

### 数据来源与核证方式

全部数据由作者对照《Merck 兽医手册》（Merck Veterinary Manual）、《Plumb's 兽医药物手册》和欧洲猫病顾问委员会（ABCD）指南逐条核证定稿。作者另著有 329 章猫病大白话全书。

### 安装方法

把整个 `feline-drug-reference/` 文件夹复制到以下任一目录，**重启会话**即可生效：

- **全局技能目录**：`~/.claude/skills/feline-drug-reference/`
- **项目级技能目录**：`<你的项目>/.agents/skills/feline-drug-reference/`

附带的剂量计算脚本（`scripts/calc_dose.py`）仅使用 Python 3 标准库，无需联网，也不用安装任何第三方包。

### 使用示例

安装后，可以直接用大白话向 AI 提问：

1. **查某种药能不能给猫用**
   > 「猫感冒发烧能吃对乙酰氨基酚（扑热息痛）吗？」
   - AI 会先查 `references/red-list.json`，直接拦截并说明该药对猫禁用及原因，不给任何剂量。
2. **按体重算剂量**
   > 「我家猫 4 公斤，多西环素参考剂量怎么算？」
   - AI 会优先调用 `python3 scripts/calc_dose.py 多西环素 4`（此处为举例，数值均来自 `calculator.json`：每公斤 10 毫克 × 4 公斤 = 单次 40 毫克，按常见 100 毫克/片规格折算约 2/5 片，一日 1 次），并同步给出疗程和完整注意事项（例如不能干吞、须随餐或喂水防食道灼伤、孕猫禁用等）。
3. **查常见病怎么处理**
   > 「猫拉稀怎么办？什么情况必须马上送医院？」
   - AI 会查阅 `references/diseases.json` 中的腹泻条目，先排查急症信号，再给出清晰的大白话家庭护理要点和避坑提示。

### 目录结构

```text
feline-drug-reference/
├── SKILL.md              # 主技能文件（AI 使用说明与铁规矩）
├── README.md             # 中英双语说明文档
├── LICENSE               # MIT 开源协议
├── references/           # 核证定稿的 JSON 数据文件（只读引用）
│   ├── dictionary.json   # 猫药字典 289 条
│   ├── calculator.json   # 剂量计算器 70 条
│   ├── red-list.json     # 禁用红榜 11 条
│   ├── diseases.json     # 常见病 36 条
│   └── categories.json   # 字典分类 17 项
└── scripts/
    └── calc_dose.py      # 本地算剂量脚本（仅用 Python 标准库）
```

### 免责声明

本技能包整理的是通行兽医参考资料，**数据仅供参考，不能替代执业兽医的面诊、化验检查和正式处方**。具体用药和剂量会因猫咪的病因、年龄、孕否、肝肾功能及联合用药情况而不同；数据中的化疗药、麻醉药及管制药仅限兽医参考，个人不要自行购买或使用。遇到呼吸困难、尿不出来、抽搐、误食百合或老鼠药等急症，请立刻送宠物医院急诊。

**作者署名**：DS / Miaomiao Software Studio
**网址**：https://miaomiaosw.com
