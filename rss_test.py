import feedparser
import time

# 假设公众号提供的RSS地址（需确认存在）
rss_urls = ["https://openai.com/index/rss/", "https://aigcdaily.cn/rss.xml", "http://blog.knownsec.com/feed", "https://rsshub.app/36kr/hot-list", "https://aigcdaily.cn/rss.xml"]

def fetch_articles():
	for rss_url in rss_urls:
		print('-'*50)
		feed = feedparser.parse(rss_url)
		for entry in feed.entries:
			print(f"标题：{entry.title}")
			print(f"链接：{entry.link}")
			print(f"发布时间：{entry.published}")
			print("---")

		break


if __name__ == "__main__":
    fetch_articles()
