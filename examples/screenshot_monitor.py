"""
スクリーンショット監視サンプル — 定期的にWebページを撮影して変更を検出

機能:
- 指定 URL のスクリーンショットを定期撮影
- 前回のスクリーンショットとハッシュ比較で変更検出
- 変更があればログ出力 + 差分スクリーンショットを保存

使い方:
    # 60秒間隔で監視（デフォルト: https://example.com）
    python examples/screenshot_monitor.py

    # URL と間隔を指定
    python examples/screenshot_monitor.py --url https://example.com --interval 60

    # 1回だけ撮影（テスト用）
    python examples/screenshot_monitor.py --once
"""

import argparse
import hashlib
import os
import time
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright


def take_screenshot(url: str, output_dir: str = "screenshots") -> tuple[str, str]:
    """
    指定 URL のスクリーンショットを撮影する。

    Args:
        url: 撮影対象の URL
        output_dir: 保存先ディレクトリ

    Returns:
        (ファイルパス, 画像のハッシュ値) のタプル
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(output_dir, f"monitor_{timestamp}.png")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 720})

        page.goto(url, wait_until="networkidle", timeout=30000)

        # ページ全体のスクリーンショットを撮影
        page.screenshot(path=filepath, full_page=True)
        browser.close()

    # 画像のハッシュ値を計算（変更検出用）
    image_hash = _calculate_hash(filepath)

    return filepath, image_hash


def _calculate_hash(filepath: str) -> str:
    """ファイルの SHA-256 ハッシュを計算する。"""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def monitor_page(
    url: str,
    interval: int = 60,
    output_dir: str = "screenshots",
    run_once: bool = False,
) -> None:
    """
    Web ページを定期的に監視して変更を検出する。

    Args:
        url: 監視対象の URL
        interval: 撮影間隔（秒）
        output_dir: スクリーンショット保存先
        run_once: True の場合、1回だけ撮影して終了
    """
    # 前回のハッシュを保存するファイル
    hash_file = os.path.join(output_dir, ".last_hash")
    previous_hash = None

    # 前回のハッシュがあれば読み込む
    if os.path.exists(hash_file):
        with open(hash_file, "r") as f:
            previous_hash = f.read().strip()
        print(f"[INFO] 前回のハッシュを読み込みました: {previous_hash[:16]}...")

    print(f"[INFO] 監視開始: {url}")
    print(f"[INFO] 撮影間隔: {interval}秒")
    print(f"[INFO] 保存先: {output_dir}/")
    print()

    iteration = 0
    try:
        while True:
            iteration += 1
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] 撮影 #{iteration}...")

            try:
                filepath, current_hash = take_screenshot(url, output_dir)
                print(f"  保存: {filepath}")
                print(f"  ハッシュ: {current_hash[:16]}...")

                if previous_hash is None:
                    print("  状態: 初回撮影（ベースライン）")
                elif current_hash != previous_hash:
                    print("  *** 変更を検出しました！ ***")
                    # 変更があったスクリーンショットには別名でコピーを保存
                    change_path = filepath.replace(".png", "_CHANGED.png")
                    Path(filepath).rename(change_path)
                    print(f"  変更ファイル: {change_path}")
                else:
                    print("  状態: 変更なし")
                    # 変更がなければスクリーンショットを削除（ディスク節約）
                    os.remove(filepath)

                # ハッシュを保存
                previous_hash = current_hash
                with open(hash_file, "w") as f:
                    f.write(current_hash)

            except Exception as e:
                print(f"  エラー: {e}")

            if run_once:
                print("\n[INFO] 1回撮影モード: 完了")
                break

            print(f"  次回撮影: {interval}秒後\n")
            time.sleep(interval)

    except KeyboardInterrupt:
        print(f"\n[INFO] 監視を停止しました（合計 {iteration} 回撮影）")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Web ページのスクリーンショット監視ツール"
    )
    parser.add_argument(
        "--url",
        default="https://example.com",
        help="監視対象の URL（デフォルト: https://example.com）",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="撮影間隔（秒、デフォルト: 60）",
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="1回だけ撮影して終了",
    )
    args = parser.parse_args()

    monitor_page(url=args.url, interval=args.interval, run_once=args.once)
