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
