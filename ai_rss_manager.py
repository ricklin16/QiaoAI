import json
import os

class AI_RSS_Manager:
    def __init__(self, file_path="ai_rss_feeds.json"):
        """初始化RSS管理器，指定配置文件路径"""
        self.file_path = file_path
        self.feeds = self.load_feeds()
    
    def load_feeds(self):
        """从JSON文件加载RSS订阅源"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # 如果文件不存在，返回空字典
                return {}
        except json.JSONDecodeError:
            print(f"错误：{self.file_path} 不是有效的JSON文件")
            return {}
        except Exception as e:
            print(f"加载订阅源时出错：{str(e)}")
            return {}
    
    def save_feeds(self):
        """将当前RSS订阅源保存到JSON文件"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                # 缩进4个空格，确保JSON文件可读性
                json.dump(self.feeds, f, ensure_ascii=False, indent=4)
            print(f"订阅源已成功保存到 {self.file_path}")
            return True
        except Exception as e:
            print(f"保存订阅源时出错：{str(e)}")
            return False
    
    def get_categories(self):
        """获取所有订阅源分类"""
        return list(self.feeds.keys())
    
    def get_feeds_by_category(self, category):
        """获取指定分类下的所有订阅源"""
        return self.feeds.get(category, [])
    
    def add_feed(self, category, name, url, description):
        """添加新的订阅源到指定分类"""
        # 如果分类不存在，创建该分类
        if category not in self.feeds:
            self.feeds[category] = []
        
        # 检查是否已存在相同URL的订阅源
        for feed in self.feeds[category]:
            if feed['url'] == url:
                print(f"警告：{url} 已存在于 {category} 分类中")
                return False
        
        # 添加新订阅源
        new_feed = {
            "name": name,
            "url": url,
            "description": description
        }
        self.feeds[category].append(new_feed)
        return self.save_feeds()
    
    def update_feed(self, category, old_url, new_data):
        """更新指定分类中的订阅源信息"""
        if category not in self.feeds:
            print(f"错误：分类 {category} 不存在")
            return False
        
        for feed in self.feeds[category]:
            if feed['url'] == old_url:
                # 更新提供的字段
                if 'name' in new_data:
                    feed['name'] = new_data['name']
                if 'url' in new_data:
                    feed['url'] = new_data['url']
                if 'description' in new_data:
                    feed['description'] = new_data['description']
                return self.save_feeds()
        
        print(f"错误：在 {category} 分类中未找到 URL 为 {old_url} 的订阅源")
        return False
    
    def delete_feed(self, category, url):
        """删除指定分类中的订阅源"""
        if category not in self.feeds:
            print(f"错误：分类 {category} 不存在")
            return False
        
        initial_count = len(self.feeds[category])
        # 保留所有URL不等于要删除的URL的订阅源
        self.feeds[category] = [
            feed for feed in self.feeds[category] 
            if feed['url'] != url
        ]
        
        # 如果数量减少，说明删除成功
        if len(self.feeds[category]) < initial_count:
            return self.save_feeds()
        else:
            print(f"错误：在 {category} 分类中未找到 URL 为 {url} 的订阅源")
            return False
    
    def display_feeds(self):
        """显示所有订阅源"""
        if not self.feeds:
            print("没有订阅源数据")
            return
        
        for category, feeds in self.feeds.items():
            print(f"\n【{category}】({len(feeds)}个订阅源)")
            print("-" * 50)
            for i, feed in enumerate(feeds, 1):
                print(f"{i}. {feed['name']}")
                print(f"   URL: {feed['url']}")
                print(f"   描述: {feed['description']}\n")


# 示例用法
if __name__ == "__main__":
    # 创建管理器实例
    rss_manager = AI_RSS_Manager()
    
    # 显示所有订阅源
    print("当前的AI RSS订阅源：")
    rss_manager.display_feeds()
    
    # 示例：添加一个新的订阅源
    # rss_manager.add_feed(
    #     category="machine_learning",
    #     name="PyTorch Blog",
    #     url="https://pytorch.org/blog/feed.xml",
    #     description="PyTorch框架的最新更新与应用案例"
    # )
    
    # 示例：更新订阅源
    # rss_manager.update_feed(
    #     category="general_ai_news",
    #     old_url="https://ai-news.net/feed/",
    #     new_data={"description": "更新后的描述信息：专注于人工智能领域的全球新闻网站"}
    # )
    
    # 示例：删除订阅源
    # rss_manager.delete_feed(
    #     category="industry_updates",
    #     url="https://www.ibm.com/blogs/artificial-intelligence/feed/"
    # )
    
    # 示例：获取特定分类的订阅源
    # research_feeds = rss_manager.get_feeds_by_category("research_papers")
    # print("\n研究论文类订阅源：")
    # for feed in research_feeds:
    #     print(f"- {feed['name']}")
    