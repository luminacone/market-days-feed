# Market Days Feed (`市場倒數` 自動訂閱源)

本倉庫提供 **「市場倒數 · Market Days」** Android App 使用的美股／台股總經行事曆與重大突發事件 JSON 訂閱源。

- **Raw JSON URL**：`https://raw.githubusercontent.com/luminacone/market-days-feed/main/feed.json`
- **更新機制**：由 Antigravity 每週一台灣時間 08:00 自動上網核實最新美股／台股總經日程與過去一週重大突發事件，並自動推送更新至 `feed.json`。
- **App 同步規則**：App 每次啟動或按下「同步」時自動拉取最新 `feed.json`，並以事件 `id` 智慧合併，**不會覆蓋使用者自己新增的事件與筆記**。
