import ai_news_crawler
from ai_news_crawler import fetch_ai_news
from db_handler import init_db, save_to_db
from trend_analyzer import analyze_trends
from report_generator import generate_html_report
import schedule
import time

def daily_task():
    print("开始执行每日AI资讯采集任务...")
    init_db()
    news = fetch_ai_news()
    save_to_db(news)
    analyze_trends()
    generate_html_report()
    print("任务完成，报告已生成！")

if __name__ == "__main__":
    # 立即执行一次
    daily_task()
    
    # 设置每天定时执行
    schedule.every().day.at("09:00").do(daily_task)
    
    while True:
        schedule.run_pending()
        time.sleep(60)
