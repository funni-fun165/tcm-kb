# 倪海厦《人纪》· 中医资料库（公开可检索版）

> 本仓库是 **[funni.fun](https://funni.fun)** 知识库项目下的 **中医专题资料库**，供学习者检索、下载与 AI 引用。
>
> 姊妹仓库：[《天纪》资料库](https://github.com/funni-fun165/tianji-kb) · [古零/元吾氏](https://github.com/funni-fun165/funni-fun) · [先秦道家](https://github.com/funni-fun165/preqin-kb)

---

## 这是什么

倪海厦《人纪》体系里**中医部分**的公开讲义、经典原文与结构化知识库合集：

- **581 篇** Markdown 正文
- **2,260 万字**
- 覆盖《神农本草经》《黄帝内经》《针灸大成》《伤寒论》《金匮要略》五部经典
- 外加一套**结构化数据库**（药物 / 方剂 / 证型 / 症状 / 穴位 / 医案 / 关联关系），可直接喂给 AI 做知识图谱问答

---

## 目录结构

```
语料库/
  01-神农本草经/        401 篇 ·  98 万字   逐味药讲解（性味、归经、主治、配伍禁忌）
  02-黄帝内经/           76 篇 ·  97 万字   素问 / 灵枢 / 金匮眞言论
  03-针灸大成/            7 篇 ·  65 万字   病症针灸速查 · 215 条针灸经验穴位 · 31 条透针透穴
  04-伤寒论/             17 篇 ·  85 万字
  05-金匮要略/            49 篇 · 173 万字
  06-结构化库-tcm-db/     31 篇 · 1743 万字  药物/方剂/症状/证型/穴位/医案/经典 等数据表 + 关联关系
09-经方论坛现场实录ASR/   51 篇 ·  24 万字  台湾经方论坛·倪师弟子现场实录（机器语音转写，带时间戳）
检索.py                   本地全文检索脚本（纯标准库，无需联网）
```

🔴 **新增：经方论坛现场实录（2026-12-23 补采）**
B 站视频 `BV1XAgkz2E5r`（51P，约 10.7 小时）此前**完全缺失**，现补齐：

| 内容 | 分P |
|---|---|
| 练功教学（练气八脉开通功法） | P01–P02 |
| 经方论坛·重症临床详解（血癌/红斑性狼疮/肾脏衰竭尿毒症/乳癌…） | P03–P15 |
| 未公开录音（弟子现场实录） | P16–P51 |

- 每行格式 `[分:秒] 文字`，可用时间戳定位回原视频。
- 🔴 机器语音识别产物，**可能有错字**；原文繁体。
  线上检索库（<https://funni.fun/kb>）里已转成简体便于搜索：
  `https://funni.fun/kb/search.html?kb=nhx&q=未公开录音`

### 结构化库里的表

`tcm-db` 是把倪师讲授 + 经典原文 + 临床医案整理成的 SQLite 知识库，仓库里是它的 Markdown 导出：

| 表 | 内容 |
|---|---|
| `herbs` | 中药药物条目 |
| `formulas` | 方剂 |
| `formula_herbs` | 方剂 → 药物 关联（196 条） |
| `syndromes` / `syndrome_symptoms` | 证型与症状 |
| `acupoints` | 穴位 |
| `clinical_cases` / `case_formulas` / `case_herbs` | 医案及其方药 |
| `classics` / `lectures` / `courses` / `course_notes` | 经典原文、讲课记录、课程与笔记 |
| `tianji` | 天纪相关内容 |
| `treatment_methods` / `evidence` | 治法与证据 |
| `ingestion_quarantine` | 摄入隔离表（数据清洗记录） |

---

## 怎么找资料

| 方式 | 适合谁 | 地址 / 命令 |
|---|---|---|
| **① 网页全文检索**（推荐） | 所有人 | <https://funni.fun/kb/search.html> |
| **② 在线 API** | 写程序、接 AI | `GET https://funni.fun/kb/api/search?kb=nhx&q=<关键词>&limit=20` |
| **③ 本地检索脚本** | 已 clone 仓库、想离线搜 | `python3 检索.py 桂枝汤` |

### ① 网页全文检索

<https://funni.fun/kb/search.html>

支持任意中文词（两字词也行），结果直接给原文片段，不需注册、不需 key。

### ② 在线 API

```bash
curl 'https://funni.fun/kb/api/search?kb=nhx&q=%E6%A1%82%E6%9E%9D%E6%B1%A4&limit=5'
```

> ⚠️ `kb=nhx` 必须带上 —— 不带默认查的是古零库，搜不到本库内容。

### ③ 本地检索脚本

纯标准库、离线可用：

```bash
python3 检索.py --build                 # 首次建索引（约 1 分钟）
python3 检索.py 桂枝汤                  # 搜
python3 检索.py 针灸 足三里 --limit 20   # 多词
python3 检索.py 丹砂 --group 01-神农本草经  # 只在某个来源里搜
python3 检索.py --stats                 # 看库有多大
```

用**二字组**切分中文，所以「桂枝」「丹砂」「足三里」这类两字药名/穴名都能搜到。

> ⚠️ 索引文件 `.检索索引.sqlite`（约 65 MB）不进 git，首次运行自动生成。

---

## 相关仓库

| 仓库 | 内容 |
|---|---|
| **[本仓库](https://github.com/funni-fun165/tcm-kb)** | **倪海厦《人纪》中医资料库**（你在这里） |
| [funni-fun165/tianji-kb](https://github.com/funni-fun165/tianji-kb) | 倪海厦《天纪》资料库 |
| [funni-fun165/funni-fun](https://github.com/funni-fun165/funni-fun) | 古零 / 元吾氏 资料库 |
| [funni-fun165/preqin-kb](https://github.com/funni-fun165/preqin-kb) | 先秦道家原典 + 道藏 |
| [Renhuai123/ziwei-doushu](https://github.com/Renhuai123/ziwei-doushu) | 紫微斗数开源排盘引擎 |
| [xiaopangxia/TCM-Ancient-Books](https://github.com/xiaopangxia/TCM-Ancient-Books) | 中医药古籍文本近 700 项（**本库讲义的底本来源**） |
| [xiaogege6697/tcm-db](https://github.com/xiaogege6697/tcm-db) | 结构化库原始项目 |

**在线检索**
- 知识库首页：<https://funni.fun/kb/connect>
- 全文检索：<https://funni.fun/kb/search.html>（库选 **天纪 / NHX**）

---

## 版权说明

| 范围 | 著作权 |
|---|---|
| 《神农本草经》《黄帝内经》《伤寒论》《金匮要略》等**中医古籍原文** | **公有领域**（清及以前著作），可自由整理发布 |
| 倪海厦**讲课实录、讲义、笔记** | 属原作者 / 出版方，本仓库仅作学习检索收录 |
| `tcm-db` 结构化表 | 源自公开项目 [xiaogege6697/tcm-db](https://github.com/xiaogege6697/tcm-db) |

整理过程只做**抓取、去噪、切分、加元数据**，正文一字未改（可查 git 历史）。
商业使用前请自行确认相应内容的授权状况。

如你是相关内容的权利人并认为收录不当，请提交 Issue，我们立即下架。
