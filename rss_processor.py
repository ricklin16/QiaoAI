import feedparser
import time

def fetch_rss_feed(rss_url):
    """获取并解析 RSS 订阅源"""
    # 解析 RSS 源（feedparser 可直接处理 URL）
    feed = feedparser.parse(rss_url)
    
    # 检查是否解析成功
    if feed.bozo != 0:
        print(f"解析错误: {feed.bozo_exception}")
        return None
    
    return feed

def process_rss_feed(feed):
    """处理解析后的 RSS 数据，提取关键信息"""
    if not feed:
        return
    
    # 打印订阅源基本信息
    print(f"订阅源标题: {feed.feed.title}")
    print(f"订阅源链接: {feed.feed.link}")
    print(f"最新更新时间: {feed.feed.get('updated', '未知')}")
    print(f"共 {len(feed.entries)} 条内容\n")
    
    # 提取每条内容的关键信息
    for i, entry in enumerate(feed.entries, 1):
        print(f"===== 内容 {i} =====")
        print(f"标题: {entry.title}")
        print(f"链接: {entry.link}")
        print(f"发布时间: {entry.get('published', '未知')}")
        # 提取摘要（部分 RSS 源可能用 description 或 summary）
        summary = entry.get('description', entry.get('summary', '无摘要'))
        print(f"摘要: {summary[:100]}...")  # 只显示前100字符
        print()

def monitor_rss_feed(rss_url, interval=3600):
    """定时监控 RSS 源更新（单位：秒）"""
    print(f"开始监控 RSS 源: {rss_url}")
    print(f"更新间隔: {interval} 秒\n")
    
    # 记录已处理的条目链接，避免重复输出
    processed_links = set()
    
    while True:
        feed = fetch_rss_feed(rss_url)
        if not feed:
            time.sleep(interval)
            continue
        
        # 检查新内容（按发布时间倒序）
        new_entries = 0
        for entry in reversed(feed.entries):
            if entry.link not in processed_links:
                new_entries += 1
                processed_links.add(entry.link)
                print(f"【新内容】{entry.title}")
                print(f"链接: {entry.link}\n")
        
        if new_entries == 0:
            print(f"[{time.ctime()}] 未发现新内容")
        else:
            print(f"[{time.ctime()}] 发现 {new_entries} 条新内容")
        
        time.sleep(interval)

if __name__ == "__main__":
    # 示例：国内 AI 领域 RSS 源
    rss_url = "https://aigcdaily.cn/rss.xml"  # 三花AI快讯
    rss_url = "https://www.infoq.cn/topic/AI/rss"
    
    # 1. 单次获取并解析 RSS 内容
    print("=== 单次解析结果 ===")
    feed = fetch_rss_feed(rss_url)
    process_rss_feed(feed)
    
    # 2. 定时监控更新（取消注释即可运行）
    # print("\n=== 开始定时监控 ===")
    # monitor_rss_feed(rss_url, interval=600)  # 每10分钟检查一次
    