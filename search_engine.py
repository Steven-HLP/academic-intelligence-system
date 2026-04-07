"""
智能科研情报自动追踪系统 - 搜索引擎模块
========================================
支持多源搜索：arXiv、Semantic Scholar、OpenAlex
"""

import requests
import arxiv
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Paper:
    """论文数据类"""
    title: str
    authors: List[str]
    abstract: str
    url: str
    published: datetime
    source: str  # 'arxiv', 'semantic_scholar', 'openalex'
    citation_count: int = 0
    keywords: List[str] = None
    venue: str = ""
    
    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []


class ArXivSearcher:
    """arXiv 搜索引擎"""
    
    def __init__(self, categories: List[str] = None):
        self.categories = categories or ["cs.HC", "cs.AI", "cs.CY"]
        self.client = arxiv.Client()
    
    def search(self, keywords: List[str], max_results: int = 20, days_back: int = 7) -> List[Paper]:
        """
        搜索arXiv论文
        
        Args:
            keywords: 关键词列表
            max_results: 最大返回结果数
            days_back: 搜索最近N天的论文
        
        Returns:
            Paper对象列表
        """
        try:
            # 构建查询字符串
            query_parts = []
            for keyword in keywords:
                query_parts.append(f'all:"{keyword}"')
            query = " AND ".join(query_parts)
            
            # 添加分类限制
            cat_query = " OR ".join([f"cat:{cat}" for cat in self.categories])
            full_query = f"({query}) AND ({cat_query})"
            
            logger.info(f"Searching arXiv with query: {full_query}")
            
            # 执行搜索
            search = arxiv.Search(
                query=full_query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate,
                sort_order=arxiv.SortOrder.Descending
            )
            
            papers = []
            cutoff_date = datetime.now() - timedelta(days=days_back)
            
            for result in self.client.results(search):
                # 检查日期
                if result.published < cutoff_date:
                    continue
                
                paper = Paper(
                    title=result.title,
                    authors=[str(author) for author in result.authors],
                    abstract=result.summary[:500] + "..." if len(result.summary) > 500 else result.summary,
                    url=result.entry_id,
                    published=result.published,
                    source="arxiv",
                    citation_count=0,  # arXiv不提供引用数
                    keywords=keywords
                )
                papers.append(paper)
            
            logger.info(f"Found {len(papers)} papers from arXiv")
            return papers
            
        except Exception as e:
            logger.error(f"Error searching arXiv: {e}")
            return []


class SemanticScholarSearcher:
    """Semantic Scholar 搜索引擎"""
    
    BASE_URL = "https://api.semanticscholar.org/graph/v1"
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.headers = {}
        if api_key:
            self.headers["x-api-key"] = api_key
    
    def search(self, keywords: List[str], max_results: int = 20, 
               fields: List[str] = None, days_back: int = 7) -> List[Paper]:
        """
        搜索Semantic Scholar论文
        
        Args:
            keywords: 关键词列表
            max_results: 最大返回结果数
            fields: 返回的字段列表
            days_back: 搜索最近N天的论文
        
        Returns:
            Paper对象列表
        """
        try:
            if fields is None:
                fields = ["title", "authors", "abstract", "year", "citationCount", 
                         "venue", "url", "publicationDate"]
            
            query = " ".join(keywords)
            url = f"{self.BASE_URL}/paper/search"
            
            params = {
                "query": query,
                "fields": ",".join(fields),
                "limit": max_results,
                "sort": "publicationDate:desc"
            }
            
            logger.info(f"Searching Semantic Scholar with query: {query}")
            
            response = requests.get(url, params=params, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            papers = []
            cutoff_date = datetime.now() - timedelta(days=days_back)
            
            for item in data.get("data", []):
                # 解析日期
                pub_date_str = item.get("publicationDate")
                if pub_date_str:
                    try:
                        pub_date = datetime.strptime(pub_date_str, "%Y-%m-%d")
                        if pub_date < cutoff_date:
                            continue
                    except ValueError:
                        # 如果日期解析失败，使用年份
                        year = item.get("year", 0)
                        if year < datetime.now().year:
                            continue
                        pub_date = datetime(year, 1, 1)
                else:
                    pub_date = datetime.now()
                
                # 解析作者
                authors = []
                for author in item.get("authors", [])[:3]:  # 只取前3个作者
                    name = author.get("name", "")
                    if name:
                        authors.append(name)
                
                paper = Paper(
                    title=item.get("title", "Untitled"),
                    authors=authors if authors else ["Unknown"],
                    abstract=item.get("abstract", "No abstract available")[:500] + "...",
                    url=item.get("url", ""),
                    published=pub_date,
                    source="semantic_scholar",
                    citation_count=item.get("citationCount", 0),
                    venue=item.get("venue", ""),
                    keywords=keywords
                )
                papers.append(paper)
            
            logger.info(f"Found {len(papers)} papers from Semantic Scholar")
            return papers
            
        except Exception as e:
            logger.error(f"Error searching Semantic Scholar: {e}")
            return []


class OpenAlexSearcher:
    """OpenAlex 搜索引擎（免费开源学术数据库）"""
    
    BASE_URL = "https://api.openalex.org"
    
    def search(self, keywords: List[str], max_results: int = 20, days_back: int = 7) -> List[Paper]:
        """
        搜索OpenAlex论文
        
        Args:
            keywords: 关键词列表
            max_results: 最大返回结果数
            days_back: 搜索最近N天的论文
        
        Returns:
            Paper对象列表
        """
        try:
            query = " ".join(keywords)
            url = f"{self.BASE_URL}/works"
            
            # 计算日期范围
            from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
            
            params = {
                "search": query,
                "per-page": max_results,
                "sort": "publication_date:desc",
                "filter": f"from_publication_date:{from_date}"
            }
            
            logger.info(f"Searching OpenAlex with query: {query}")
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            papers = []
            
            for item in data.get("results", []):
                # 解析日期
                pub_date_str = item.get("publication_date")
                if pub_date_str:
                    try:
                        pub_date = datetime.strptime(pub_date_str, "%Y-%m-%d")
                    except ValueError:
                        pub_date = datetime.now()
                else:
                    pub_date = datetime.now()
                
                # 解析作者
                authors = []
                for authorship in item.get("authorships", [])[:3]:
                    author = authorship.get("author", {})
                    name = author.get("display_name", "")
                    if name:
                        authors.append(name)
                
                # 获取引用数
                cited_by_count = item.get("cited_by_count", 0)
                
                # 获取URL
                openalex_url = item.get("id", "")
                
                paper = Paper(
                    title=item.get("display_name", "Untitled"),
                    authors=authors if authors else ["Unknown"],
                    abstract=item.get("abstract", "No abstract available")[:500] + "...",
                    url=openalex_url,
                    published=pub_date,
                    source="openalex",
                    citation_count=cited_by_count,
                    venue=item.get("host_venue", {}).get("display_name", ""),
                    keywords=keywords
                )
                papers.append(paper)
            
            logger.info(f"Found {len(papers)} papers from OpenAlex")
            return papers
            
        except Exception as e:
            logger.error(f"Error searching OpenAlex: {e}")
            return []


class MultiSourceSearcher:
    """多源搜索引擎整合"""
    
    def __init__(self, s2_api_key: Optional[str] = None):
        self.arxiv_searcher = ArXivSearcher()
        self.s2_searcher = SemanticScholarSearcher(api_key=s2_api_key)
        self.openalex_searcher = OpenAlexSearcher()
    
    def search_all(self, keywords: List[str], max_results_per_source: int = 20, 
                   days_back: int = 7) -> List[Paper]:
        """
        从所有数据源搜索论文
        
        Args:
            keywords: 关键词列表
            max_results_per_source: 每个数据源的最大结果数
            days_back: 搜索最近N天的论文
        
        Returns:
            去重后的Paper对象列表
        """
        all_papers = []
        
        # 从arXiv搜索
        arxiv_papers = self.arxiv_searcher.search(keywords, max_results_per_source, days_back)
        all_papers.extend(arxiv_papers)
        
        # 从Semantic Scholar搜索
        s2_papers = self.s2_searcher.search(keywords, max_results_per_source, days_back=days_back)
        all_papers.extend(s2_papers)
        
        # 从OpenAlex搜索
        openalex_papers = self.openalex_searcher.search(keywords, max_results_per_source, days_back)
        all_papers.extend(openalex_papers)
        
        # 去重（基于标题相似度）
        unique_papers = self._deduplicate_papers(all_papers)
        
        # 按发表时间排序
        unique_papers.sort(key=lambda x: x.published, reverse=True)
        
        logger.info(f"Total unique papers after deduplication: {len(unique_papers)}")
        return unique_papers
    
    def search_multiple_queries(self, keyword_combinations: List[List[str]], 
                                max_results_per_query: int = 10,
                                days_back: int = 7) -> List[Paper]:
        """
        执行多个查询组合搜索
        
        Args:
            keyword_combinations: 关键词组合列表，每个组合是一个关键词列表
            max_results_per_query: 每个查询的最大结果数
            days_back: 搜索最近N天的论文
        
        Returns:
            合并去重后的Paper对象列表
        """
        all_papers = []
        
        for keywords in keyword_combinations:
            papers = self.search_all(keywords, max_results_per_query, days_back)
            all_papers.extend(papers)
            time.sleep(1)  # 避免请求过快
        
        # 去重
        unique_papers = self._deduplicate_papers(all_papers)
        unique_papers.sort(key=lambda x: x.published, reverse=True)
        
        return unique_papers
    
    def _deduplicate_papers(self, papers: List[Paper]) -> List[Paper]:
        """
        基于标题相似度去重
        
        Args:
            papers: Paper对象列表
        
        Returns:
            去重后的Paper对象列表
        """
        seen_titles = set()
        unique_papers = []
        
        for paper in papers:
            # 标准化标题用于比较
            normalized_title = paper.title.lower().strip()
            normalized_title = "".join(c for c in normalized_title if c.isalnum())
            
            if normalized_title not in seen_titles:
                seen_titles.add(normalized_title)
                unique_papers.append(paper)
        
        return unique_papers


# 便捷函数
def create_searcher(s2_api_key: Optional[str] = None) -> MultiSourceSearcher:
    """创建多源搜索引擎实例"""
    return MultiSourceSearcher(s2_api_key=s2_api_key)
