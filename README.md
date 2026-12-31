# Market Days Feed (`市場倒數` 自動訂閱源)

本倉庫提供 **「市場倒數 · Market Days」** Android App 使用的美股／台股總經行事曆與重大突發事件 JSON 訂閱源。

- **Raw JSON URL**：`https://raw.githubusercontent.com/luminacone/market-days-feed/main/feed.json`

## 自動更新方式（三種都支援，任選或混用）

### 1. GitHub Actions 每週一 08:00 全自動更新（免費、完全免開電腦）
倉庫已內建 `.github/workflows/weekly-update.yml` 與 `scripts/update_feed.py`：
1. 前往本倉庫 **Settings → Secrets and variables → Actions → New repository secret**
2. 新增名稱 `GEMINI_API_KEY`，填入你的 Gemini API Key
3. 之後每週一台灣時間 08:00（UTC 00:00）GitHub 會自動呼叫 `gemini-helium` + Google Search 核實最新美股／台股總經日程與突發事件，自動 commit 更新 `feed.json`！也可隨時在 **Actions** 分頁手動按 **Run workflow** 立即更新。

### 2. Antigravity 對話 / `/schedule` 排程更新
隨時在 Antigravity 對話裡輸入「幫我更新 `market-days-feed`」或使用 `/schedule` 設定每週一 08:00 排程，即可由 Antigravity 聯網核實最新總經行程並直接推送更新到 `feed.json`。

### 3. App 內直連 Gemini API 即時掃描
在手機 App 的 **「AI同步」** 分頁填入 Gemini API Key，盤中遇到突發事件時一鍵即時掃描或查單一事件關鍵字加入清單。
