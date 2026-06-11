import sys, time, random, datetime, os
import json

from PyQt5.QtWidgets import (QApplication, QMainWindow, QTextEdit, QStatusBar, 
                            QToolBar, QLabel, QDateEdit, QSpinBox, QAction, QMessageBox, QMenu)
from PyQt5.QtGui import QIcon, QFont, QTextCursor
from PyQt5.QtCore import Qt, QDateTime, QThread, pyqtSignal, QSize

import requests
from bs4 import BeautifulSoup
import pandas as pd
from markdown import markdown
from dateutil.relativedelta import relativedelta
import matplotlib.pyplot as plt
import numpy as np

from wordcloud import WordCloud
from collections import Counter

# 配置参数
SAVE_PATH = "ai_weekly_reports"
CSV_FILE = "ai_weekly_records.csv"
LOG_FILE = 'ai_weekly_logs.txt'
RSS_FILE = 'ai_rss_feeds.json'
RSS_FEEDS = []
BASE_DATE = datetime.date.today()
DATE_INTERVAL = 7

def get_days_range():
    end_date =BASE_DATE    
    start_date = end_date - datetime.timedelta(days=DATE_INTERVAL)

    return start_date, end_date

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

# 1. 将列表保存为JSON文件
def save_list_to_json(lst, file_path):
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            # ensure_ascii=False 确保中文正常显示
            json.dump(lst, f, ensure_ascii=False, indent=2)
        print(f"列表已成功保存到 {file_path}")
    except Exception as e:
        print(f"保存文件出错：{e}")
        
# 2. 从JSON文件读取列表
def load_list_from_json(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lst = json.load(f)
        print(f"已从 {file_path} 读取列表")
        return lst
    except FileNotFoundError:
        print(f"错误：文件 {file_path} 不存在")
    except Exception as e:
        print(f"读取文件出错：{e}")
    return None

def fetch_ai_news():
    """从多个来源获取本周AI资讯"""
    start_date, end_date = get_days_range()
    articles = []
    
    print(f"收集({start_date} 至 {end_date})的AI资讯...")
    RSS_FEEDS = load_list_from_json(RSS_FILE)
    if RSS_FEEDS == None:
        return articles
    
    for rss_url in RSS_FEEDS:
        try:
            response = requests.get(rss_url, timeout=15)
            soup = BeautifulSoup(response.content, 'xml')
            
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
    
    start_date, end_date = get_days_range()
    week_number = start_date.isocalendar()[1]
    
    # 生成Markdown内容
    md_content = f"# AI周报 - {start_date} 至 {end_date} (第{week_number}周)\n\n"
    md_content = f"# AI报表 - {start_date} 至 {end_date} \n\n"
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
    plt.rcParams['font.sans-serif'] = ['SimHei']  # 指定默认字体为黑体
    plt.rcParams['axes.unicode_minus'] = False   # 解决保存图像时负号'-'显示为方块的问题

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
    
    all_titles = ' '.join(df['title'].dropna().astype(str))
    word_counts = Counter(all_titles.lower().split()).most_common(30)
    
    # 生成词云
    wc = WordCloud(font_path=r'C:\Windows\Fonts\simfang.ttf', width=800, height=400, background_color='white', 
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

class MessageGenerator(QThread):
    """消息生成线程，用于模拟程序运行并产生消息"""
    new_message = pyqtSignal(str)

    def showmsg(self, msg):
        timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
        self.new_message.emit(f"[{timestamp}] {msg}")        

    def ai_task(self):

        msg = "启动AI周报生成程序"
        self.showmsg(msg)
        
        # 获取本周AI资讯
        articles = fetch_ai_news()
        if not articles:
            msg = "未获取到任何本周资讯,任务结束"
            self.showmsg(msg)
            return
        else:
            msg = f"获取到 {len(articles)} 条本周资讯"        
            self.showmsg(msg)

        # 生成周报
        msg = "生成周报页面..."
        self.showmsg(msg)        
        html_file = generate_weekly_page(articles)
        msg = f"周报已生成: {html_file}"
        self.showmsg(msg)

        # 更新数据存储
        msg = "更新数据存储..."
        self.showmsg(msg)
        update_csv(articles)
        msg = f"数据已存储: {CSV_FILE}"
        self.showmsg(msg)

        # 分析趋势并生成报告（如果数据足够）
        if os.path.exists(CSV_FILE) and len(pd.read_csv(CSV_FILE)) > 0:
            msg = "分析趋势数据..."
            self.showmsg(msg)
            trends = analyze_trends()
            if trends:
                report_file = generate_trends_report(trends)
                msg = f"趋势报告已生成: {report_file}"
                self.showmsg(msg)

        msg = "任务执行完成"
        self.showmsg(msg)
    
    def run(self):
        """线程运行函数，模拟程序运行过程并发送消息"""

        self.ai_task()
        return
        # 模拟不同类型的程序运行消息
        messages = [
            "程序初始化中...",
            "加载配置文件成功",
            "连接到数据库...",
            "数据库连接成功",
            "正在读取数据...",
            "数据读取完成，共1024条记录",
            "处理数据中...",
            "数据处理进度: 25%",
            "数据处理进度: 50%",
            "数据处理进度: 75%",
            "数据处理完成",
            "生成报告中...",
            "报告生成成功",
            "检查系统状态...",
            "所有组件正常运行",
            "操作完成，等待用户指令"
        ]

        messages2 = messages + messages + messages
        
        # 随机发送消息，模拟真实程序运行
        for msg in messages2:
            # 添加时间戳
            timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
            self.new_message.emit(f"[{timestamp}] {msg}")
            # 随机等待一段时间，模拟实际操作耗时
            time.sleep(random.uniform(0.8, 2.5))

class MainApplication(QMainWindow):
    def __init__(self):
        super().__init__()
        # 初始化消息生成线程
        self.msg_thread = MessageGenerator()
        self.msg_thread.new_message.connect(self.append_message)
        
        # 初始化UI
        self.init_ui()
        
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口标题和大小
        self.setWindowTitle("AI Agent")
        self.setGeometry(100, 100, 900, 600)
        
        # 创建工作区 - 用于显示程序运行信息
        self.create_workspace()
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建工具栏
        self.create_tool_bar()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 显示窗口
        self.show()
    
    def create_workspace(self):
        """创建工作区组件"""
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)  # 设置为只读，防止用户编辑
        self.text_area.setFont(QFont("SimHei", 10))  # 设置字体，确保中文正常显示
        self.text_area.setLineWrapMode(QTextEdit.WidgetWidth)  # 自动换行
        self.setCentralWidget(self.text_area)
    
    def create_menu_bar(self):
        """创建菜单栏"""
        # 文件菜单
        file_menu = self.menuBar().addMenu("文件")
        
        # 新建动作
        new_action = QAction("RSS源", self) #新建
        new_action.setShortcut("Ctrl+N")
        new_action.setStatusTip("查询已配置的RSS源") #创建新的监控会话
        new_action.triggered.connect(self.new_session)
        file_menu.addAction(new_action)
        
        # 保存动作
        save_action = QAction("保存日志", self)
        save_action.setShortcut("Ctrl+S")
        save_action.setStatusTip("保存当前运行日志")
        save_action.triggered.connect(self.save_log)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()  # 添加分隔线
        
        # 退出动作
        exit_action = QAction("退出", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.setStatusTip("退出程序")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 运行菜单
        run_menu = self.menuBar().addMenu("运行")
        
        # 开始动作
        start_action = QAction("开始", self)
        start_action.setShortcut("Ctrl+R")
        start_action.setStatusTip("开始程序运行")
        start_action.triggered.connect(self.start_program)
        run_menu.addAction(start_action)
        
        # 停止动作
        stop_action = QAction("停止", self)
        stop_action.setShortcut("Ctrl+T")
        stop_action.setStatusTip("停止程序运行")
        stop_action.triggered.connect(self.stop_program)
        run_menu.addAction(stop_action)
        
        # 帮助菜单
        help_menu = self.menuBar().addMenu("帮助")
        
        # 关于动作
        about_action = QAction("关于", self)
        about_action.setStatusTip("显示关于信息")
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        
        # 帮助内容动作
        help_content_action = QAction("帮助内容", self)
        help_content_action.setStatusTip("查看帮助文档")
        help_content_action.triggered.connect(self.show_help)
        help_menu.addAction(help_content_action)
    
    def create_tool_bar(self):
        """创建工具栏"""
        # 创建主工具栏
        main_toolbar = QToolBar("主工具栏", self)
        main_toolbar.setIconSize(QSize(16, 16))
        self.addToolBar(main_toolbar)
        
        # 添加新建动作到工具栏
        new_action = QAction("RSS源", self) #新建
        #new_action.setDisabled(True)
        new_action.setStatusTip("查询已配置的RSS源")
        new_action.triggered.connect(self.new_session)
        main_toolbar.addAction(new_action)
        
        # 添加保存动作到工具栏
        save_action = QAction("保存", self)
        #save_action.setDisabled(True)
        save_action.setStatusTip("保存当前运行日志")
        save_action.triggered.connect(self.save_log)
        main_toolbar.addAction(save_action)
        
        main_toolbar.addSeparator()  # 添加分隔线
        main_toolbar.addSeparator()  # 添加分隔线

        # 添加日期标签
        main_toolbar.addWidget(QLabel("选择日期: "))
        
        # 添加日期选择控件
        self.date_selector = QDateEdit(QDateTime.currentDateTime().date())
        self.date_selector.setDisplayFormat("yyyy-MM-dd")
        self.date_selector.setCalendarPopup(True)
        main_toolbar.addWidget(self.date_selector)

        # 添加天数间隔选择控件
        self.daysSpinBox = QSpinBox()
        self.daysSpinBox.setMinimum(1)  # 设置最小值为1天
        self.daysSpinBox.setMaximum(365)  # 设置最大值为365天
        self.daysSpinBox.setValue(7)  # 设置默认值为30天
        self.daysSpinBox.setToolTip('Select days interval')
        self.daysSpinBox.setStatusTip('Select days interval')
        main_toolbar.addWidget(self.daysSpinBox)
        
        # 添加开始动作到工具栏
        start_action = QAction("开始", self)
        start_action.setStatusTip("开始程序运行")
        start_action.triggered.connect(self.start_program)
        main_toolbar.addAction(start_action)
        
        # 添加停止动作到工具栏
        stop_action = QAction("停止", self)
        stop_action.setStatusTip("停止程序运行")
        stop_action.triggered.connect(self.stop_program)
        main_toolbar.addAction(stop_action)
        
        main_toolbar.addSeparator()  # 添加分隔线
        main_toolbar.addSeparator()  # 添加分隔线
        
        # 添加清除动作到工具栏
        clear_action = QAction("清除", self)
        clear_action.setStatusTip("清除当前日志")
        clear_action.triggered.connect(self.clear_log)
        main_toolbar.addAction(clear_action)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")
        
        # 可以在状态栏添加永久显示的组件
        # 例如显示当前时间或其他状态信息

    def append_message(self, message):
        """向工作区添加消息并自动滚动到底部"""
        self.text_area.append(message)
        # 自动滚动到最新消息
        cursor = self.text_area.textCursor()
        cursor.movePosition(QTextCursor.End)
        # 保持滚动到最底部
        self.text_area.moveCursor(cursor.End)

        # 更新状态栏显示最后一条消息的时间
        #timestamp = message.split("]")[0][1:]
        #self.status_bar.showMessage(f"最后更新: {timestamp}")
    
    def new_session(self):
        """创建新的监控会话"""
        # 如果程序正在运行，先询问是否停止
        if self.msg_thread.isRunning():
            reply = QMessageBox.question(self, "确认", 
                                        "当前程序正在运行，创建新会话将终止当前运行。是否继续？",
                                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.No:
                return
            self.stop_program()
        
        # 清除当前日志
        self.text_area.clear()
        self.status_bar.showMessage("已创建新会话")

        # 显示读取配置信息
        RSS_FEEDS = load_list_from_json(RSS_FILE)
        for RSS_FEED in RSS_FEEDS:
            self.append_message(RSS_FEED)
    
    def start_program(self):
        """开始程序运行"""
        global BASE_DATE
        global DATE_INTERVAL

        if not self.msg_thread.isRunning():
            qdate = self.date_selector.date()
            BASE_DATE = qdate.toPyDate()
            DATE_INTERVAL = self.daysSpinBox.value()            
            self.msg_thread.start()
            self.status_bar.showMessage("程序正在运行...")
        else:
            QMessageBox.information(self, "提示", "程序已经在运行中")
    
    def stop_program(self):
        """停止程序运行"""
        if self.msg_thread.isRunning():
            self.msg_thread.terminate()
            timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd HH:mm:ss")
            self.append_message(f"[{timestamp}] 程序已手动停止")
            self.status_bar.showMessage("程序已停止")
        else:
            QMessageBox.information(self, "提示", "程序未在运行中")
    
    def clear_log(self):
        """清除工作区的日志信息"""
        self.text_area.clear()
        self.status_bar.showMessage("日志已清除")
    
    def save_log(self):
        """保存当前日志信息（实际实现可扩展为文件保存）"""
        global LOG_FILE
        log_content = self.text_area.toPlainText().strip()        
        if log_content:
            try:
                with open(LOG_FILE, 'a', encoding='utf-8') as f:
                    f.write(log_content)
                
            except Exception as e:
                print(f"[{QDateTime.currentDateTime().toString()}] 保存失败: {str(e)}")                

            #self.status_bar.showMessage("日志保存成功")
            QMessageBox.information(self, "成功", "日志已保存")
        else:
            QMessageBox.warning(self, "警告", "没有可保存的日志内容")
    
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(self, "关于", 
                        "程序运行监控中心\n版本: 1.0.0\n\n"
                        "一个用于监控程序运行状态的UI应用，"
                        "能够实时显示程序运行信息并提供基本的控制功能。")
    
    def show_help(self):
        """显示帮助内容"""
        QMessageBox.information(self, "帮助", 
                              "基本操作指南：\n"
                              "- 点击'开始'按钮启动程序运行模拟\n"
                              "- 点击'停止'按钮终止程序运行\n"
                              "- 点击'清除'按钮清空当前日志\n"
                              "- 点击'保存日志'按钮保存当前运行记录\n"
                              "- 使用菜单栏或工具栏均可执行相应操作")
    
    def closeEvent(self, event):
        """窗口关闭事件处理"""
        if self.msg_thread.isRunning():
            reply = QMessageBox.question(self, "确认退出", 
                                        "程序仍在运行中，确定要退出吗？",
                                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.msg_thread.terminate()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

if __name__ == "__main__":
    # 创建应用实例
    app = QApplication(sys.argv)
    # 设置应用样式
    app.setStyle("Fusion")  # 使用跨平台的Fusion样式
    # 创建并显示主窗口
    window = MainApplication()
    # 进入应用主循环
    sys.exit(app.exec_())
