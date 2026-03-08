"""
フォーム自動入力サンプル — httpbin.org/forms/post を使ったデモ

機能:
- フォームの各フィールドへの自動入力（テキスト、セレクト、チェックボックス、テキストエリア）
- 入力前後のスクリーンショット保存
- 送信結果の確認

使い方:
    python examples/form_automation.py
"""

import json
import os
from playwright.sync_api import sync_playwright


def automate_form(save_screenshots: bool = True) -> dict:
    """
    httpbin.org のサンプルフォームに自動入力して送信する。

    Args:
        save_screenshots: スクリーンショットを保存するかどうか

    Returns:
        送信結果（httpbin が返す JSON レスポンス）
    """
    screenshot_dir = "screenshots"
    if save_screenshots:
        os.makedirs(screenshot_dir, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ビューポートサイズを指定してページを作成
        page = browser.new_page(viewport={"width": 1280, "height": 720})

        # フォームページへ移動
        print("[INFO] フォームページを開いています...")
        page.goto("https://httpbin.org/forms/post", wait_until="domcontentloaded")

        # 入力前のスクリーンショット
        if save_screenshots:
            page.screenshot(path=f"{screenshot_dir}/01_before_input.png", full_page=True)
            print(f"[INFO] スクリーンショット保存: {screenshot_dir}/01_before_input.png")

        # --- フォーム入力 ---

        # テキスト入力: Customer name
        print("[INFO] フォームに入力中...")
        page.fill('input[name="custname"]', "山田太郎")

        # ラジオボタン: Pizza Size（Medium を選択）
        page.check('input[name="size"][value="medium"]')

        # チェックボックス: Toppings（複数選択）
        page.check('input[name="topping"][value="cheese"]')
        page.check('input[name="topping"][value="mushroom"]')

        # テキストエリア: Delivery instructions
        page.fill('textarea[name="comments"]', "インターホンが壊れているので、到着したらお電話ください。")

        # 入力後のスクリーンショット
        if save_screenshots:
            page.screenshot(path=f"{screenshot_dir}/02_after_input.png", full_page=True)
            print(f"[INFO] スクリーンショット保存: {screenshot_dir}/02_after_input.png")

        # --- フォーム送信 ---
        print("[INFO] フォームを送信中...")

        # 送信ボタンをクリックしてレスポンスを待つ
        with page.expect_navigation():
            page.click('button[type="submit"]')

        # 送信後のスクリーンショット
        if save_screenshots:
            page.screenshot(path=f"{screenshot_dir}/03_after_submit.png", full_page=True)
            print(f"[INFO] スクリーンショット保存: {screenshot_dir}/03_after_submit.png")

        # 送信結果を取得（httpbin は送信データをそのまま返す）
        response_text = page.inner_text("body")
        print(f"\n[INFO] 送信結果:\n{response_text}")

        browser.close()

    return {"status": "success", "response": response_text}


if __name__ == "__main__":
    result = automate_form()
    print(f"\n--- 完了 ---")
    print(f"ステータス: {result['status']}")
