# CLAUDE.md - MatchPredict 项目上下文

## 项目概述

AI足球预测智能分析平台，融合统计分析和AI大模型，支持经典/彩票/AI三种预测模式。
- 技术栈: Flask 3.0 + PostgreSQL + Google Gemini API + 原生JS单页应用

## 架构关键信息

- **主入口**: `app.py` (Flask路由、认证、API)
- **数据库**: `scripts/database.py` (PostgreSQL, psycopg2, 三张核心表: users / match_predictions / daily_matches)
- **AI预测**: `scripts/ai_predictor.py` (Gemini API调用)
- **数据同步**: `scripts/sync_daily_matches.py` + `scripts/china_lottery_spider.py`
- **前端**: `templates/index.html` + `static/js/*.js` (app.js, lottery.js, ai-prediction.js, classic-mode.js, auth.js, prediction.js, champions-league-simulator.js, data.js, nav-fix.js)
- **离线数据**: `data/` 目录下五大联赛(PL/PD/SA/BL1/FL1)的特征、赔率、比赛CSV/JSON

## 项目目录结构

```
MatchPredict/
├── app.py                          # [882行] Flask主应用 - 路由、认证、API入口
├── requirements.txt                # Python依赖声明
├── vercel.json                     # Vercel部署配置
├── matches.json                    # 示例比赛JSON
│
├── templates/
│   └── index.html                  # [588行] 单页应用主模板 (Jinja2)
│
├── static/
│   ├── css/style.css               # [2660行] 主样式表
│   ├── style.css                   # [1176行] 旧版样式（冗余）
│   ├── script.js                   # [542行] 旧版脚本
│   ├── favicon.ico
│   └── js/
│       ├── app.js                  # [741行] 前端主逻辑、路由切换
│       ├── auth.js                 # [395行] 用户注册/登录
│       ├── classic-mode.js         # [783行] 经典预测模式
│       ├── lottery.js              # [1045行] 彩票模式（最大JS文件）
│       ├── ai-prediction.js        # [928行] AI预测模式
│       ├── prediction.js           # [484行] 通用预测逻辑
│       ├── champions-league-simulator.js  # [762行] 冠军联赛模拟器
│       ├── data.js                 # [122行] 数据常量定义
│       └── nav-fix.js              # [120行] 导航栏修复
│
├── js/                             # ⚠️ 与static/js重复（冗余目录，勿修改）
│   ├── app.js, data.js, prediction.js, lottery.js,
│   ├── ai-prediction.js, champions-league-simulator.js
│
├── scripts/                        # Python后端脚本
│   ├── database.py                 # [876行] PostgreSQL数据库管理核心
│   ├── ai_predictor.py             # [245行] Gemini AI预测器
│   ├── china_lottery_spider.py     # [517行] 体彩官网爬虫
│   ├── lottery_api.py              # [636行] 体彩数据API
│   ├── sync_daily_matches.py       # [229行] 每日比赛同步脚本
│   ├── parlay_predictor.py         # [302行] 串关预测器
│   ├── match.py                    # [237行] 单场比赛预测（CLI）
│   ├── feature_engineering.py      # [190行] 特征工程
│   ├── data_collection.py          # [97行] 数据采集
│   ├── data_processing.py          # [159行] 数据处理
│   ├── models.py                   # [163行] ML模型（sklearn，非主线）
│   ├── convert_csv_to_json.py      # [26行] 数据转换工具
│   └── config_example.py           # 配置示例
│
├── data/                           # 离线数据文件
│   ├── features_{LEAGUE}{YEAR}.csv/json   # 五大联赛特征数据
│   ├── matches_data_{LEAGUE}{YEAR}.csv    # 比赛数据
│   ├── odds_data_{LEAGUE}{YEAR}.csv       # 赔率数据
│   ├── raw_matches_{LEAGUE}_{YEAR}.json   # 原始比赛JSON
│   └── raw_teams_{LEAGUE}.json            # 球队原始数据
│
├── logos/                          # 球队Logo
└── .github/FUNDING.yml             # GitHub赞助配置
```

## 系统架构图

```
┌──────────────────────────────────────────────────────────┐
│                    用户浏览器 (SPA)                       │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐              │
│  │ 经典模式  │  │ 彩票模式  │  │ AI智能模式 │              │
│  └────┬─────┘  └────┬─────┘  └─────┬─────┘              │
│       └──────────┬───┘              │                     │
│            ┌─────▼─────┐     ┌──────▼──────┐             │
│            │  auth.js   │     │   app.js    │             │
│            └─────┬─────┘     └──────┬──────┘             │
└──────────────────┼──────────────────┼────────────────────┘
                   │ HTTP/REST        │
┌──────────────────▼──────────────────▼────────────────────┐
│                  Flask 后端 (app.py)                      │
│  ┌─────────────────────────────────────────────────┐     │
│  │ 路由层: /api/login, /api/register, /api/predict,│     │
│  │   /api/ai/predict, /api/lottery/matches, ...    │     │
│  └─────────────┬───────────────────────────────────┘     │
│                │                                          │
│  ┌─────────────▼───────────┐  ┌──────────────────────┐   │
│  │ database.py             │  │ ai_predictor.py      │   │
│  │ (PredictionDatabase)    │  │ (AIFootballPredictor) │   │
│  │ - 用户CRUD              │  │ - Gemini API调用      │   │
│  │ - 预测记录              │  │ - 比赛分析生成        │   │
│  │ - 每日比赛管理          │  │ - 重试机制            │   │
│  └─────────────┬───────────┘  └───────────┬──────────┘   │
└────────────────┼──────────────────────────┼───────────────┘
                 │                          │
    ┌────────────▼────┐          ┌──────────▼──────────┐
    │  PostgreSQL     │          │  Google Gemini API   │
    │  (ClawCloud)    │          │  (generativelanguage │
    │                 │          │   .googleapis.com)   │
    │  Tables:        │          └─────────────────────┘
    │  - users        │
    │  - match_predictions
    │  - daily_matches│
    └─────────────────┘
```

## 三种预测模式

| 模式 | 数据来源 | 预测方式 | 前端模块 |
|---|---|---|---|
| **经典模式** | 五大联赛历史CSV/JSON | 赔率反推概率（泊松/归一化） | `classic-mode.js` |
| **彩票模式** | PostgreSQL数据库（体彩同步） | AI分析 + 赔率数据 | `lottery.js` |
| **AI智能模式** | 用户手动输入 | Gemini大模型深度分析 | `ai-prediction.js` |

## 数据流

```
体彩官网 (sporttery.cn)
      │
      ▼ (爬虫: china_lottery_spider.py / lottery_api.py)
sync_daily_matches.py (定时同步)
      │
      ▼
PostgreSQL (daily_matches表)
      │
      ▼ (API: /api/lottery/matches)
前端 lottery.js (展示 + 选择比赛)
      │
      ▼ (API: /api/ai/predict)
Gemini AI (生成分析)
      │
      ▼
前端渲染结果 → /api/save-prediction → PostgreSQL (match_predictions表)
```

## 已知问题（开发时注意）

### 1. 密码安全
- `app.py:117` 使用 SHA-256 哈希，无盐值
- 建议: 迁移到 bcrypt 或 werkzeug.security 的 generate_password_hash / check_password_hash

### 2. 数据库凭据硬编码
- `scripts/database.py:30` 中有默认数据库密码明文
- 应通过环境变量 DB_PASS 传入，移除默认值

### 3. 冗余文件
- `js/` 目录与 `static/js/` 内容重复（app.js, data.js, prediction.js, lottery.js, ai-prediction.js, champions-league-simulator.js）
- `static/style.css` 和 `static/css/style.css` 两个样式文件共存
- `next.config.js` 为空文件，属于历史遗留
- 开发时以 `static/js/` 和 `static/css/style.css` 为准

### 4. 爬虫实效性
- `scripts/lottery_api.py` 和 `scripts/china_lottery_spider.py` 依赖 sporttery.cn 的HTML结构
- 官网结构变化会导致解析全部失败，降级为模拟数据（_generate_realistic_matches）
- 当前主流程已改为从数据库获取，爬虫仅在同步脚本中使用

### 5. ML模型未接入主线
- `scripts/models.py` 使用 sklearn (RandomForest/GradientBoosting) 训练模型
- 当前主流程（app.py）未调用此模块，仅使用赔率反推和AI大模型
- `scripts/feature_engineering.py`, `scripts/data_collection.py`, `scripts/data_processing.py`, `scripts/match.py`, `scripts/parlay_predictor.py` 为CLI工具，非Web流程

### 6. 无前端构建工具
- 原生JS无打包/压缩/模块化
- `js/` 目录容易与 `static/js/` 混淆，修改时注意确认是哪个文件被引用
- 前端模板 `templates/index.html` 引用的是 `static/` 下的资源

### 7. 用户权限
- 免费用户(free): 3次预测/天
- 会员用户(premium): 无限制
- 认证方式: Flask Session + Cookie (SameSite=None, Secure=True)
