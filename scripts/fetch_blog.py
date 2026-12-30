"""네이버 블로그 RSS를 읽어 posts.json을 만듭니다. (GitHub Actions가 자동으로 실행)

고칠 곳은 아래 세 줄뿐입니다.
"""
import json, re, sys, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

BLOG_ID = "barunmom_icheon"   # 네이버 블로그 아이디
CATEGORIES = []                # 비워 두면 모든 글. 예: ["건강 이야기", "통증"] 처럼 블로그 카테고리 이름을 적으면 그 글만 가져옵니다
MAX_POSTS = 8                  # 홈페이지에 보여 줄 글 개수

RSS = f"https://rss.blog.naver.com/{BLOG_ID}.xml"
OUT = "posts.json"


def parse(xml_text):
    root = ET.fromstring(xml_text)
    posts = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip().split("?")[0]
        category = (item.findtext("category") or "").strip()
        if not title or not link:
            continue
        if CATEGORIES and category not in CATEGORIES:
            continue
        date = ""
        try:
            date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%Y.%m.%d")
        except Exception:
            pass
        posts.append({"title": re.sub(r"\s+", " ", title), "link": link, "category": category, "date": date})
    return posts[:MAX_POSTS]


def main():
    if len(sys.argv) > 1:                      # 시험용: python fetch_blog.py sample.xml
        xml_text = open(sys.argv[1], encoding="utf-8").read()
    else:
        req = urllib.request.Request(RSS, headers={"User-Agent": "Mozilla/5.0 (compatible; barunmom-site)"})
        xml_text = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    posts = parse(xml_text)
    if not posts:                              # 글을 못 읽었으면 기존 목록을 그대로 둡니다
        print("가져온 글이 없어 posts.json을 바꾸지 않았습니다.")
        return
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)
    print(f"{len(posts)}개 글을 posts.json에 적었습니다.")


if __name__ == "__main__":
    main()
