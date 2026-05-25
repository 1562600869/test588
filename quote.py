#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
import os
import sys
import secrets
from datetime import datetime, date
from collections import Counter

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quotes.json')


def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cmd_add(args):
    data = load_data()
    entry = {
        'content': args.content,
        'source': args.source,
        'tags': args.tag if args.tag else [],
        'date': date.today().isoformat(),
        'created_at': datetime.now().isoformat()
    }
    data.append(entry)
    save_data(data)
    print(f'已添加 #{len(data)}: {args.content}')
    if args.source:
        print(f'  来源: {args.source}')
    if args.tag:
        print(f'  标签: {", ".join(args.tag)}')


def cmd_today(args):
    data = load_data()
    today_str = date.today().isoformat()
    today_quotes = [q for q in data if q.get('date') == today_str]
    if not today_quotes:
        print('今天还没有添加任何句子。')
        return
    print(f'今天({today_str})共 {len(today_quotes)} 条：')
    for i, q in enumerate(today_quotes, 1):
        print(f'\n  {i}. {q["content"]}')
        if q.get('source'):
            print(f'     来源: {q["source"]}')
        if q.get('tags'):
            print(f'     标签: {", ".join(q["tags"])}')


def cmd_random(args):
    data = load_data()
    if not data:
        print('还没有任何记录。')
        return
    q = secrets.choice(data)
    print(q['content'])
    if q.get('source'):
        print(f'  来源: {q["source"]}')
    if q.get('tags'):
        print(f'  标签: {", ".join(q["tags"])}')
    print(f'  日期: {q["date"]}')


def cmd_search(args):
    data = load_data()
    keyword = args.keyword.lower()
    results = []
    for q in data:
        if (keyword in q['content'].lower() or
                keyword in q.get('source', '').lower()):
            results.append(q)
    if not results:
        print(f'未找到包含 "{args.keyword}" 的记录。')
        return
    print(f'找到 {len(results)} 条匹配：')
    for i, q in enumerate(results, 1):
        print(f'\n  {i}. {q["content"]}')
        if q.get('source'):
            print(f'     来源: {q["source"]}')
        if q.get('tags'):
            print(f'     标签: {", ".join(q["tags"])}')
        print(f'     日期: {q["date"]}')


def cmd_stats(args):
    data = load_data()
    total = len(data)
    print(f'总条数: {total}')
    if not data:
        return
    tag_counter = Counter()
    for q in data:
        for t in q.get('tags', []):
            tag_counter[t] += 1
    if tag_counter:
        print('\n最常用标签 TOP3:')
        for tag, count in tag_counter.most_common(3):
            print(f'  {tag}: {count} 次')


def main():
    parser = argparse.ArgumentParser(description='每日一句记录工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    add_parser = subparsers.add_parser('add', help='添加一条记录')
    add_parser.add_argument('content', help='句子内容')
    add_parser.add_argument('--source', default=None, help='来源')
    add_parser.add_argument('--tag', action='append', default=None, help='标签（可多次使用）')

    subparsers.add_parser('today', help='显示今天的记录')
    subparsers.add_parser('random', help='随机显示一条记录')

    search_parser = subparsers.add_parser('search', help='搜索关键词')
    search_parser.add_argument('keyword', help='搜索关键词')

    subparsers.add_parser('stats', help='显示统计信息')

    args = parser.parse_args()
    if args.command == 'add':
        cmd_add(args)
    elif args.command == 'today':
        cmd_today(args)
    elif args.command == 'random':
        cmd_random(args)
    elif args.command == 'search':
        cmd_search(args)
    elif args.command == 'stats':
        cmd_stats(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
