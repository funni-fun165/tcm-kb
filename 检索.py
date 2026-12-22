#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地全文检索 —— 不联网也能搜这个仓库。

用法：
    python3 检索.py 意识强度            # 搜关键词
    python3 检索.py 意识强度 --limit 20 # 多看几条
    python3 检索.py 意识强度 --group 集录   # 只在某个分组里搜
    python3 检索.py --build              # 重建索引（第一次用会自动建）
    python3 检索.py --stats              # 看库有多大

特点：
  * 中文按【二字组】切分 ⇒ 「意识」「强度」这种两字词也能搜到
    （GitHub 站内搜索、FTS trigram 都搜不了两字中文）
  * 纯标准库，无第三方依赖
  * 索引只存位置不存正文 ⇒ 体积小，结果再回原文件取
"""
import argparse
import json
import os
import re
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, '语料库')
INDEX = os.path.join(HERE, '.检索索引.sqlite')


def is_cjk(ch):
    return '一' <= ch <= '鿿'


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def build(force=False):
    if os.path.exists(INDEX) and not force:
        print('索引已存在：%s（要重建请加 --build --force）' % INDEX)
        return
    if os.path.exists(INDEX):
        os.remove(INDEX)
    db = sqlite3.connect(INDEX)
    db.execute('PRAGMA journal_mode=OFF')
    db.execute('PRAGMA synchronous=OFF')
    db.execute('CREATE TABLE doc(id INTEGER PRIMARY KEY, path TEXT, title TEXT, grp TEXT, chars INT)')
    db.execute('CREATE TABLE gram(g TEXT, did INT, cnt INT)')
    db.execute('CREATE INDEX ix_gram ON gram(g)')
    db.execute('CREATE INDEX ix_doc ON doc(path)')

    files = []
    for root, _dirs, names in os.walk(CORPUS):
        for n in names:
            if n.endswith('.md'):
                files.append(os.path.join(root, n))
    files.sort()

    docs = []
    grams = []
    did = 0
    for i, f in enumerate(files):
        try:
            raw = open(f, 'rb').read().decode('utf-8', 'ignore')
        except OSError:
            continue
        rel = os.path.relpath(f, HERE)
        title = ''
        grp = rel.replace('语料库' + os.sep, '').split(os.sep)
        # 🔴 中医库多一层来源目录（01-神农本草经 / 02-黄帝内经 / ...）
        #    ⇒ 分组名取「来源目录 + 文件名首段」两段
        if len(grp) >= 2:
            grp = [grp[0]] + grp[1:-1]
        group = grp[0] if len(grp) > 1 else '未分类'
        m = re.search(r'^#\s+(.+)$', raw, re.M)
        if m:
            title = m.group(1).strip()
        # 🔴🔴🔴 2026-12-22 中医库：文件用 YAML frontmatter（title:/group:），没有 markdown 一级标题
        fm = re.match(r'^---\n(.*?)\n---\n', raw, re.S)
        if fm:
            head = fm.group(1)
            mt = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', head, re.M)
            if mt:
                title = mt.group(1).strip()
            mg = re.search(r'^group:\s*["\']?(.+?)["\']?\s*$', head, re.M)
            if mg:
                group = mg.group(1).strip()
            elif len(grp) >= 1:
                group = grp[0]
        if not title:
            title = re.sub(r'^\d+_', '', os.path.basename(f)).replace('.md', '')
        text = raw
        # 只索引正文，去掉 YAML 头和代码块
        text = re.sub(r'^---\n.*?\n---\n', '', text, flags=re.S)
        text = re.sub(r'```.*?```', '', text, flags=re.S)
        did += 1
        docs.append((did, rel, title, group, len(text)))
        # 二字组
        prev = None
        cnt = {}
        for ch in text:
            if is_cjk(ch):
                if prev:
                    cnt[prev + ch] = cnt.get(prev + ch, 0) + 1
                prev = ch
            else:
                prev = None
        for g, c in cnt.items():
            grams.append((g, did, c))
        if (i + 1) % 500 == 0:
            print('  已处理 %d/%d' % (i + 1, len(files)))

    db.executemany('INSERT INTO doc VALUES(?,?,?,?,?)', docs)
    db.executemany('INSERT INTO gram VALUES(?,?,?)', grams)
    db.commit()
    db.execute('VACUUM')
    db.close()
    total = sum(d[4] for d in docs)
    print('索引完成：%d 篇 / %,d 字  →  %s' % (len(docs), total, INDEX)
          if False else '索引完成：%d 篇 / %s 字  →  %s' % (len(docs), '{:,}'.format(total), INDEX))


def open_index():
    if not os.path.exists(INDEX):
        print('首次使用，正在建索引（几十秒）…', file=sys.stderr)
        build()
    return sqlite3.connect(INDEX)


def terms_of(q):
    """中文按【二字组】切，英文/数字按词切。

    🔴 「意识强度」必须切成 意识 / 识强 / 强度 三个二字组。
       整串「意识强度」不是索引里的词 ⇒ 查不到任何东西。
       索引里存的正是滑动窗口产生的二字组，所以这里也用同样的切法。
    """
    out = []
    buf = ''
    for ch in q:
        if is_cjk(ch):
            buf += ch
        else:
            if len(buf) >= 2:
                out.extend(_bigrams(buf))
            buf = ''
    if len(buf) >= 2:
        out.extend(_bigrams(buf))
    for w in re.findall(r'[a-zA-Z0-9]{2,}', q.lower()):
        out.append(w)
    return out


def _bigrams(s):
    """滑动窗口二字组：'意识强度' -> ['意识','识强','强度']"""
    if len(s) == 1:
        return [s]
    return [s[i:i + 2] for i in range(len(s) - 1)]


def search(q, limit=10, group=None):
    db = open_index()
    ts = terms_of(q)
    if not ts:
        print('搜索词太短（至少两个字）')
        return
    scores = {}
    for t in ts:
        rows = db.execute(
            'SELECT g.g, g.did, g.cnt, d.path, d.title, d.grp FROM gram g '
            'JOIN doc d ON d.id=g.did WHERE g.g=?', (t,)).fetchall()
        for g, did, cnt, path, title, grp in rows:
            if group and grp != group:
                continue
            key = did
            prev = scores.get(key)
            # 🔴 排序要点：标题命中要【压倒】正文频次。
            #    否则「意识」这种高频词会把「只是顺带提一句」的长文档顶到最前，
            #    而真正的正主（标题就叫《意识强度是什么》��被埋掉。
            #    公式：标题命中 = 1000 分，正文频次用对数压缩（避免长文档堆分）。
            import math
            bonus = 1000.0 if t in (title or '') else 0.0
            val = math.log(1 + cnt) * 10.0 + bonus
            if prev is None:
                scores[key] = (val, {t}, path, title, grp)
            else:
                scores[key] = (prev[0] + val, prev[1] | {t}, path, title, grp)
    if not scores:
        print('没找到「%s」' % q)
        return
    ranked = sorted(scores.items(), key=lambda kv: -kv[1][0])
    print('共 %d 条命中，显示前 %d 条：' % (len(ranked), min(limit, len(ranked))))
    print()
    for i, (did, (sc, hits, path, title, grp)) in enumerate(ranked[:limit], 1):
        print('%2d. [%s] %s' % (i, grp, title or '(无标题)'))
        print('    %s   命中 %d 词  得分 %.0f' % (path, len(hits), sc))
        try:
            raw = open(os.path.join(HERE, path), 'rb').read().decode('utf-8', 'ignore')
            idx = raw.find(q)
            if idx < 0:
                for t in hits:
                    idx = raw.find(t)
                    if idx >= 0:
                        break
            if idx >= 0:
                seg = norm(raw[max(0, idx - 60):idx + 120])
                print('    …%s…' % seg)
        except OSError:
            pass
        print()


def stats():
    db = open_index()
    n, c = db.execute('SELECT COUNT(*), SUM(chars) FROM doc').fetchone()
    g = db.execute('SELECT COUNT(*) FROM gram').fetchone()[0]
    print('文档 %d 篇 / %s 字' % (n, '{:,}'.format(c or 0)))
    print('二字组索引词条 %s 个' % '{:,}'.format(g))
    print('索引文件 %s（%.1f MB）' % (INDEX, os.path.getsize(INDEX) / 1048576))
    print()
    print('按分组：')
    for grp, cnt, ch in db.execute(
            'SELECT grp, COUNT(*), SUM(chars) FROM doc GROUP BY grp ORDER BY COUNT(*) DESC'):
        print('  %-28s %5d 篇  %s 字' % (grp, cnt, '{:,}'.format(ch or 0)))


def main():
    ap = argparse.ArgumentParser(description='本地全文检索')
    ap.add_argument('query', nargs='*', help='关键词')
    ap.add_argument('--build', action='store_true', help='建索引')
    ap.add_argument('--force', action='store_true', help='配合 --build 强制重建')
    ap.add_argument('--stats', action='store_true', help='看统计')
    ap.add_argument('--limit', type=int, default=10, help='显示条数')
    ap.add_argument('--group', default=None, help='限定分组')
    a = ap.parse_args()

    if a.build:
        build(force=a.force)
        return
    if a.stats:
        stats()
        return
    if not a.query:
        ap.print_help()
        return
    search(' '.join(a.query), limit=a.limit, group=a.group)


if __name__ == '__main__':
    main()
