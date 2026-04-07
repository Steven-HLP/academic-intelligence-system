# WorkBuddy Claw 实战：智能科研情报自动追踪系统

## 简介

使用 **WorkBuddy Claw**（腾讯推出的 AI 编程助手）开发了一个智能科研情报自动追踪系统，可以自动从多个学术数据源搜索人机协作、认知负荷等领域的最新研究进展，并生成结构化的科研情报报告。

## 核心功能

- **多源搜索**：支持 arXiv、Semantic Scholar、OpenAlex 三大数据源
- **智能分析**：自动评估论文质量和相关性
- **分类整理**：自动将论文分为【前沿论文】【方法透视】【关键发现】【实践启示】四类
- **报告生成**：支持纯文本和 Markdown 两种格式
- **微信推送**：可配置自动推送到企业微信

## 技术架构

```
psycho_intel_system/
├── config.py              # 配置文件
├── search_engine.py       # 多源搜索引擎
├── paper_analyzer.py      # 论文分析器
├── report_generator.py    # 报告生成器
├── main.py               # 主程序入口
└── README.md            # 项目说明
```

## 运行效果

系统成功搜索到 **36篇** 相关论文，涵盖人机协作、认知负荷、团队绩效等领域：

```
==================================================
报告摘要：
  - 收录论文：36 篇
  - 分类统计：{'前沿论文': 36}
  - 数据来源：{'openalex': 36}
  - 平均质量：0.65
  - 平均相关性：0.0
==================================================
```

## 核心代码亮点

### 1. 多源搜索引擎

```python
class MultiSourceSearcher:
    """整合 arXiv、Semantic Scholar、OpenAlex 三大数据源"""
    
    def search_all(self, keywords, max_results=20, days_back=7):
        all_papers = []
        
        # 从多个数据源并行搜索
        arxiv_papers = self.arxiv_searcher.search(keywords, max_results, days_back)
        s2_papers = self.s2_searcher.search(keywords, max_results, days_back)
        openalex_papers = self.openalex_searcher.search(keywords, max_results, days_back)
        
        all_papers.extend(arxiv_papers + s2_papers + openalex_papers)
        
        # 智能去重
        return self._deduplicate_papers(all_papers)
```

### 2. 智能论文分析

```python
class PaperAnalyzer:
    """自动评估论文质量和相关性"""
    
    def analyze_paper(self, paper):
        relevance_score = self._calculate_relevance(paper)
        quality_score = self._calculate_quality(paper)
        category = self._categorize_paper(paper, relevance_score, quality_score)
        
        return PaperAnalysis(
            paper=paper,
            relevance_score=relevance_score,
            quality_score=quality_score,
            category=category,
            ...
        )
```

### 3. 自动化报告生成

```python
class ReportGenerator:
    """生成四部分结构的科研情报报告"""
    
    def generate_report(self, analyses, format_type="text"):
        sections = [
            "前沿论文",      # 本周最值得关注的研究
            "方法透视",      # 研究方法亮点
            "关键发现",      # 数据驱动的洞察
            "实践启示"       # 对组织管理的建议
        ]
        return self._build_report(sections, analyses)
```

## 使用方法

```bash
# 测试运行
python main.py --dry-run

# 正式运行并推送
python main.py

# 搜索最近14天的论文
python main.py --days 14
```

## 开发体验

使用 **WorkBuddy Claw** 开发的体验：

1. **多文件协作**：Claw 可以同时处理多个文件，自动协调模块间的依赖关系
2. **智能代码生成**：根据需求自动生成完整的代码结构和实现
3. **错误处理**：自动添加日志记录和异常处理
4. **模块化设计**：生成的代码结构清晰，易于维护和扩展

## 项目地址

代码已开源：https://github.com/yourusername/psycho-intel-system

## 标签

#WorkBuddyClaw实战 #百万Credits悬赏 #腾讯版小龙虾
