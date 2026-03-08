# Playwright + Python ブラウザ自動化サンプル集
# Playwright + Python Browser Automation Examples

Playwright と Python を使ったブラウザ自動化のサンプルコード集です。
実務で使えるパターンを中心に、すぐに動かせるコードを揃えています。

A collection of practical browser automation examples using Playwright and Python.
Each example is fully functional and demonstrates real-world automation patterns.

## サンプル一覧 / Examples

| ファイル / File | 説明 / Description |
|---|---|
| `examples/web_scraper.py` | Webスクレイピング — テーブルデータ抽出 + CSV出力 + ページネーション対応 |
| `examples/form_automation.py` | フォーム自動入力 — 入力・送信・スクリーンショット保存 |
| `examples/screenshot_monitor.py` | スクリーンショット監視 — 定期撮影 + 変更検出（ハッシュ比較） |
| `examples/login_and_extract.py` | ログイン認証パターン — storage_state の保存・再利用 |

## セットアップ / Setup

```bash
# リポジトリをクローン / Clone the repository
git clone https://github.com/nao-works/playwright-automation-examples.git
cd playwright-automation-examples

# 依存パッケージのインストール / Install dependencies
pip install -r requirements.txt

# Playwright ブラウザのインストール / Install Playwright browsers
playwright install chromium
```

## 使い方 / Usage

各サンプルは単独で実行できます。

```bash
# Webスクレイピング
python examples/web_scraper.py

# フォーム自動入力
python examples/form_automation.py

# スクリーンショット監視
python examples/screenshot_monitor.py --url https://example.com --interval 60

# ログイン認証パターン（テンプレート）
python examples/login_and_extract.py
```

## 動作環境 / Requirements

- Python 3.9+
- Playwright (`pip install playwright`)
- Pillow (`pip install Pillow`) — スクリーンショット比較用

## ブラウザ自動化のご依頼について / Hire Me

ブラウザ操作の自動化、Webスクレイピング、定期データ取得などの開発を承っています。

- **ココナラ**: [nao_works で検索](https://coconala.com/)
- **ランサーズ**: [nao_works で検索](https://www.lancers.jp/)

お気軽にご相談ください。要件に合わせてカスタマイズいたします。

---

**colife** — 暮らしと仕事をテクノロジーでつなぐ

## License

MIT
