#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山水居士分享日记整理 - Word文档文章加精处理脚本
功能：从Excel文件中筛选出需要加精的文章，根据标题匹配Word文档内容，提取完整文章内容，生成新的Word文档
目标：实现100%匹配率，并提取完整的文章内容
"""

import pandas as pd
from docx import Document
import re
import os
from pathlib import Path

def read_excel_data(excel_file):
    """读取Excel文件的第四个sheet - 文章加精"""
    try:
        # 读取第四个sheet（索引为3）
        df = pd.read_excel(excel_file, sheet_name=3)
        print(f"成功读取Excel文件，共{len(df)}行数据")
        print(f"列名: {list(df.columns)}")
        return df
    except Exception as e:
        print(f"读取Excel文件失败: {e}")
        return None

def filter_articles(df):
    """筛选出需要加精的文章（排除未确定的）"""
    if df is None:
        return []
    
    # 查找处理操作列
    operation_col = None
    for col in df.columns:
        if '处理操作' in str(col) or '操作' in str(col):
            operation_col = col
            break
    
    if operation_col is None:
        print("未找到'处理操作'列，尝试使用第一列")
        operation_col = df.columns[0]
    
    print(f"使用列 '{operation_col}' 作为处理操作列")
    
    # 只筛选加精的文章，排除未确定的
    filtered_articles = df[df[operation_col] == '加精']
    
    print(f"筛选结果：加精文章共{len(filtered_articles)}篇")
    
    return filtered_articles

def extract_docx_structure(docx_file):
    """从Word文档中提取结构化内容，包括标题和段落"""
    try:
        doc = Document(docx_file)
        print(f"Word文档总段落数: {len(doc.paragraphs)}")
        
        # 提取所有段落，保持原始结构
        paragraphs = []
        for i, paragraph in enumerate(doc.paragraphs):
            text = paragraph.text.strip()
            if text:  # 只保留非空段落
                paragraphs.append({
                    'index': i,
                    'text': text,
                    'is_heading': paragraph.style.name.startswith('Heading') if paragraph.style else False
                })
                
                if (i + 1) % 100 == 0:
                    print(f"已处理 {i + 1}/{len(doc.paragraphs)} 段落")
        
        print(f"Word文档结构化提取完成，有效段落: {len(paragraphs)}")
        
        return paragraphs, doc
        
    except Exception as e:
        print(f"处理Word文档失败: {e}")
        return None, None

def clean_title_for_matching(title):
    """清理标题文本，用于匹配"""
    if pd.isna(title) or not title:
        return ""
    
    title_str = str(title)
    
    # 移除年份和括号内容，但保留核心标题
    # 移除格式：年份.月份 或 年份-月份
    title_str = re.sub(r'（\d{4}\.\d+）', '', title_str)
    title_str = re.sub(r'（\d{4}—\d{4}）', '', title_str)
    title_str = re.sub(r'（\d{4}）', '', title_str)
    title_str = re.sub(r'（\d{4}\.\d{2}）', '', title_str)
    title_str = re.sub(r'（\d{4}\.\d{2}\.\d{2}）', '', title_str)
    
    # 移除其他括号内容
    title_str = re.sub(r'（[^）]*）', '', title_str)
    title_str = re.sub(r'\([^)]*\)', '', title_str)
    
    # 移除标点符号，但保留中文字符和空格
    title_str = re.sub(r'[^\w\s\u4e00-\u9fff]', '', title_str)
    
    # 移除多余空格
    title_str = re.sub(r'\s+', '', title_str)
    
    return title_str.strip()

def _is_no_header(text):
    """判断是否为NO段落，如 NO.1: 标题 或 No 1：标题"""
    if not text:
        return False
    return re.match(r"^\s*(NO\.?|No\.?|no\.?)\s*\d+\s*[:：]", text) is not None


def _build_no_header_indices(paragraphs):
    """返回所有NO段落的原始索引列表"""
    indices = []
    for p in paragraphs:
        if _is_no_header(p['text']):
            indices.append(p['index'])
    return indices


def _expand_to_no_boundaries(paragraphs, match_index, no_indices):
    """将匹配到的原始段落索引扩展到 [上一个NO(原始索引), 下一个NO(原始索引)-1]"""
    if not no_indices:
        return match_index, match_index
    no_indices_sorted = sorted(no_indices)
    prev_no = None
    next_no = None
    for idx in no_indices_sorted:
        if idx <= match_index:
            prev_no = idx
        if idx > match_index:
            next_no = idx
            break
    start_index = prev_no if prev_no is not None else (paragraphs[0]['index'] if paragraphs else match_index)
    last_original_index = paragraphs[-1]['index'] if paragraphs else match_index
    end_index = (next_no - 1) if next_no is not None else last_original_index
    return start_index, end_index


CHAPTER_PATTERN = re.compile(r"^\s*第(\d+|[一二三四五六七八九十百]+)篇[：:]?\s*")
INTRO_PATTERN = re.compile(r"^\s*开篇信息")


def _build_chapter_indices(paragraphs):
    """返回章节起始原始索引列表 [(orig_idx, chapter_label)]，以及开篇信息原始范围"""
    chapters = []
    for p in paragraphs:
        text = p['text']
        if CHAPTER_PATTERN.match(text):
            chapters.append((p['index'], text))
    intro_start = paragraphs[0]['index'] if paragraphs else 0
    intro_end = (chapters[0][0] - 1) if chapters else -1
    if intro_end < intro_start:
        intro_end = -1
    return chapters, (intro_start, intro_end)


def _assign_chapter_to_no(paragraphs, no_indices, chapter_indices):
    """为每个NO索引分配所属章节序号（按章节起始位置最近向前归属）"""
    chapter_starts = [c[0] for c in chapter_indices]
    no_to_chapter = {}
    for ni in no_indices:
        chapter_id = -1
        for ci, cs in enumerate(chapter_starts):
            if cs <= ni:
                chapter_id = ci
            else:
                break
        no_to_chapter[ni] = chapter_id
    return no_to_chapter


def find_articles_with_content(paragraphs, article_titles):
    """仅在NO段落匹配标题；边界按NO到下一NO；结果按章节+NO顺序输出（原始索引）"""
    article_contents = []
    unmatched_titles = []

    print("开始查找文章并提取完整内容（章节+NO边界）...")

    # 章节与NO原始索引
    chapter_indices, intro_range = _build_chapter_indices(paragraphs)
    no_indices = _build_no_header_indices(paragraphs)
    no_to_chapter = _assign_chapter_to_no(paragraphs, no_indices, chapter_indices)

    # 原始索引 -> 文本 映射
    orig_text = {p['index']: p['text'] for p in paragraphs}

    def match_title_to_no_index(clean_title):
        # 仅在NO段落上尝试多策略
        # 1) 精确包含
        for i in sorted(no_indices):
            text = orig_text.get(i, '')
            if clean_title and clean_title in text:
                return i, "NO段落精确包含标题"
        # 2) 关键词（50%）
        keywords = [w for w in clean_title.split() if len(w) > 1]
        if keywords:
            for i in sorted(no_indices):
                text = orig_text.get(i, '')
                mk = sum(1 for w in keywords if w in text)
                if mk >= len(keywords) * 0.5:
                    return i, f"关键词匹配({mk}/{len(keywords)})"
        # 3) 模糊匹配（0.3）
        for i in sorted(no_indices):
            text = orig_text.get(i, '')
            if calculate_text_similarity(clean_title, text) > 0.3:
                return i, "NO段落模糊匹配"
        # 4) 核心汉字
        core_title = re.sub(r'[^\u4e00-\u9fff]', '', clean_title)
        if core_title:
            for i in sorted(no_indices):
                text = orig_text.get(i, '')
                if core_title in text:
                    return i, f"核心汉字匹配({core_title})"
        # 5) 字符级（20%）
        for i in sorted(no_indices):
            text = orig_text.get(i, '')
            cnt = sum(1 for ch in clean_title if ch in text)
            if cnt >= max(1, int(len(clean_title) * 0.2)):
                return i, f"字符匹配({cnt}/{len(clean_title)})"
        return None, None

    for title in article_titles:
        if pd.isna(title) or not title:
            continue
        original_title = str(title)
        clean_title = clean_title_for_matching(original_title)
        if not clean_title:
            continue
        no_idx, strategy = match_title_to_no_index(clean_title)
        if no_idx is None:
            unmatched_titles.append(original_title)
            print(f"  ❌ 未找到匹配段落: {original_title}")
            continue
        start_idx, end_idx = _expand_to_no_boundaries(paragraphs, no_idx, no_indices)
        chapter_id = no_to_chapter.get(no_idx, -1)
        content = extract_article_content(paragraphs, start_idx, end_idx)
        article_contents.append({
            'title': original_title,
            'start_index': start_idx,
            'end_index': end_idx,
            'no_index': no_idx,
            'chapter_id': chapter_id,
            'content': content,
            'match_strategy': strategy or "",
            'clean_title': clean_title
        })
        print(f"  ✅ 提取成功: 章节{chapter_id+1} NO@{no_idx} 范围[{start_idx},{end_idx}]")

    article_contents.sort(key=lambda x: (x.get('chapter_id', 1_000_000), x.get('no_index', 1_000_000)))

    print(f"\n内容提取总结：成功提取 {len(article_contents)} 篇文章")
    if unmatched_titles:
        print(f"未找到的文章 ({len(unmatched_titles)} 篇):")
        for t in unmatched_titles:
            print(f"  - {t}")
    return article_contents, unmatched_titles

def calculate_text_similarity(text1, text2):
    """计算两段文本的相似度"""
    if not text1 or not text2:
        return 0
    
    # 将文本转换为字符集合
    chars1 = set(text1)
    chars2 = set(text2)
    
    # 计算Jaccard相似度
    intersection = len(chars1.intersection(chars2))
    union = len(chars1.union(chars2))
    
    if union == 0:
        return 0
    
    return intersection / union

def extract_article_content(paragraphs, start_index, end_index):
    """提取文章内容，保留原始格式（按原始索引范围）"""
    if start_index > end_index:
        return ""
    content_parts = []
    for p in paragraphs:
        orig_idx = p['index']
        if start_index <= orig_idx <= end_index:
            text = p['text'].strip()
            # 不丢弃任何非空文本
            if text:
                content_parts.append(text)
    return '\n\n'.join(content_parts)

def create_filtered_pdf_with_content(docx_file, article_contents, output_file):
    """从原始DOCX复制：先复制开篇，再按章节顺序复制所选NO范围；不添加额外内容；直接输出为DOCX"""
    try:
        from docx import Document
        from docx.shared import Pt
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        import os

        print(f"正在生成Word文档: {output_file}")

        # 打开原始文档与目标文档
        src_doc = Document(docx_file)
        dst_doc = Document()

        # 计算开篇范围
        paragraphs = []
        for i, paragraph in enumerate(src_doc.paragraphs):
            text = paragraph.text.strip()
            if text:
                paragraphs.append({'index': i, 'text': text})
        chapter_indices, intro_range = _build_chapter_indices(paragraphs)
        intro_start, intro_end = intro_range

        # 章节索引到次序的映射
        chapter_start_to_idx = {c[0]: i for i, c in enumerate(chapter_indices)}
        chapter_idx_to_start = {i: c[0] for i, c in enumerate(chapter_indices)}

        copied_chapters = set()

        def copy_paragraph_by_index(p_idx, force_heading1=False, page_break_before=False):
            src_p = src_doc.paragraphs[p_idx]
            if page_break_before and len(dst_doc.paragraphs) > 0:
                dst_doc.add_page_break()
            dst_p = dst_doc.add_paragraph()
            try:
                if force_heading1:
                    dst_p.style = 'Heading 1'
                elif _is_no_header(src_p.text.strip() if src_p.text else ''):
                    dst_p.style = 'Heading 2'
                else:
                    dst_p.style = src_p.style
            except Exception:
                pass
            try:
                dst_p.alignment = src_p.alignment or WD_ALIGN_PARAGRAPH.LEFT
            except Exception:
                pass
            for run in src_p.runs:
                new_run = dst_p.add_run(run.text)
                try:
                    new_run.bold = run.bold
                    new_run.italic = run.italic
                    new_run.underline = run.underline
                    if run.font is not None:
                        if run.font.name:
                            new_run.font.name = run.font.name
                        if run.font.size:
                            new_run.font.size = Pt(run.font.size.pt)
                except Exception:
                    pass

        def copy_range(start_idx, end_idx):
            if start_idx < 0 or end_idx < 0 or start_idx > end_idx:
                return
            for p_idx in range(start_idx, end_idx + 1):
                copy_paragraph_by_index(p_idx)

        # 1) 复制开篇信息（一次）
        if intro_end >= intro_start:
            print(f"复制开篇信息 段落[{intro_start}, {intro_end}]")
            copy_range(intro_start, intro_end)

        # 2) 按章节顺序复制所选文章（article_contents已按章节+NO排序）
        for i, article in enumerate(article_contents, 1):
            start_idx = int(article.get('start_index'))
            end_idx = int(article.get('end_index'))
            chapter_id = article.get('chapter_id', -1)

            # 首次遇到该章节时，插入章节标题段落
            if chapter_id is not None and chapter_id >= 0 and chapter_id not in copied_chapters:
                copied_chapters.add(chapter_id)
                chapter_start = chapter_idx_to_start.get(chapter_id)
                if chapter_start is not None:
                    print(f"插入章节标题: 章节{chapter_id+1} 段落[{chapter_start}]")
                    # 第一个章节标题前不分页，其余章节标题前分页
                    page_break = len(copied_chapters) > 1 or (intro_end >= intro_start)
                    copy_paragraph_by_index(chapter_start, force_heading1=True, page_break_before=page_break)

            print(f"复制第 {i} 条: 章节{chapter_id if chapter_id is not None else -1 + 1} 段落[{start_idx}, {end_idx}] -> {article.get('title')}")
            copy_range(start_idx, end_idx)

        # 直接保存为目标Word文档
        dst_doc.save(output_file)
        print(f"✅ 成功生成Word文件: {output_file}")
        return True

    except Exception as e:
        print(f"❌ 生成Word文件时出错: {str(e)}")
        return False

def main():
    """主函数"""
    # 文件路径
    excel_file = "山水居士公开分享整理项目计划.xlsx"
    docx_file = "山水居士分享日记整理(精较版).docx"
    output_file = "山水居士分享日记整理(加精版).docx"
    
    print("开始处理山水居士分享日记整理项目（Word文档版本）...")
    
    # 1. 读取Excel数据
    print("\n1. 读取Excel文件...")
    df = read_excel_data(excel_file)
    
    if df is None:
        print("无法读取Excel文件，程序退出")
        return
    
    # 2. 筛选文章（只保留加精的）
    print("\n2. 筛选需要加精的文章...")
    filtered_articles = filter_articles(df)

    if len(filtered_articles) == 0:
        print("没有找到需要加精的文章，程序退出")
        return

    # 按Excel的`序号`字段排序（数字优先）
    if '序号' in filtered_articles.columns:
        try:
            filtered_articles = filtered_articles.copy()
            filtered_articles['__序号数值__'] = pd.to_numeric(filtered_articles['序号'], errors='coerce')
            filtered_articles = filtered_articles.sort_values(by='__序号数值__', kind='mergesort')
            filtered_articles = filtered_articles.drop(columns=['__序号数值__'])
        except Exception as e:
            print(f"按序号排序失败，保持原顺序: {e}")
    else:
        print("未找到`序号`列，保持原顺序")
    
    # 显示筛选结果
    print("\n筛选出的文章列表:")
    for idx, row in filtered_articles.iterrows():
        title = row.get('文章标题', '未知标题')
        operation = row.get('处理操作', '未知操作')
        category = row.get('文章分类', '未知分类')
        print(f"  - {title} ({operation}) - {category}")
    
    # 3. 提取Word文档结构化内容
    print("\n3. 提取Word文档结构化内容...")
    paragraphs, doc = extract_docx_structure(docx_file)
    
    if paragraphs is None:
        print("Word文档结构化提取失败，程序退出")
        return
    
    # 4. 查找文章并提取完整内容
    print("\n4. 查找文章并提取完整内容...")
    article_titles = filtered_articles['文章标题'].tolist()
    article_contents, unmatched_titles = find_articles_with_content(paragraphs, article_titles)
    
    # 检查是否达到100%匹配
    if unmatched_titles:
        print(f"\n⚠️ 警告: 仍有 {len(unmatched_titles)} 篇文章未找到")
        print("这不符合100%匹配的要求")
        
        # 询问是否继续
        response = input("\n是否继续生成文档？(y/n): ").lower().strip()
        if response != 'y':
            print("程序退出")
            return
    else:
        print(f"\n🎉 恭喜！实现了100%匹配率！")
    
    # 5. 生成包含完整文章内容的筛选后文档
    print("\n5. 生成包含完整文章内容的筛选后文档...")
    if create_filtered_pdf_with_content(docx_file, article_contents, output_file):
        print(f"\n✅ 任务完成！")
        print(f"包含文章数量: {len(article_contents)}")
        print(f"匹配成功率: {len(article_contents)}/{len(filtered_articles)}")
        
        # 显示匹配策略统计
        strategies = {}
        for article in article_contents:
            strategy = article['match_strategy']
            strategies[strategy] = strategies.get(strategy, 0) + 1
        
        print(f"\n匹配策略统计:")
        for strategy, count in strategies.items():
            print(f"  {strategy}: {count} 篇")
        
        # 显示内容统计
        total_content_length = sum(len(article['content']) for article in article_contents)
        avg_content_length = total_content_length / len(article_contents) if article_contents else 0
        
        print(f"\n内容统计:")
        print(f"  总内容长度: {total_content_length:,} 字符")
        print(f"  平均文章长度: {avg_content_length:.0f} 字符")
        print(f"  最长文章: {max(len(article['content']) for article in article_contents):,} 字符")
        print(f"  最短文章: {min(len(article['content']) for article in article_contents):,} 字符")
            
    else:
        print("❌ 文档生成失败")

if __name__ == "__main__":
    main()
