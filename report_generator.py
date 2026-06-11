from jinja2 import Template
import sqlite3

def generate_html_report():
    conn = sqlite3.connect('ai_news.db')
    c = conn.cursor()
    c.execute("SELECT * FROM news ORDER BY date DESC")
    news_items = c.fetchall()
    
    template = Template('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI趋势报告 - {{date}}</title>
        <style>
            body { font-family: Arial; margin: 20px; }
            .news-item { padding: 10px; border-bottom: 1px solid #eee; }
            .trend-chart { margin-top: 30px; }
        </style>
    </head>
    <body>
        <h1>AI趋势报告</h1>
        <h2>今日最新资讯</h2>
        {% for item in news %}
        <div class="news-item">
            <h3>{{item[1]}}</h3>
            <p>发布于 {{item[3]}}</p>
        </div>
        {% endfor %}
        
        <div class="trend-chart">
            <h2>趋势分析</h2>
            <img src="trends_wordcloud.png" alt="AI趋势词云图">
        </div>
    </body>
    </html>
    ''')
    
    with open('ai_trend_report.html', 'w', encoding='utf-8') as f:
        f.write(template.render(news=news_items, date=datetime.now().strftime("%Y-%m-%d")))
