 collections import Counter
import sqlite3
import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt

def analyze_trends():
    conn = sqlite3.connect('ai_news.db')
    c = conn.cursor()
    c.execute("SELECT title FROM news")
    all_titles = [row[0] for row in c.fetchall()]
    
    # 中文分词处理
    words = []
    for title in all_titles:
        words.extend(jieba.cut(title))
    
    # 生成词频统计
    word_counts = Counter(words)
    top_keywords = word_counts.most_common(10)
    
    # 生成词云
    wc = WordCloud(font_path='simhei.ttf', 
                  background_color='white',
                  width=800, height=600)
    wc.generate_from_frequencies(word_counts)
    wc.to_file('trends_wordcloud.png')
    
    return top_keywords
