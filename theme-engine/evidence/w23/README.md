# W23 Evidence Index

本目錄只包含隔離環境與虛構帳號證據，沒有正式密碼庫資料或憑證值。

- `native/`：Vaultwarden 1.38.0 原生基線，登入／vault／CRUD／mobile／admin。
- `magical-girl-v2/`：Design System v2 實機，同上流程加 interaction receipt。
- `sample/`：高傳真 HTML 樣本桌面／手機截圖與互動驗收。
- `persistence-receipt.json`：重啟持久、v1↔v2 切換、原生 CSS 精確回退。
- `acceptance-receipt.json`：總驗收與限制。
- `canonical-verify.json`：canonical verifier 輸出。

關鍵結果：

- 33 tests passed（含 8 個 W23 contract tests）。
- 19/19 WCAG contrast checks passed。
- 實機 login/unlock/create/search/edit/reload/lock/unlock：PASS。
- 桌面 nav 248px、row約65.5px、Noto Serif CJK TC 標題：PASS。
- 手機 390×844 無水平溢出：PASS。
- 重啟後 CSS hash 不變：PASS。
- v1→v2→native→v2 切換：PASS。
- 回退後 CSS SHA-256 與原生基線完全一致：PASS。
- 正式站未部署，仍為 `magical-girl 1.1.0`。

UNVERIFIED：實體 iPhone Safari、官方 desktop/mobile client。
