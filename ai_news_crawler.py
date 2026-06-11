
import requests
from bs4 import BeautifulSoup
from bs4 import XMLParsedAsHTMLWarning
import warnings
import feedparser
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
from wordcloud import WordCloud

def fetch_news_web():
    # 从主流AI资讯网站抓取最新内容
    sources = [
        "https://www.freebuf.com/feed",
        "https://api.anquanke.com/data/v1/rss",
        "https://www.4hou.com/feed",
        "http://blog.knownsec.com/feed",
        "https://xz.aliyun.com/feed",
        "https://www.aqniu.com/feed",
        "https://xlab.tencent.com/cn/atom.xml",
        "http://blog.topsec.com.cn/feed",
        "https://security.tencent.com/index.php/feed/blog/0"
    ]
    articles = []

    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
    
    for url in sources:
        try:
            print(url)


            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'lxml')
            # 解析逻辑根据实际网站结构调整
            titles = [h2.text for h2 in soup.find_all('h2')[:5]]
            articles.extend(titles)
        except Exception as e:
            print(f"Error fetching {url}: {e}")
    
    return articles

def fetch_news_wcoa():
    # 从主流微信公众号抓取最新内容（官方 RSS 订阅）
    sources = [
        "https://www.freebuf.com/feed",
        "https://api.anquanke.com/data/v1/rss",
        "https://www.4hou.com/feed",
        "http://blog.knownsec.com/feed",
        "https://xz.aliyun.com/feed",
        "https://www.aqniu.com/feed",
        "https://xlab.tencent.com/cn/atom.xml",
        "http://blog.topsec.com.cn/feed",
        "https://security.tencent.com/index.php/feed/blog/0"
    ]
    articles = []

    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)
    
    for url in sources:
        try:
            print(url)

            feed = feedparser.parse(url)#rss_url
            for entry in feed.entries:
                print(f"标题：{entry.title}")
                print(f"链接：{entry.link}")
                print(f"发布时间：{entry.published}")
                print("---")
            continue

            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'lxml')
            # 解析逻辑根据实际网站结构调整
            titles = [h2.text for h2 in soup.find_all('h2')[:5]]
            articles.extend(titles)
        except Exception as e:
            print(f"Error fetching {url}: {e}")
    
    return articles

if __name__ == "__main__":
    # 立即执行一次
    fetch_ai_news()
