"""
智能科研情报自动追踪系统 - 报告生成器
========================================
生成结构化的科研情报报告，支持多种格式
"""

from datetime import datetime
from typing import List, Dict, Any
import logging

from paper_analyzer import PaperAnalysis
from config import report_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """科研情报报告生成器"""
    
    def __init__(self, config=None):
        """
        初始化报告生成器
        
        Args:
            config: 报告配置对象
        """
        self.config = config or report_config
    
    def generate_report(self, analyses: List[PaperAnalysis], 
                       format_type: str = "text") -> str:
        """
        生成完整报告
        
        Args:
            analyses: 论文分析结果列表
            format_type: 输出格式，支持 "text"、"markdown"
        
        Returns:
            报告字符串
        """
        if format_type == "markdown":
            return self._generate_markdown_report(analyses)
        else:
            return self._generate_text_report(analyses)
    
    def _generate_text_report(self, analyses: List[PaperAnalysis]) -> str:
        """
        生成纯文本格式报告（适合微信推送）
        
        Args:
            analyses: 论文分析结果列表
        
        Returns:
            纯文本报告
        """
        # 生成标题
        title = self.config.REPORT_TITLE_TEMPLATE.format(
            date=datetime.now().strftime("%Y年%m月%d日")
        )
        
        # 生成各部分内容
        sections_content = []
        
        for section_config in self.config.SECTIONS:
            section_name = section_config["name"]
            section_icon = section_config["icon"]
            section_desc = section_config["description"]
            max_papers = section_config["max_papers"]
            
            # 获取该分类的论文
            section_papers = [
                a for a in analyses 
                if a.category == section_name
            ][:max_papers]
            
            if not section_papers:
                continue
            
            # 生成该部分内容
            section_content = self._generate_section_text(
                section_icon, section_name, section_desc, section_papers
            )
            sections_content.append(section_content)
        
        # 如果没有找到任何论文
        if not sections_content:
            return f"{title}\n\n本期暂无相关研究进展。"
        
        # 组装完整报告
        report = f"{title}\n\n"
        report += f"📅 报告时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        report += f"📊 本期收录：{len(analyses)} 篇论文\n\n"
        report += "=" * 40 + "\n\n"
        report += "\n\n".join(sections_content)
        report += "\n\n" + "=" * 40 + "\n"
        report += "\n💡 本报告由智能科研情报系统自动生成\n"
        report += "🔍 数据来源：arXiv、Semantic Scholar、OpenAlex\n"
        
        return report
    
    def _generate_section_text(self, icon: str, name: str, 
                              description: str, 
                              papers: List[PaperAnalysis]) -> str:
        """
        生成单个部分的文本内容
        
        Args:
            icon: 部分图标
            name: 部分名称
            description: 部分描述
            papers: 该部分的论文列表
        
        Returns:
            部分文本内容
        """
        lines = []
        lines.append(f"{icon} 【{name}】")
        lines.append(f"   {description}")
        lines.append("")
        
        for i, analysis in enumerate(papers, 1):
            paper = analysis.paper
            lines.append(f"{i}. {paper.title}")
            lines.append(f"   👤 作者：{', '.join(paper.authors[:3])}")
            if len(paper.authors) > 3:
                lines.append(f"      等 {len(paper.authors)} 位作者")
            
            lines.append(f"   📅 发表：{paper.published.strftime('%Y-%m-%d')}")
            lines.append(f"   📊 引用：{paper.citation_count} 次")
            lines.append(f"   🔗 链接：{paper.url}")
            
            # 添加关键信息
            if analysis.key_findings and analysis.key_findings[0] != "摘要中未明确提及具体发现":
                lines.append(f"   💡 关键发现：{analysis.key_findings[0][:100]}...")
            
            if analysis.methodology != "未明确说明":
                lines.append(f"   🔬 研究方法：{analysis.methodology}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _generate_markdown_report(self, analyses: List[PaperAnalysis]) -> str:
        """
        生成Markdown格式报告
        
        Args:
            analyses: 论文分析结果列表
        
        Returns:
            Markdown格式报告
        """
        title = self.config.REPORT_TITLE_TEMPLATE.format(
            date=datetime.now().strftime("%Y年%m月%d日")
        )
        
        lines = []
        lines.append(f"# {title}")
        lines.append("")
        lines.append(f"**报告时间**：{datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append(f"**本期收录**：{len(analyses)} 篇论文")
        lines.append("")
        lines.append("---")
        lines.append("")
        
        for section_config in self.config.SECTIONS:
            section_name = section_config["name"]
            section_icon = section_config["icon"]
            section_desc = section_config["description"]
            max_papers = section_config["max_papers"]
            
            section_papers = [
                a for a in analyses 
                if a.category == section_name
            ][:max_papers]
            
            if not section_papers:
                continue
            
            lines.append(f"## {section_icon} {section_name}")
            lines.append(f"*{section_desc}*")
            lines.append("")
            
            for i, analysis in enumerate(section_papers, 1):
                paper = analysis.paper
                lines.append(f"### {i}. {paper.title}")
                lines.append("")
                lines.append(f"- **作者**：{', '.join(paper.authors)}")
                lines.append(f"- **发表时间**：{paper.published.strftime('%Y-%m-%d')}")
                lines.append(f"- **引用次数**：{paper.citation_count}")
                lines.append(f"- **来源**：{paper.source}")
                lines.append(f"- **链接**：[查看论文]({paper.url})")
                lines.append("")
                
                lines.append("**摘要**：")
                lines.append(f"> {paper.abstract}")
                lines.append("")
                
                if analysis.key_findings:
                    lines.append("**关键发现**：")
                    for finding in analysis.key_findings[:2]:
                        lines.append(f"- {finding}")
                    lines.append("")
                
                if analysis.methodology != "未明确说明":
                    lines.append(f"**研究方法**：{analysis.methodology}")
                    lines.append("")
                
                lines.append("---")
                lines.append("")
        
        lines.append("## 关于本报告")
        lines.append("")
        lines.append("本报告由**智能科研情报系统**自动生成，追踪人机协作、认知负荷、决策分歧等领域的最新研究进展。")
        lines.append("")
        lines.append("**数据来源**：arXiv、Semantic Scholar、OpenAlex")
        lines.append("")
        
        return "\n".join(lines)
    
    def generate_summary(self, analyses: List[PaperAnalysis]) -> Dict[str, Any]:
        """
        生成报告摘要统计
        
        Args:
            analyses: 论文分析结果列表
        
        Returns:
            统计信息字典
        """
        if not analyses:
            return {
                "total_papers": 0,
                "categories": {},
                "sources": {},
                "avg_quality": 0,
                "avg_relevance": 0
            }
        
        # 分类统计
        categories = {}
        for analysis in analyses:
            cat = analysis.category
            categories[cat] = categories.get(cat, 0) + 1
        
        # 数据源统计
        sources = {}
        for analysis in analyses:
            src = analysis.paper.source
            sources[src] = sources.get(src, 0) + 1
        
        # 平均评分
        avg_quality = sum(a.quality_score for a in analyses) / len(analyses)
        avg_relevance = sum(a.relevance_score for a in analyses) / len(analyses)
        
        return {
            "total_papers": len(analyses),
            "categories": categories,
            "sources": sources,
            "avg_quality": round(avg_quality, 2),
            "avg_relevance": round(avg_relevance, 2)
        }


# 便捷函数
def create_generator(config=None) -> ReportGenerator:
    """创建报告生成器实例"""
    return ReportGenerator(config=config)
