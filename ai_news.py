import requests
from bs4 import BeautifulSoup
import pandas as pd
import datetime
import os
from markdown import markdown
from dateutil.relativedelta import relativedelta
import matplotlib.pyplot as plt
import numpy as np

# 配置参数
SAVE_PATH = "ai_weekly_reports"
CSV_FILE = "ai_weekly_records.csv"
RSS_FEEDS = [
    "https://feeds.feedburner.com/arXiv-org-AI",  # arXiv AI
    "https://www.reddit.com/r/MachineLearning/.rss",  # ML Subreddit
    "https://openai.com/blog/rss/",  # OpenAI Blog
    "https://aws.amazon.com/blogs/machine-learning/feed/",  # AWS ML
    "https://www.deepmind.com/blog/feed",  # DeepMind
    "https://huggingface.blog/feed"  # Hugging Face
]

def get_week_range():
    """获取本周的开始和结束日期"""
    today = datetime.date.today()
    start_of_week = today - datetime.timedelta(days=today.weekday())
    end_of_week = start_of_week + datetime.timedelta(days=6)
    return start_of_week, end_of_week

def parse_date(date_str):
    """解析各种格式的日期字符串"""
    try:
        # 尝试解析常见日期格式
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",  # RFC 822格式
            "%a, %d %b %Y %H:%M:%S %z",  # 带时区
            "%Y-%m-%dT%H:%M:%S%z",       # ISO 8601格式
            "%Y-%m-%d"
        ]
        
        for fmt in formats:
            try:
                return datetime.datetime.strptime(date_str, fmt).date()
            except:
                continue
        
        # 如果都不匹配，尝试使用dateutil解析器
        from dateutil import parser
        return parser.parse(date_str).date()
    except:
        return datetime.date.today()

def fetch_ai_news():
    """从多个来源获取本周AI资讯"""
    start_date, end_date = get_week_range()
    articles = []
    
    print(f"📅 收集本周({start_date} 至 {end_date})的AI资讯...")
    
    for rss_url in RSS_FEEDS:
        try:
            response = requests.get(rss_url, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            for item in soup.find_all('item'):
                title = item.title.text.strip() if item.title else "无标题"
                link = item.link.text.strip() if item.link else ""
                
                # 提取发布日期
                pub_date = datetime.date.today()
                if item.pubDate:
                    pub_date = parse_date(item.pubDate.text)
                elif item.date:
                    pub_date = parse_date(item.date.text)
                
                # 只收集本周的资讯
                if pub_date < start_date or pub_date > end_date:
                    continue
                
                # 提取描述
                description = ""
                if item.description:
                    description = item.description.text
                elif item.content_encoded:
                    description = item.content_encoded.text
                
                # 清理HTML标签
                description = BeautifulSoup(description, 'html.parser').get_text()[:300] + "..."
                
                # 提取来源名称
                source_name = rss_url.split('/')[-2] if len(rss_url.split('/')) > 2 else rss_url
                
                articles.append({
                    'title': title,
                    'link': link,
                    'source': source_name,
                    'date': pub_date.strftime("%Y-%m-%d"),
                    'description': description
                })
                
        except Exception as e:
            print(f"⚠️ 获取 {rss_url} 时出错: {str(e)}")
    
    # 按日期排序
    articles.sort(key=lambda x: x['date'], reverse=True)
    return articles

def generate_weekly_page(articles):
    """生成HTML周报页面"""
    if not os.path.exists(SAVE_PATH):
        os.makedirs(SAVE_PATH)
    
    start_date, end_date = get_week_range()
    week_number = start_date.isocalendar()[1]
    
    # 生成Markdown内容
    md_content = f"# AI周报 - {start_date} 至 {end_date} (第{week_number}周)\n\n"
    md_content += f"**收集时间**: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    md_content += f"**资讯总数**: {len(articles)}条\n\n"
    
    # 按日期分组
    grouped_articles = {}
    for article in articles:
        date = article['date']
        if date not in grouped_articles:
            grouped_articles[date] = []
        grouped_articles[date].append(article)
    
    # 按日期倒序排列
    sorted_dates = sorted(grouped_articles.keys(), reverse=True)
    
    for date in sorted_dates:
        md_content += f"## {date}\n\n"
        for article in grouped_articles[date]:
            md_content += f"### [{article['title']}]({article['link']})\n"
            md_content += f"**来源**: {article['source']}  \n"
            md_content += f"{article['description']}\n\n---\n\n"
    
    # 转换为HTML
    html_content = markdown(md_content)
    
    # 添加基本样式
    styled_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI周报 - {start_date} 至 {end_date}</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                max-width: 1000px; 
                margin: auto; 
                padding: 20px;
                background-color: #f8f9fa;
                color: #333;
            }}
            header {{ 
                background: linear-gradient(135deg, #3498db, #8e44ad);
                color: white;
                padding: 30px 40px;
                border-radius: 10px;
                margin-bottom: 30px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }}
            h1 {{ 
                margin: 0; 
                font-size: 2.2rem;
            }}
            .subtitle {{
                font-size: 1.2rem;
                opacity: 0.9;
                margin-top: 10px;
            }}
            .stats {{
                display: flex;
                justify-content: space-between;
                background: rgba(255,255,255,0.2);
                padding: 15px;
                border-radius: 8px;
                margin-top: 20px;
                font-size: 0.95rem;
            }}
            .article {{
                background: white;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 25px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                transition: transform 0.2s;
            }}
            .article:hover {{
                transform: translateY(-3px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            h2 {{ 
                color: #2c3e50; 
                border-bottom: 1px solid #eee;
                padding-bottom: 10px;
                margin-top: 40px;
            }}
            h3 {{ 
                color: #2980b9; 
                margin: 15px 0 10px;
            }}
            a {{ 
                color: #3498db; 
                text-decoration: none;
                font-weight: 600;
            }}
            a:hover {{ 
                text-decoration: underline;
            }}
            .source {{
                display: inline-block;
                background: #eaf2f8;
                color: #2980b9;
                padding: 3px 8px;
                border-radius: 4px;
                font-size: 0.85rem;
                margin: 5px 0;
            }}
            .description {{
                margin-top: 10px;
                line-height: 1.6;
                color: #555;
            }}
            footer {{
                text-align: center;
                margin-top: 40px;
                padding: 20px;
                color: #7f8c8d;
                font-size: 0.9rem;
                border-top: 1px solid #eee;
            }}
            .date-header {{
                display: flex;
                align-items: center;
                margin: 25px 0 15px;
            }}
            .date-header h2 {{
                margin: 0;
                border: none;
            }}
            .date-line {{
                flex-grow: 1;
                height: 1px;
                background: #ddd;
                margin-left: 15px;
            }}
        </style>
    </head>
    <body>
        <header>
            <h1>AI周报</h1>
            <div class="subtitle">{start_date} 至 {end_date} (第{week_number}周)</div>
            <div class="stats">
                <div>资讯总数: <strong>{len(articles)}</strong> 条</div>
                <div>来源数: <strong>{len(RSS_FEEDS)}</strong> 个</div>
                <div>生成时间: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
            </div>
        </header>
        
        {html_content}
        
        <footer>
            <p>本报告自动生成 | AI趋势分析工具</p>
        </footer>
    </body>
    </html>
    """
    
    # 保存HTML文件
    filename = os.path.join(SAVE_PATH, f"AI_Weekly_{start_date}_{end_date}.html")
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(styled_html)
    
    return filename

def update_csv(articles):
    """更新CSV数据记录"""
    if not articles:
        return
    
    df = pd.DataFrame(articles)
    start_date, end_date = get_week_range()
    df['week_start'] = start_date.strftime("%Y-%m-%d")
    df['week_end'] = end_date.strftime("%Y-%m-%d")
    
    # 添加新记录到CSV
    if os.path.exists(CSV_FILE):
        existing_df = pd.read_csv(CSV_FILE)
        # 避免重复添加本周数据
        if not existing_df.empty and existing_df.iloc[-1]['week_start'] == start_date.strftime("%Y-%m-%d"):
            print("✅ 本周数据已存在，跳过保存")
            return
        updated_df = pd.concat([existing_df, df], ignore_index=True)
    else:
        updated_df = df
    
    updated_df.to_csv(CSV_FILE, index=False)
    print(f"💾 已保存 {len(df)} 条新记录到 {CSV_FILE}")

def analyze_trends():
    """分析AI趋势并生成图表"""
    if not os.path.exists(CSV_FILE):
        print("⚠️ 无历史数据可供分析")
        return None
    
    df = pd.read_csv(CSV_FILE)
    if df.empty:
        return None
    
    # 确保日期列正确
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['week_start'] = pd.to_datetime(df['week_start'])
    
    # 按周统计资讯数量
    weekly_counts = df.groupby('week_start').size().reset_index(name='count')
    
    # 按来源统计资讯数量
    source_counts = df['source'].value_counts().reset_index()
    source_counts.columns = ['source', 'count']
    
    # 生成趋势图表
    plt.figure(figsize=(12, 6))
    plt.plot(weekly_counts['week_start'], weekly_counts['count'], 'o-', color='#3498db')
    plt.fill_between(weekly_counts['week_start'], weekly_counts['count'], color='#3498db', alpha=0.2)
    plt.title('AI资讯周趋势', fontsize=14)
    plt.xlabel('周开始日期', fontsize=12)
    plt.ylabel('资讯数量', fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.xticks(rotation=45)
    plt.tight_layout()
    trend_chart = os.path.join(SAVE_PATH, "ai_trends.png")
    plt.savefig(trend_chart, dpi=100)
    plt.close()
    
    # 生成来源分布图
    plt.figure(figsize=(10, 8))
    colors = plt.cm.Paired(np.linspace(0, 1, len(source_counts)))
    plt.pie(source_counts['count'], labels=source_counts['source'], autopct='%1.1f%%', 
            startangle=90, colors=colors, textprops={'fontsize': 10})
    plt.title('资讯来源分布', fontsize=14)
    plt.tight_layout()
    source_chart = os.path.join(SAVE_PATH, "ai_sources.png")
    plt.savefig(source_chart, dpi=100)
    plt.close()
    
    # 关键词分析
    from wordcloud import WordCloud
    from collections import Counter
    all_titles = ' '.join(df['title'].dropna().astype(str))
    word_counts = Counter(all_titles.lower().split()).most_common(30)
    
    # 生成词云
    wc = WordCloud(width=800, height=400, background_color='white', 
                   colormap='viridis', max_words=100).generate(all_titles)
    wordcloud_path = os.path.join(SAVE_PATH, "ai_wordcloud.png")
    wc.to_file(wordcloud_path)
    
    # 提取热门关键词
    keywords = [word for word, count in word_counts if len(word) > 3 and count > 5][:10]
    
    return {
        'weekly_counts': weekly_counts.to_dict(),
        'source_counts': source_counts.to_dict(),
        'top_keywords': keywords,
        'trend_chart': trend_chart,
        'source_chart': source_chart,
        'wordcloud': wordcloud_path
    }

def generate_trends_report(trends_data):
    """生成趋势分析报告"""
    if not trends_data:
        return
    
    start_date, end_date = get_week_range()
    filename = os.path.join(SAVE_PATH, f"AI_Trends_Report_{start_date}_{end_date}.html")
    
    # 读取CSV文件获取历史记录总数和最早日期
    df_csv = pd.read_csv(CSV_FILE)
    record_count = len(df_csv)
    min_date = df_csv['week_start'].min()
    
    # 创建报告内容
    report = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI趋势分析报告 - {start_date} 至 {end_date}</title>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 1200px; margin: auto; padding: 20px; }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .charts {{ display: flex; flex-wrap: wrap; justify-content: space-around; }}
            .chart {{ width: 45%; margin: 10px; text-align: center; }}
            .chart img {{ max-width: 100%; border: 1px solid #ddd; border-radius: 5px; }}
            .keywords {{ background: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>AI领域趋势分析报告</h1>
            <h2>{start_date} 至 {end_date}</h2>
        </div>
        
        <div class="charts">
            <div class="chart">
                <h3>资讯数量周趋势</h3>
                <img src="{os.path.basename(trends_data['trend_chart'])}" alt="AI资讯周趋势">
            </div>
            
            <div class="chart">
                <h3>资讯来源分布</h3>
                <img src="{os.path.basename(trends_data['source_chart'])}" alt="资讯来源分布">
            </div>
            
            <div class="chart">
                <h3>关键词词云</h3>
                <img src="{os.path.basename(trends_data['wordcloud'])}" alt="AI关键词词云">
            </div>
        </div>
        
        <div class="keywords">
            <h3>热门关键词 TOP 10</h3>
            <p>{', '.join(trends_data['top_keywords'])}</p>
        </div>
        
        <div>
            <h3>数据分析说明</h3>
            <p>基于 {record_count} 条历史记录分析生成</p>
            <p>数据收集时间范围: {min_date} 至 {end_date}</p>
        </div>
    </body>
    </html>
    """
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    return filename

def main():
    print("🚀 启动AI周报生成程序")
    
    # 获取本周AI资讯
    articles = fetch_ai_news()
    
    if not articles:
        print("⚠️ 未获取到任何本周资讯")
        return
    
    print(f"📰 获取到 {len(articles)} 条本周资讯")
    
    # 生成周报
    print("🛠️ 生成周报页面...")
    html_file = generate_weekly_page(articles)
    print(f"✅ 周报已生成: {html_file}")
    
    # 更新数据存储
    update_csv(articles)
    
    # 分析趋势并生成报告（如果数据足够）
    if os.path.exists(CSV_FILE) and len(pd.read_csv(CSV_FILE)) > 50:
        print("📊 分析趋势数据...")
        trends = analyze_trends()
        if trends:
            report_file = generate_trends_report(trends)
            print(f"📈 趋势报告已生成: {report_file}")
    
    print("🎉 程序执行完成")

if __name__ == "__main__":
    main()