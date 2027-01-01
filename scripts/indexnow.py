# -*- coding: utf-8 -*-
"""Отправка URL в IndexNow: глобальная точка + напрямую в Яндекс (без Вебмастера).

Использование из корня проекта:
    python3 scripts/indexnow.py --all            # отправить все URL из sitemap.xml
    python3 scripts/indexnow.py --base HEAD~1    # только URL изменённых HTML-файлов
    python3 scripts/indexnow.py --all --dry-run  # показать запрос без отправки

Ключ берётся из файла <key>.txt в корне сайта: имя файла == его содержимое.
Google не участвует в IndexNow — для него используйте Search Console и sitemap.xml.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE_HOST = "aoianimexyz.github.io"
SITE_URL = "https://" + SITE_HOST
# Глобальная точка передаёт уведомления всем участникам (Bing, Seznam, Naver, Yep),
# прямая точка Яндекса дополнительно гарантирует доставку в Яндекс без Вебмастера.
DEFAULT_ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://yandex.com/indexnow",
]


def find_key():
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith(".txt"):
            continue
        key = name[:-4]
        if not re.fullmatch(r"[0-9a-fA-F]{8,128}", key):
            continue
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            content = f.read().strip()
        if content == key:
            return key
    raise SystemExit("Ключевой файл <key>.txt не найден в корне проекта")


def sitemap_urls():
    tree = ET.parse(os.path.join(ROOT, "sitemap.xml"))
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [el.text.strip() for el in tree.findall(".//s:loc", ns) if el.text]


def changed_urls(base):
    """Преобразует изменённые HTML-файлы в URL сайта."""
    result = subprocess.run(
        ["git", "diff", "--name-only", base + "..HEAD"],
        cwd=ROOT, capture_output=True, text=True, check=True
    )
    urls = []
    for line in result.stdout.splitlines():
        path = line.strip()
        if not path.endswith(".html"):
            continue
        if path == "index.html":
            urls.append(SITE_URL + "/")
        elif path.endswith("/index.html"):
            urls.append(SITE_URL + "/" + path[:-len("index.html")])
    return urls


def submit(urls, key, endpoint, dry_run=False):
    if not urls:
        print("Нет URL для отправки")
        return True
    payload = {
        "host": SITE_HOST,
        "key": key,
        "keyLocation": f"{SITE_URL}/{key}.txt",
        "urlList": urls,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if dry_run:
        print("DRY RUN:", endpoint)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return True
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status = resp.status
            body = resp.read().decode("utf-8", "replace")
            print(f"{endpoint} -> HTTP {status}: {len(urls)} URL")
            if body:
                print(body[:500])
            return 200 <= status < 300
    except urllib.error.HTTPError as e:
        print(f"{endpoint} -> HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")
        return False
    except urllib.error.URLError as e:
        print("Ошибка сети:", e.reason)
        return False


def main():
    parser = argparse.ArgumentParser(description="Отправить URL в IndexNow")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="все URL из sitemap.xml")
    group.add_argument("--base", default="HEAD~1", help="git-референс для расчёта изменённых URL")
    parser.add_argument("--url", action="append", help="явный URL (можно повторять)")
    parser.add_argument("--endpoint", action="append", help="переопределить эндпоинт (можно повторять)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    key = find_key()
    if args.url:
        urls = args.url
    elif args.all:
        urls = sitemap_urls()
    else:
        urls = changed_urls(args.base)
    endpoints = args.endpoint or DEFAULT_ENDPOINTS
    ok = all(submit(urls, key, endpoint, args.dry_run) for endpoint in endpoints)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
