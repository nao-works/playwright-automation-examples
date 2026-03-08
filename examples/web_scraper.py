"""
Web スクレイピングサンプル — quotes.toscrape.com からデータを取得して CSV 出力

機能:
- ページネーション対応（全ページを自動巡回）
- テーブル / リスト形式のデータを構造化して取得
- CSV ファイルへの出力

使い方:
    python examples/web_scraper.py
"""

import csv
import os
from playwright.sync_api import sync_playwright


def scrape_quotes(output_path: str = "output/quotes.csv") -> list[dict]:
    """
    quotes.toscrape.com から名言データをスクレイピングする。

    Returns:
        取得した名言のリスト（各要素は dict: text, author, tags）
    """
    quotes = []

    with sync_playwright() as p:
        # Chromium をヘッドレスモードで起動
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        page_num = 1
        base_url = "https://quotes.toscrape.com"

        while True:
            url = f"{base_url}/page/{page_num}/"
            print(f"[INFO] ページ {page_num} を取得中: {url}")

            page.goto(url, wait_until="domcontentloaded")

            # 名言の要素を取得
            quote_elements = page.query_selector_all("div.quote")

            # 名言が見つからなければ終了（最終ページを超えた）
            if not quote_elements:
                print(f"[INFO] ページ {page_num} にデータなし。取得完了。")
                break

            for el in quote_elements:
                text = el.query_selector("span.text").inner_text()
                author = el.query_selector("small.author").inner_text()

                # タグを取得（複数ある場合はカンマ区切り）
                tag_elements = el.query_selector_all("a.tag")
                tags = ", ".join([t.inner_text() for t in tag_elements])

                quotes.append({
                    "text": text.strip("\u201c\u201d"),  # 装飾引用符を除去
                    "author": author,
                    "tags": tags,
                })

            page_num += 1

        browser.close()

    print(f"[INFO] 合計 {len(quotes)} 件の名言を取得しました。")

    # CSV に出力
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        writer.writerows(quotes)

    print(f"[INFO] CSV 出力完了: {output_path}")
    return quotes


if __name__ == "__main__":
    results = scrape_quotes()

    # 取得結果のプレビュー（先頭5件）
    print("\n--- プレビュー（先頭5件） ---")
    for i, q in enumerate(results[:5], 1):
        print(f"{i}. \"{q['text'][:50]}...\" — {q['author']}")
