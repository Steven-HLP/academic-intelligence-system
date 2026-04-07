"""
智能科研情报自动追踪系统 - 论文分析器
========================================
对搜索到的论文进行质量评估、相关性分析和分类
"""

import re
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging

from search_engine import Paper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class PaperAnalysis:
    """论文分析结果数据类"""
    paper: Paper
    relevance_score: float  # 0-1的相关性评分
    quality_score: float  # 0-1的质量评分
    category: str  # 分类：前沿论文、方法透视、关键发现、实践启示
    key_findings: List[str]  # 关键发现
    methodology: str  # 研究方法
    practical_implications: List[str]  # 实践启示


class PaperAnalyzer:
    """论文分析器"""
    
    # 研究方法关键词
    METHODOLOGY_KEYWORDS = {
        "experimental": ["experiment", "experimental", "randomized", "control group", "treatment group"],
        "survey": ["survey", "questionnaire", " Likert", "self-report"],
        "interview": ["interview", "qualitative", "thematic analysis", "grounded theory"],
        "simulation": ["simulation", "agent-based", "computational model"],
        "meta_analysis": ["meta-analysis", "systematic review", "meta analysis"],
        "field_study": ["field study", "naturalistic", "ethnography", "case study"]
    }
    
    # 实践启示关键词
    PRACTICE_KEYWORDS = [
        "implication", "recommendation", "practice", "managerial", "organizational",
        "design guideline", "implication for design", "takeaway", "lesson learned"
    ]
    
    def __init__(self, target_keywords: List[str] = None):
        """
        初始化分析器
        
        Args:
            target_keywords: 目标关键词列表，用于计算相关性
        """
        self.target_keywords = target_keywords or []
    
    def analyze_paper(self, paper: Paper) -> PaperAnalysis:
        """
        分析单篇论文
        
        Args:
            paper: Paper对象
        
        Returns:
            PaperAnalysis对象
        """
        # 计算相关性评分
        relevance_score = self._calculate_relevance(paper)
        
        # 计算质量评分
        quality_score = self._calculate_quality(paper)
        
        # 确定分类
        category = self._categorize_paper(paper, relevance_score, quality_score)
        
        # 提取关键发现
        key_findings = self._extract_key_findings(paper)
        
        # 识别研究方法
        methodology = self._identify_methodology(paper)
        
        # 提取实践启示
        practical_implications = self._extract_practical_implications(paper)
        
        return PaperAnalysis(
            paper=paper,
            relevance_score=relevance_score,
            quality_score=quality_score,
            category=category,
            key_findings=key_findings,
            methodology=methodology,
            practical_implications=practical_implications
        )
    
    def analyze_papers(self, papers: List[Paper]) -> List[PaperAnalysis]:
        """
        批量分析论文
        
        Args:
            papers: Paper对象列表
        
        Returns:
            PaperAnalysis对象列表
        """
        analyses = []
        for paper in papers:
            try:
                analysis = self.analyze_paper(paper)
                analyses.append(analysis)
            except Exception as e:
                logger.error(f"Error analyzing paper '{paper.title}': {e}")
        
        # 按综合评分排序（相关性*质量）
        analyses.sort(key=lambda x: x.relevance_score * x.quality_score, reverse=True)
        
        return analyses
    
    def _calculate_relevance(self, paper: Paper) -> float:
        """
        计算论文与目标主题的相关性
        
        Args:
            paper: Paper对象
        
        Returns:
            0-1的相关性评分
        """
        if not self.target_keywords:
            return 0.5  # 默认中等相关性
        
        # 合并标题和摘要
        text = (paper.title + " " + paper.abstract).lower()
        
        # 计算关键词匹配
        matched_keywords = 0
        total_weight = 0
        
        for keyword in self.target_keywords:
            weight = 1.0
            # 标题匹配权重更高
            if keyword.lower() in paper.title.lower():
                weight = 2.0
            
            if keyword.lower() in text:
                matched_keywords += weight
            
            total_weight += weight
        
        # 计算相关性得分
        if total_weight > 0:
            relevance = matched_keywords / total_weight
        else:
            relevance = 0.0
        
        # 归一化到0-1
        return min(1.0, max(0.0, relevance))
    
    def _calculate_quality(self, paper: Paper) -> float:
        """
        计算论文质量评分
        
        Args:
            paper: Paper对象
        
        Returns:
            0-1的质量评分
        """
        score = 0.5  # 基础分
        
        # 引用数加分
        if paper.citation_count > 100:
            score += 0.2
        elif paper.citation_count > 50:
            score += 0.15
        elif paper.citation_count > 10:
            score += 0.1
        
        # 发表时间加分（越新越好）
        days_since_published = (datetime.now() - paper.published).days
        if days_since_published < 7:
            score += 0.15
        elif days_since_published < 30:
            score += 0.1
        elif days_since_published < 90:
            score += 0.05
        
        # 摘要长度加分（信息量大）
        if len(paper.abstract) > 1000:
            score += 0.1
        elif len(paper.abstract) > 500:
            score += 0.05
        
        # 期刊/会议加分
        high_quality_venues = [
            "CHI", "CSCW", "UbiComp", "IMWUT", "TOCHI", "Human Factors",
            "Nature", "Science", "PNAS", "Psychological Science"
        ]
        for venue in high_quality_venues:
            if venue.lower() in paper.venue.lower():
                score += 0.1
                break
        
        return min(1.0, score)
    
    def _categorize_paper(self, paper: Paper, relevance: float, quality: float) -> str:
        """
        对论文进行分类
        
        Args:
            paper: Paper对象
            relevance: 相关性评分
            quality: 质量评分
        
        Returns:
            分类名称
        """
        abstract_lower = paper.abstract.lower()
        title_lower = paper.title.lower()
        
        # 检查是否是方法论文
        method_indicators = ["method", "methodology", "framework", "model", "theory", "approach"]
        if any(ind in abstract_lower for ind in method_indicators) and relevance > 0.6:
            return "方法透视"
        
        # 检查是否有实践启示
        practice_indicators = ["implication", "recommendation", "practice", "design", "guideline"]
        if any(ind in abstract_lower for ind in practice_indicators) and quality > 0.6:
            return "实践启示"
        
        # 检查是否是重要发现
        finding_indicators = ["finding", "result", "effect", "impact", "significant"]
        if any(ind in abstract_lower for ind in finding_indicators) and quality > 0.7:
            return "关键发现"
        
        # 默认分类为前沿论文
        return "前沿论文"
    
    def _extract_key_findings(self, paper: Paper) -> List[str]:
        """
        从摘要中提取关键发现
        
        Args:
            paper: Paper对象
        
        Returns:
            关键发现列表
        """
        findings = []
        abstract = paper.abstract
        
        # 查找结果相关的句子
        result_patterns = [
            r"[Rr]esults?\s+(?:show|indicate|demonstrate|suggest|reveal)[^.]*\.",
            r"[Ww]e\s+(?:found|find|observed|discovered)[^.]*\.",
 r"[Tt]he\s+(?:finding|result)[^.]*\.",
            r"[Ss]ignificant(?:ly)?\s+[^.]*\."
        ]
        
        for pattern in result_patterns:
            matches = re.findall(pattern, abstract)
            findings.extend(matches[:2])  # 每个模式最多取2个
        
        # 去重并限制数量
        findings = list(set(findings))[:3]
        
        return findings if findings else ["摘要中未明确提及具体发现"]
    
    def _identify_methodology(self, paper: Paper) -> str:
        """
        识别论文使用的研究方法
        
        Args:
            paper: Paper对象
        
        Returns:
            研究方法描述
        """
        abstract_lower = paper.abstract.lower()
        
        detected_methods = []
        for method_type, keywords in self.METHODOLOGY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in abstract_lower:
                    detected_methods.append(method_type)
                    break
        
        if detected_methods:
            method_names = {
                "experimental": "实验研究",
                "survey": "问卷调查",
                "interview": "访谈研究",
                "simulation": "仿真模拟",
                "meta_analysis": "元分析",
                "field_study": "实地研究"
            }
            return "、".join([method_names.get(m, m) for m in detected_methods[:2]])
        
        return "未明确说明"
    
    def _extract_practical_implications(self, paper: Paper) -> List[str]:
        """
        提取实践启示
        
        Args:
            paper: Paper对象
        
        Returns:
            实践启示列表
        """
        implications = []
        abstract = paper.abstract.lower()
        
        # 查找启示相关的句子
        impl_patterns = [
            r"[Ii]mplication[^.]*\.",
            r"[Rr]ecommendation[^.]*\.",
            r"[Pp]ractical[^.]*\.",
            r"[Dd]esign[^.]*guideline[^.]*\."
        ]
        
        for pattern in impl_patterns:
            matches = re.findall(pattern, abstract)
            implications.extend(matches[:2])
        
        implications = list(set(implications))[:2]
        
        return implications if implications else ["摘要中未明确提及实践启示"]
    
    def filter_high_quality_papers(self, analyses: List[PaperAnalysis], 
                                   min_relevance: float = 0.4,
                                   min_quality: float = 0.3) -> List[PaperAnalysis]:
        """
        筛选高质量论文
        
        Args:
            analyses: PaperAnalysis对象列表
            min_relevance: 最小相关性阈值
            min_quality: 最小质量阈值
        
        Returns:
            筛选后的PaperAnalysis对象列表
        """
        filtered = [
            a for a in analyses 
            if a.relevance_score >= min_relevance and a.quality_score >= min_quality
        ]
        
        # 按综合评分排序
        filtered.sort(key=lambda x: x.relevance_score * x.quality_score, reverse=True)
        
        return filtered
    
    def get_papers_by_category(self, analyses: List[PaperAnalysis], 
                               category: str, 
                               limit: int = 5) -> List[PaperAnalysis]:
        """
        按分类获取论文
        
        Args:
            analyses: PaperAnalysis对象列表
            category: 分类名称
            limit: 最大返回数量
        
        Returns:
            指定分类的PaperAnalysis对象列表
        """
        category_papers = [a for a in analyses if a.category == category]
        category_papers.sort(key=lambda x: x.relevance_score * x.quality_score, reverse=True)
        return category_papers[:limit]


# 便捷函数
def create_analyzer(target_keywords: List[str] = None) -> PaperAnalyzer:
    """创建论文分析器实例"""
    return PaperAnalyzer(target_keywords=target_keywords)
