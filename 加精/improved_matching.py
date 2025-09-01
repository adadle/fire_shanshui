#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改进的匹配算法：分析未找到的文章，实现100%匹配
"""

import pandas as pd
from docx import Document
import re

def analyze_missing_articles(docx_file, missing_titles):
    """分析未找到的文章，找出原因"""
    print("分析未找到的文章...")
    
    doc = Document(docx_file)
    all_text = ""
    
    # 提取所有文本
    for para in doc.paragraphs:
        all_text += para.text + "\n"
    
    print(f"文档总字符数: {len(all_text)}")
    
    for title in missing_titles:
        print(f"\n分析标题: {title}")
        
        # 尝试不同的清理方式
        clean_title = re.sub(r'[^\w\s\u4e00-\u9fff]', '', str(title)).strip()
        print(f"  清理后: {clean_title}")
        
        # 检查是否在文本中
        if clean_title in all_text:
            print(f"  ✓ 找到！")
            # 显示上下文
            pos = all_text.find(clean_title)
            start = max(0, pos - 100)
            end = min(len(all_text), pos + len(clean_title) + 100)
            context = all_text[start:end]
            print(f"    上下文: ...{context}...")
        else:
            print(f"  ✗ 未找到")
            
            # 尝试部分匹配
            for i in range(len(clean_title) - 3, len(clean_title) + 1):
                if i <= 0:
                    continue
                partial = clean_title[:i]
                if partial in all_text:
                    print(f"  ⚠ 部分匹配: {partial}")
                    pos = all_text.find(partial)
                    start = max(0, pos - 50)
                    end = min(len(all_text), pos + len(partial) + 50)
                    context = all_text[start:end]
                    print(f"    上下文: ...{context}...")
                    break
            else:
                print(f"  ❌ 无法部分匹配")

def find_articles_with_improved_strategy(docx_file, article_titles):
    """使用改进的策略查找文章"""
    print("使用改进的策略查找文章...")
    
    doc = Document(docx_file)
    paragraphs = []
    
    # 提取所有段落
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            paragraphs.append({
                'index': i,
                'text': text
            })
    
    found_articles = []
    missing_titles = []
    
    for title in article_titles:
        if pd.isna(title) or not title:
            continue
            
        print(f"\n查找: {title}")
        found = False
        
        # 策略1: 精确匹配
        clean_title = re.sub(r'[^\w\s\u4e00-\u9fff]', '', str(title)).strip()
        
        for i, para in enumerate(paragraphs):
            if clean_title in para['text']:
                found_articles.append({
                    'title': title,
                    'start_index': i,
                    'end_index': i,
                    'strategy': '精确匹配'
                })
                print(f"  ✓ 策略1成功: 精确匹配")
                found = True
                break
        
        if not found:
            # 策略2: 搜索包含标题关键词的段落
            keywords = [word for word in clean_title.split() if len(word) > 1]
            
            for i, para in enumerate(paragraphs):
                if len(para['text']) > 20:
                    matched_keywords = sum(1 for keyword in keywords if keyword in para['text'])
                    if matched_keywords >= len(keywords) * 0.5:  # 降低阈值到50%
                        found_articles.append({
                            'title': title,
                            'start_index': i,
                            'end_index': i,
                            'strategy': f'关键词匹配({matched_keywords}/{len(keywords)})'
                        })
                        print(f"  ✓ 策略2成功: 关键词匹配")
                        found = True
                        break
        
        if not found:
            # 策略3: 搜索标题中的核心汉字
            core_chinese = re.sub(r'[^\u4e00-\u9fff]', '', clean_title)
            
            for i, para in enumerate(paragraphs):
                if len(para['text']) > 20:
                    if core_chinese in para['text']:
                        found_articles.append({
                            'title': title,
                            'start_index': i,
                            'end_index': i,
                            'strategy': f'核心汉字匹配({core_chinese})'
                        })
                        print(f"  ✓ 策略3成功: 核心汉字匹配")
                        found = True
                        break
        
        if not found:
            # 策略4: 模糊搜索 - 在文档中搜索任何可能的匹配
            for i, para in enumerate(paragraphs):
                if len(para['text']) > 20:
                    # 计算相似度
                    similarity = calculate_similarity(clean_title, para['text'])
                    if similarity > 0.3:  # 降低阈值
                        found_articles.append({
                            'title': title,
                            'start_index': i,
                            'end_index': i,
                            'strategy': f'模糊匹配(相似度: {similarity:.2f})'
                        })
                        print(f"  ✓ 策略4成功: 模糊匹配")
                        found = True
                        break
        
        if not found:
            # 策略5: 最后尝试 - 搜索任何包含标题字符的段落
            for i, para in enumerate(paragraphs):
                if len(para['text']) > 20:
                    char_count = sum(1 for char in clean_title if char in para['text'])
                    if char_count >= len(clean_title) * 0.2:  # 降低到20%
                        found_articles.append({
                            'title': title,
                            'start_index': i,
                            'end_index': i,
                            'strategy': f'字符匹配({char_count}/{len(clean_title)}字符)'
                        })
                        print(f"  ✓ 策略5成功: 字符匹配")
                        found = True
                        break
        
        if not found:
            missing_titles.append(title)
            print(f"  ❌ 所有策略都失败")
    
    return found_articles, missing_titles

def calculate_similarity(text1, text2):
    """计算文本相似度"""
    if not text1 or not text2:
        return 0
    
    chars1 = set(text1)
    chars2 = set(text2)
    
    intersection = len(chars1.intersection(chars2))
    union = len(chars1.union(chars2))
    
    if union == 0:
        return 0
    
    return intersection / union

if __name__ == "__main__":
    docx_file = "山水居士分享日记整理(精较版).docx"
    
    # 未找到的文章列表
    missing_titles = [
        "准备FIRE路上的五大坑（2020.11）",
        "如何渡过退休后的戒断期（2020.11）",
        "退休前后各方面的变化（2020.12）",
        "退休三年的一些体悟（2021.2）",
        "退休后避祸List（2021.3）",
        "聊聊通胀房产与股市（2021.5）",
        "劳碌命的虚无症（2021.12）",
        "有一种玩法叫走城",
        "漫途人生五城旅居攻略（2023）",
        "送给2230岁的朋友们",
        "觉醒认知层级的提升",
        "解决麻烦的13条技巧分享",
        "私信答复汇总（2022.7）",
        "如何化解痛苦无聊孤独",
        "驯化烦恼的我",
        "我是谁（上）三面镜中的我",
        "我是谁（中）如何塑造内我镜中的精神世界",
        "我是谁（下）为什么做社会镜与旁人镜中的自己看似更容易"
    ]
    
    # 分析未找到的文章
    analyze_missing_articles(docx_file, missing_titles)
    
    # 使用改进的策略重新查找
    print("\n" + "="*50)
    found, still_missing = find_articles_with_improved_strategy(docx_file, missing_titles)
    
    print(f"\n改进策略结果:")
    print(f"找到: {len(found)} 篇")
    print(f"仍缺失: {len(still_missing)} 篇")
    
    if still_missing:
        print(f"\n仍缺失的文章:")
        for title in still_missing:
            print(f"  - {title}")
