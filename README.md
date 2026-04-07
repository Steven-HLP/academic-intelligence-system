# 智能科研情报自动追踪系统

## 项目简介

这是一个智能科研情报自动追踪系统，可以自动从多个学术数据源（arXiv、Semantic Scholar、OpenAlex）搜索人机协作、认知负荷、决策分歧等领域的最新研究进展，并生成结构化的科研情报报告。

## 核心功能

- **多源搜索**：支持 arXiv、Semantic Scholar、OpenAlex 三大数据源
- **智能分析**：自动评估论文质量和相关性
- **分类整理**：自动将论文分为【前沿论文】【方法透视】【关键发现】【实践启示】四类
- **报告生成**：支持纯文本和 Markdown 两种格式
- **微信推送**：可配置自动推送到企业微信

## 技术架构

```
psycho_intel_system/
├── config.py              # 配置文件（关键词、API、报告模板）
├── search_engine.py       # 多源搜索引擎
├── paper_analyzer.py      # 论文分析器
├── report_generator.py    # 报告生成器
├── main.py               # 主程序入口
├── requirements.txt      # 依赖列表
├── .env.example         # 环境变量模板
└── README.md            # 项目说明
```

## 安装使用

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/academic-intelligence-system.git
cd academic-intelligence-system
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量（可选）

复制 `.env.example` 为 `.env`，并根据需要填写：

```bash
cp .env.example .env
```

编辑 `.env` 文件：
```
# Semantic Scholar API Key (可选)
S2_API_KEY=your_api_key

# 企业微信配置（如需要推送功能）
WECHAT_CORP_ID=your_corp_id
WECHAT_CORP_SECRET=your_corp_secret
WECHAT_AGENT_ID=your_agent_id
ENABLE_WECHAT_PUSH=false
```

### 4. 运行系统

```bash
# 测试模式（仅生成报告，不发送微信）
python main.py --dry-run

# 正式运行
python main.py

# 搜索最近14天的论文
python main.py --days 14

# 保存报告到文件
python main.py --output report.txt
```

## 核心科研主题

系统追踪以下领域的最新研究：

- **人机协作** (Human-AI Collaboration)
- **认知负荷** (Cognitive Load)
- **决策分歧** (Decision Divergence)
- **任务复杂性** (Task Complexity)
- **团队绩效** (Team Performance)

你可以在 `config.py` 中自定义关键词。

## 报告示例

系统生成的报告包含四个部分：

1. **【前沿论文】** - 本周最值得关注的心理学/人因工程研究
2. **【方法透视】** - 研究方法亮点（Cognitive Load Theory、Task Complexity Model 等）
3. **【关键发现】** - 数据驱动的洞察（效应量、样本量、研究场景）
4. **【实践启示】** - 对企业和组织管理的建议

## 技术亮点

- 模块化设计，易于扩展新的数据源
- 智能去重算法，避免重复论文
- 支持中英文关键词混合搜索
- 完整的错误处理和日志记录
- 可配置的微信推送功能

## 依赖要求

- Python 3.8+
- requests
- arxiv
- python-dateutil

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 致谢

本项目使用 AI 编程助手辅助开发。
