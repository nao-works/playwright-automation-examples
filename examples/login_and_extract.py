"""
ログイン認証パターン — storage_state を使った認証状態の保存・再利用

機能:
- 初回: ログインして認証状態（Cookie 等）を storage_state として保存
- 2回目以降: 保存した認証状態を読み込んでログインをスキップ
- 認証後のページからデータを取得するパターン

このサンプルは quotes.toscrape.com のログイン機能を使ってデモします。
（テスト用サイトなので任意のユーザー名/パスワードでログインできます）

使い方:
    # 初回実行（ログインして認証状態を保存）
    python examples/login_and_extract.py

    # 2回目以降（保存済みの認証状態を再利用）
    python examples/login_and_extract.py
"""

import json
import os
from playwright.sync_api import sync_playwright


# 認証状態の保存先
AUTH_STATE_FILE = "auth-state.json"


def login_and_save_state(username: str, password: str) -> None:
    """
    ログインして認証状態を保存する。

    Args:
        username: ログインユーザー名
        password: ログインパスワード
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # ログインページへ移動
        print("[INFO] ログインページを開いています...")
        page.goto("https://quotes.toscrape.com/login", wait_until="domcontentloaded")

        # ユーザー名とパスワードを入力
        print("[INFO] 認証情報を入力中...")
        page.fill('input[name="username"]', username)
        page.fill('input[name="password"]', password)

        # ログインボタンをクリック
        page.click('input[type="submit"]')

        # ログイン後のページ遷移を待つ
        page.wait_for_load_state("domcontentloaded")

        # ログイン成功の確認
        # quotes.toscrape.com ではログイン後に "Logout" リンクが表示される
        logout_link = page.query_selector('a[href="/logout"]')
        if logout_link:
            print("[INFO] ログイン成功！")
        else:
            print("[ERROR] ログインに失敗しました。")
            browser.close()
            return

        # 認証状態を保存
        # storage_state には Cookie、localStorage、sessionStorage が含まれる
        context.storage_state(path=AUTH_STATE_FILE)
        print(f"[INFO] 認証状態を保存しました: {AUTH_STATE_FILE}")

        browser.close()


def extract_with_saved_state() -> list[dict]:
    """
    保存済みの認証状態を使ってデータを取得する。

    Returns:
        取得したデータのリスト
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # 保存済みの認証状態を読み込んでコンテキストを作成
        # これにより Cookie 等が自動的にセットされ、ログイン済みの状態になる
        context = browser.new_context(storage_state=AUTH_STATE_FILE)
        page = context.new_page()

        print("[INFO] 保存済みの認証状態でページを開いています...")
        page.goto("https://quotes.toscrape.com", wait_until="domcontentloaded")

        # ログイン済みか確認
        logout_link = page.query_selector('a[href="/logout"]')
        if logout_link:
            print("[INFO] 認証状態の再利用に成功（ログイン済み）")
        else:
            print("[WARN] 認証状態が無効です。再ログインが必要です。")
            browser.close()
            return []

        # ログイン後のみ見えるデータを取得する例
        # （quotes.toscrape.com では goodreads リンクがログイン後に見える）
        quotes = []
        quote_elements = page.query_selector_all("div.quote")

        for el in quote_elements:
            text = el.query_selector("span.text").inner_text()
            author = el.query_selector("small.author").inner_text()

            # ログイン後のみ表示される Goodreads リンクを取得
            goodreads_link = el.query_selector('a[href*="goodreads"]')
            goodreads_url = goodreads_link.get_attribute("href") if goodreads_link else None

            quotes.append({
                "text": text.strip("\u201c\u201d"),
                "author": author,
                "goodreads_url": goodreads_url,
            })

        print(f"[INFO] {len(quotes)} 件のデータを取得しました。")
        browser.close()

    return quotes


def main():
    """
    メイン処理:
    1. 認証状態ファイルがなければログインして保存
    2. 認証状態を使ってデータ取得
    """
    if not os.path.exists(AUTH_STATE_FILE):
        print("=== 初回実行: ログイン + 認証状態保存 ===\n")
        # テスト用サイトなので任意のユーザー名/パスワードでOK
        login_and_save_state(username="testuser", password="testpass")
        print()
    else:
        print(f"=== 認証状態ファイルを検出: {AUTH_STATE_FILE} ===\n")

    print("=== データ取得 ===\n")
    data = extract_with_saved_state()

    if data:
        print("\n--- 取得データ（先頭3件） ---")
        for i, item in enumerate(data[:3], 1):
            print(f"{i}. \"{item['text'][:50]}...\" — {item['author']}")
            if item.get("goodreads_url"):
                print(f"   Goodreads: {item['goodreads_url']}")


if __name__ == "__main__":
    main()
