"""
智能科研情报自动追踪系统 - 主程序
====================================
整合所有模块，提供命令行接口
"""

import argparse
import sys
from datetime import datetime
from typing import Optional
import logging

# 导入自定义模块
from config import search_config, wechat_config, report_config
from search_engine import create_searcher
from paper_analyzer import create_analyzer
from report_generator import create_generator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PsychoIntelSystem:
    """智能科研情报系统主类"""
    
    def __init__(self):
        self.searcher = create_searcher(s2_api_key=search_config.S2_API_KEY)
        self.analyzer = create_analyzer(target_keywords=self._get_all_keywords())
        self.generator = create_generator(config=report_config)
    
    def _get_all_keywords(self) -> list:
        """获取所有关键词"""
        all_keywords = []
        for keywords in search_config.KEYWORDS.values():
            all_keywords.extend(keywords)
        return list(set(all_keywords))
    
    def run(self, dry_run: bool = False, days_back: int = 7) -> str:
        """
        运行完整流程
        
        Args:
            dry_run: 是否为测试模式（不发送微信）
            days_back: 搜索最近N天的论文
        
        Returns:
            生成的报告内容
        """
        logger.info("=" * 50)
        logger.info("智能科研情报系统启动")
        logger.info(f"模式：{'测试' if dry_run else '正式'}")
        logger.info(f"搜索时间范围：最近{days_back}天")
        logger.info("=" * 50)
        
        # 1. 搜索论文
        logger.info("\n[1/4] 正在搜索论文...")
        papers = self.searcher.search_multiple_queries(
            keyword_combinations=search_config.SEARCH_COMBINATIONS,
            max_results_per_query=10,
            days_back=days_back
        )
        
        if not papers:
            logger.warning("未找到相关论文")
            return "本期暂无相关研究进展。"
        
        logger.info(f"✓ 共找到 {len(papers)} 篇论文")
        
        # 2. 分析论文
        logger.info("\n[2/4] 正在分析论文...")
        analyses = self.analyzer.analyze_papers(papers)
        logger.info(f"✓ 完成 {len(analyses)} 篇论文分析")
        
        # 3. 生成报告
        logger.info("\n[3/4] 正在生成报告...")
        report = self.generator.generate_report(analyses, format_type="text")
        logger.info("✓ 报告生成完成")
        
        # 4. 发送报告（如果不是测试模式）
        if not dry_run and wechat_config.ENABLE_PUSH:
            logger.info("\n[4/4] 正在发送报告...")
            self._send_report(report)
            logger.info("✓ 报告发送完成")
        else:
            if dry_run:
                logger.info("\n[4/4] 测试模式：跳过发送")
            else:
                logger.info("\n[4/4] 微信推送未启用，跳过发送")
        
        # 生成统计摘要
        summary = self.generator.generate_summary(analyses)
        logger.info("\n" + "=" * 50)
        logger.info("报告摘要：")
        logger.info(f"  - 收录论文：{summary['total_papers']} 篇")
        logger.info(f"  - 分类统计：{summary['categories']}")
        logger.info(f"  - 数据来源：{summary['sources']}")
        logger.info(f"  - 平均质量：{summary['avg_quality']}")
        logger.info(f"  - 平均相关性：{summary['avg_relevance']}")
        logger.info("=" * 50)
        
        return report
    
    def _send_report(self, report: str) -> bool:
        """
        发送报告到微信
        
        Args:
            report: 报告内容
        
        Returns:
            是否发送成功
        """
        try:
            # 这里可以集成微信发送模块
            # 由于微信API需要配置，这里仅作示例
            logger.info("微信推送功能需要配置 CORP_ID、CORP_SECRET 和 AGENT_ID")
            logger.info("请设置环境变量后重试")
            return False
        except Exception as e:
            logger.error(f"发送报告失败: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='智能科研情报自动追踪系统',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 测试运行（仅生成报告，不发送）
  python main.py --dry-run
  
  # 正式运行并推送
  python main.py
  
  # 搜索最近14天的论文
  python main.py --days 14
        """
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='测试模式：生成报告但不发送微信'
    )
    
    parser.add_argument(
        '--days', '-n',
        type=int,
        default=7,
        help='搜索最近N天的论文（默认：7）'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='将报告保存到指定文件'
    )
    
    args = parser.parse_args()
    
    # 创建系统实例并运行
    system = PsychoIntelSystem()
    
    try:
        report = system.run(dry_run=args.dry_run, days_back=args.days)
        
        # 输出报告到控制台
        print("\n" + "=" * 60)
        print("生成的报告内容：")
        print("=" * 60)
        print(report.encode('utf-8').decode('utf-8'))
        print("=" * 60)
        
        # 保存到文件（如果指定）
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n✓ 报告已保存到: {args.output}")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        return 1
    except Exception as e:
        logger.error(f"运行出错: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
