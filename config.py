"""
智能科研情报自动追踪系统 - 配置文件
=====================================
包含所有系统配置参数，包括搜索关键词、API密钥、报告模板等
"""

import os
from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class SearchConfig:
    """搜索配置类"""
    
    # 核心科研主题关键词（中英文）
    KEYWORDS: Dict[str, List[str]] = None
    
    def __post_init__(self):
        self.KEYWORDS = {
            "人机协作": [
                "human-AI collaboration",
                "human-AI teaming",
                "human-machine collaboration",
                "human-automation interaction",
                "human-AI interaction",
                "人机协作",
                "人机交互"
            ],
            "认知负荷": [
                "cognitive load",
                "cognitive workload",
                "mental workload",
                "cognitive demand",
                "cognitive burden",
                "认知负荷",
                "认知负荷理论"
            ],
            "决策分歧": [
                "decision divergence",
                "decision conflict",
                "disagreement",
                "decision disagreement",
                "decision discrepancy",
                "决策分歧",
                "决策冲突"
            ],
            "任务复杂性": [
                "task complexity",
                "task difficulty",
                "complex task",
                "task intricacy",
                "任务复杂性",
                "任务难度"
            ],
            "团队绩效": [
                "team performance",
                "group performance",
                "team effectiveness",
                "collaborative performance",
                "团队绩效",
                "团队效能"
            ]
        }
        
        # 搜索组合策略
        self.SEARCH_COMBINATIONS = [
            ["human-AI collaboration", "cognitive load"],
            ["human-AI collaboration", "team performance"],
            ["cognitive load", "decision divergence"],
            ["human-AI teaming", "task complexity"],
            ["human-automation interaction", "team performance"],
            ["decision divergence", "task complexity"]
        ]
        
        # 搜索参数
        self.MAX_RESULTS_PER_QUERY: int = 20
        self.DAYS_BACK: int = 7  # 搜索最近7天的论文
        self.MIN_CITATIONS: int = 0  # 最小引用数（0表示不限制）
        
        # arXiv 配置
        self.ARXIV_CATEGORIES: List[str] = [
            "cs.HC",  # Human-Computer Interaction
            "cs.AI",  # Artificial Intelligence
            "cs.CY",  # Computers and Society
            "cs.MA",  # Multiagent Systems
            "cs.IR",  # Information Retrieval
        ]
        
        # Semantic Scholar 配置
        self.S2_API_KEY: str = os.getenv("S2_API_KEY", "")
        self.S2_FIELDS: List[str] = [
            "paperId",
            "title",
            "abstract",
            "authors",
            "year",
            "citationCount",
            "referenceCount",
            "fieldsOfStudy",
            "publicationTypes",
            "journal",
            "venue",
            "url"
        ]


@dataclass
class WeChatConfig:
    """微信推送配置类"""
    
    # 企业微信配置
    CORP_ID: str = os.getenv("WECHAT_CORP_ID", "")
    CORP_SECRET: str = os.getenv("WECHAT_CORP_SECRET", "")
    AGENT_ID: str = os.getenv("WECHAT_AGENT_ID", "")
    
    # 推送设置
    ENABLE_PUSH: bool = os.getenv("ENABLE_WECHAT_PUSH", "false").lower() == "true"
    MAX_MESSAGE_LENGTH: int = 2048  # 微信单条消息最大长度
    
    # 接收人设置
    TO_USER: str = "@all"  # 发送给所有人，或指定用户ID


@dataclass
class ReportConfig:
    """报告配置类"""
    
    # 报告标题模板
    REPORT_TITLE_TEMPLATE: str = "【科研情报内参】{date} 人机协作与认知科学前沿追踪"
    
    # 报告结构配置
    SECTIONS: List[Dict[str, Any]] = None
    
    def __post_init__(self):
        self.SECTIONS = [
            {
                "name": "前沿论文",
                "icon": "📄",
                "description": "本周最值得关注的心理学/人因工程研究",
                "max_papers": 5
            },
            {
                "name": "方法透视",
                "icon": "🔬",
                "description": "研究方法亮点（Cognitive Load Theory、Task Complexity Model 等）",
                "max_papers": 3
            },
            {
                "name": "关键发现",
                "icon": "💡",
                "description": "数据驱动的洞察（效应量、样本量、研究场景）",
                "max_papers": 3
            },
            {
                "name": "实践启示",
                "icon": "🎯",
                "description": "对企业和组织管理的建议",
                "max_papers": 2
            }
        ]
        
        # 报告模板
        self.TEMPLATE = """
{title}

生成时间：{timestamp}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{content}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本报告由智能科研情报系统自动生成
数据来源：arXiv、Semantic Scholar、CNKI等
"""


# 实例化配置
search_config = SearchConfig()
wechat_config = WeChatConfig()
report_config = ReportConfig()
