import sqlite3
import os
from datetime import datetime

class ChinaAI_RSS_Database:
    def __init__(self, db_name="china_ai_rss.db"):
        """初始化数据库连接和创建表结构"""
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self._connect()
        self._create_table()
    
    def _connect(self):
        """连接到SQLite数据库"""
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.cursor = self.conn.cursor()
            # 启用外键约束
            self.cursor.execute("PRAGMA foreign_keys = ON")
        except sqlite3.Error as e:
            print(f"数据库连接错误: {e}")
    
    def _create_table(self):
        """创建分类表和订阅源表"""
        # 创建分类表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 创建订阅源表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS rss_feeds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            description TEXT,
            category_id INTEGER,
            is_active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE SET NULL
        )
        ''')
        
        self.conn.commit()
        
        # 如果是新数据库，添加默认分类
        self.cursor.execute("SELECT COUNT(*) FROM categories")
        if self.cursor.fetchone()[0] == 0:
            self.add_category("综合AI资讯", "国内综合类AI新闻资讯")
            self.add_category("AI技术博客", "国内企业和研究机构的AI技术博客")
            self.add_category("学术研究", "国内高校和研究机构的AI研究成果")
            self.add_category("产业动态", "AI产业相关的动态和分析")
            self.add_category("政策法规", "AI相关的政策、法规和标准")
            
            # 添加默认的国内AI RSS订阅源
            self._add_default_feeds()
    
    def _add_default_feeds(self):
        """添加默认的国内AI领域RSS订阅源"""
        # 获取分类ID
        categories = {
            "综合AI资讯": self.get_category_id("综合AI资讯"),
            "AI技术博客": self.get_category_id("AI技术博客"),
            "学术研究": self.get_category_id("学术研究"),
            "产业动态": self.get_category_id("产业动态"),
            "政策法规": self.get_category_id("政策法规")
        }
        
        # 添加默认订阅源
        feeds = [
            # 综合AI资讯
            {
                "name": "机器之心",
                "url": "https://www.jiqizhixin.com/rss",
                "description": "国内知名的AI科技媒体，报道前沿AI技术和产业动态",
                "category_id": categories["综合AI资讯"]
            },
            {
                "name": "量子位",
                "url": "https://www.qbitai.com/feed",
                "description": "专注于AI领域的科技媒体，报道AI技术与产业变革",
                "category_id": categories["综合AI资讯"]
            },
            {
                "name": "AI前线",
                "url": "https://www.infoq.cn/topic/AI/feed",
                "description": "InfoQ旗下AI专题，关注AI技术发展与应用",
                "category_id": categories["综合AI资讯"]
            },
            
            # AI技术博客
            {
                "name": "百度AI研究院",
                "url": "https://ai.baidu.com/blog/feed",
                "description": "百度AI研究院官方博客，分享技术研究成果",
                "category_id": categories["AI技术博客"]
            },
            {
                "name": "腾讯AI Lab",
                "url": "https://ai.tencent.com/ailab/zh/news/rss",
                "description": "腾讯AI Lab官方资讯，发布技术进展和研究成果",
                "category_id": categories["AI技术博客"]
            },
            {
                "name": "阿里巴巴达摩院",
                "url": "https://damo.alibaba.com/blog/feed",
                "description": "阿里巴巴达摩院技术博客，包含AI相关研究",
                "category_id": categories["AI技术博客"]
            },
            
            # 学术研究
            {
                "name": "清华大学人工智能研究院",
                "url": "https://air.tsinghua.edu.cn/feed",
                "description": "清华大学人工智能研究院最新动态和研究成果",
                "category_id": categories["学术研究"]
            },
            {
                "name": "中国科学院自动化研究所",
                "url": "http://ia.cas.cn/xwdt/kyjz/rss.xml",
                "description": "中科院自动化所科研进展，包含大量AI相关研究",
                "category_id": categories["学术研究"]
            },
            
            # 产业动态
            {
                "name": "中国人工智能产业发展联盟",
                "url": "https://www.caia.org.cn/rss",
                "description": "中国人工智能产业发展联盟官方资讯",
                "category_id": categories["产业动态"]
            },
            {
                "name": "AI中国",
                "url": "https://www.ai-china.com.cn/rss/news",
                "description": "关注中国AI产业发展的资讯平台",
                "category_id": categories["产业动态"]
            },
            
            # 政策法规
            {
                "name": "工信部人工智能政策",
                "url": "https://www.miit.gov.cn/col/col11083/index.html?feed",
                "description": "工业和信息化部发布的AI相关政策法规",
                "category_id": categories["政策法规"]
            }
        ]
        
        # 批量添加订阅源
        for feed in feeds:
            self.add_feed(**feed)
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None
    
    # 分类管理方法
    def add_category(self, name, description=""):
        """添加分类"""
        try:
            self.cursor.execute('''
            INSERT INTO categories (name, description)
            VALUES (?, ?)
            ''', (name, description))
            self.conn.commit()
            print(f"分类 '{name}' 添加成功")
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"分类 '{name}' 已存在")
            return None
        except sqlite3.Error as e:
            print(f"添加分类失败: {e}")
            return None
    
    def get_category_id(self, name):
        """根据分类名称获取ID"""
        self.cursor.execute('''
        SELECT id FROM categories WHERE name = ?
        ''', (name,))
        result = self.cursor.fetchone()
        return result[0] if result else None
    
    def get_all_categories(self):
        """获取所有分类"""
        self.cursor.execute('''
        SELECT id, name, description FROM categories ORDER BY name
        ''')
        return self.cursor.fetchall()
    
    # 订阅源管理方法
    def add_feed(self, name, url, description="", category_id=None, is_active=True):
        """添加订阅源"""
        try:
            self.cursor.execute('''
            INSERT INTO rss_feeds 
                (name, url, description, category_id, is_active, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (name, url, description, category_id, is_active))
            self.conn.commit()
            print(f"订阅源 '{name}' 添加成功")
            return self.cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"订阅源 URL '{url}' 已存在")
            return None
        except sqlite3.Error as e:
            print(f"添加订阅源失败: {e}")
            return None
    
    def get_feed_by_id(self, feed_id):
        """根据ID获取订阅源"""
        self.cursor.execute('''
        SELECT * FROM rss_feeds WHERE id = ?
        ''', (feed_id,))
        return self.cursor.fetchone()
    
    def get_feeds_by_category(self, category_id):
        """根据分类获取订阅源"""
        self.cursor.execute('''
        SELECT * FROM rss_feeds WHERE category_id = ? ORDER BY name
        ''', (category_id,))
        return self.cursor.fetchall()
    
    def get_all_feeds(self, include_inactive=False):
        """获取所有订阅源"""
        if include_inactive:
            self.cursor.execute('''
            SELECT f.*, c.name as category_name 
            FROM rss_feeds f
            LEFT JOIN categories c ON f.category_id = c.id
            ORDER BY c.name, f.name
            ''')
        else:
            self.cursor.execute('''
            SELECT f.*, c.name as category_name 
            FROM rss_feeds f
            LEFT JOIN categories c ON f.category_id = c.id
            WHERE f.is_active = 1
            ORDER BY c.name, f.name
            ''')
        return self.cursor.fetchall()
    
    def update_feed(self, feed_id,** kwargs):
        """更新订阅源信息"""
        # 检查订阅源是否存在
        if not self.get_feed_by_id(feed_id):
            print(f"订阅源 ID {feed_id} 不存在")
            return False
        
        # 构建更新语句
        update_fields = []
        values = []
        
        for key, value in kwargs.items():
            if key in ['name', 'url', 'description', 'category_id', 'is_active']:
                update_fields.append(f"{key} = ?")
                values.append(value)
        
        # 添加更新时间
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        values.append(feed_id)
        
        try:
            query = f'''
            UPDATE rss_feeds 
            SET {', '.join(update_fields)} 
            WHERE id = ?
            '''
            self.cursor.execute(query, tuple(values))
            self.conn.commit()
            print(f"订阅源 ID {feed_id} 更新成功")
            return True
        except sqlite3.Error as e:
            print(f"更新订阅源失败: {e}")
            return False
    
    def delete_feed(self, feed_id):
        """删除订阅源"""
        try:
            self.cursor.execute('''
            DELETE FROM rss_feeds WHERE id = ?
            ''', (feed_id,))
            self.conn.commit()
            if self.cursor.rowcount > 0:
                print(f"订阅源 ID {feed_id} 删除成功")
                return True
            else:
                print(f"订阅源 ID {feed_id} 不存在")
                return False
        except sqlite3.Error as e:
            print(f"删除订阅源失败: {e}")
            return False
    
    def toggle_feed_status(self, feed_id):
        """切换订阅源的激活状态"""
        # 获取当前状态
        self.cursor.execute('''
        SELECT is_active FROM rss_feeds WHERE id = ?
        ''', (feed_id,))
        result = self.cursor.fetchone()
        
        if not result:
            print(f"订阅源 ID {feed_id} 不存在")
            return False
        
        new_status = not result[0]
        return self.update_feed(feed_id, is_active=new_status)
    
    def display_feeds(self, feeds=None, include_inactive=False):
        """显示订阅源信息"""
        if not feeds:
            feeds = self.get_all_feeds(include_inactive)
        
        if not feeds:
            print("没有订阅源数据")
            return
        
        print("\n" + "="*80)
        print(f"国内AI领域RSS订阅源列表 (共 {len(feeds)} 个)")
        print("="*80)
        
        current_category = None
        for feed in feeds:
            # 解析查询结果
            feed_id, name, url, description, category_id, is_active, created_at, updated_at, category_name = feed
            
            # 分类名称处理
            category_name = category_name or "未分类"
            
            # 状态显示
            status = "激活" if is_active else "未激活"
            status_color = "\033[92m" if is_active else "\033[91m"
            reset_color = "\033[0m"
            
            # 按分类分组显示
            if category_name != current_category:
                current_category = category_name
                print(f"\n【{category_name}】")
                print("-"*60)
            
            # 显示订阅源信息
            print(f"{feed_id}. {name} {status_color}[{status}]{reset_color}")
            print(f"   URL: {url}")
            if description:
                print(f"   描述: {description}")
            print(f"   更新时间: {updated_at}")
            print("-"*60)


# 示例用法
if __name__ == "__main__":
    # 创建数据库实例
    db = ChinaAI_RSS_Database()
    
    # 显示所有订阅源
    db.display_feeds()
    
    # 示例操作：添加一个新的订阅源
    # category_id = db.get_category_id("AI技术博客")
    # if category_id:
    #     db.add_feed(
    #         name="华为诺亚方舟实验室",
    #         url="https://www.noahlab.com.hk/feed",
    #         description="华为诺亚方舟实验室的AI研究成果",
    #         category_id=category_id
    #     )
    
    # 示例操作：更新订阅源
    # db.update_feed(
    #     feed_id=1,
    #     description="更新后的描述：国内领先的AI科技媒体，提供前沿AI资讯和深度分析"
    # )
    
    # 示例操作：切换订阅源状态
    # db.toggle_feed_status(feed_id=3)
    
    # 示例操作：删除订阅源（谨慎使用）
    # db.delete_feed(feed_id=10)
    
    # 关闭数据库连接
    db.close()
