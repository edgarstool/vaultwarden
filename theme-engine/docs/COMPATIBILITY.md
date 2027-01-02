# COMPATIBILITY — EDGAR Vault Theme Engine v1.0

本文列出已測試與未測試的版本，**不對未來版本做出任何相容性承諾**。

## 已測試（Tested）

| 元件 | 版本 | 說明 |
| --- | --- | --- |
| Vaultwarden | `1.38.0` | 隔離環境實測；`magical-girl` 1.0.0 的 `compatibility.vaultwarden` pin 為 `=1.38.0` |
| Web Vault | `2026.11.5` | 隔離環境實測；`compatibility.web_vault` pin 為 `=2026.11.5` |
| Python | `3.14` | Engine 為 stdlib-only，僅使用標準函式庫 |

驗收當時的隔離環境：container `vw-theme-test`、compose 位於 `/home/edgar/vaultwarden-theme-test/compose.yaml`、data 位於 `/home/edgar/vaultwarden-theme-test/data`。

## 未測試（Untested）

- 任何其他 Vaultwarden 版本（例如 `1.33.x`、`1.39+`、`2.x`）
- 任何其他 Web Vault 版本
- 正式環境 `e2-01` 上的實際部署（見 [RUNBOOK.md](RUNBOOK.md) 第 7 節；目前 BLOCKED）
- 實體 iPhone（行動裝置憑證僅來自 Chromium `390x844` viewport）
- 經過測試 proxy 的 WebSocket／SignalR 行為（本地 TLS proxy 不代理 WebSocket）

## 相容性欄位語意

- `compatibility.vaultwarden`：`activate` 時強制執行——engine 會 `GET /api/version` 並以 `semver.satisfies` 檢查，不符則拋出 `VersionIncompatible`，且不會動到任何檔案
- `compatibility.web_vault`：**資訊性欄位**，engine v1.0 不強制執行

## 已知耦合風險

- **Admin theming 採用完整的 `admin/base.hbs` 覆蓋**（full override），pin 在 Vaultwarden `1.38.0`，耦合度高於 Web Vault SCSS entrypoint；上游 admin template 一旦變動，便需要人工同步 patch
- Web Vault SCSS entrypoint 使用語意選擇器（semantic selectors），但仍可能受上游 DOM／class 變動影響

## 未來版本政策

本文件**不承諾**對任何未來 Vaultwarden／Web Vault 版本的相容性。每次上游版本變更都必須重新執行隔離環境驗收（單元測試 + 實瀏覽器驗收 + 重啟持久性 + 基線還原比對），通過後才能更新 `compatibility` pin。upstream 相容性研究由 **W22** 負責（見 [R3-ROADMAP.md](R3-ROADMAP.md)）。

## W22-A 已整合結論

完整報告與 29 列 matrix 保留於 [upstream/w22-a/report.md](upstream/w22-a/report.md) 與 [upstream/w22-a/matrix.csv](upstream/w22-a/matrix.csv)。

- 1.38.0 原生 SCSS 編譯器為 `sasso-core 0.22.3`；1.37.5 為 `grass_compiler 0.13.4`。兩版都有相同 SCSS 入口，但 compiler 行為可能不同，未實測的版本不得宣稱相容。
- 1.38.0 捆載 Web Vault `2026.11.5`；1.37.5 捆載 `2026.10.1`。
- 1.38.0 是 client `2026.12.0+` 的必要 server；V2 帳號無法由 `<2026.10.1` client 登入（desktop 需 ≥ `2026.10.2`）。
- V2 encryption 升級為單向；1.38.0 DB migration 無官方 downgrade，rollback 必須依升級前 DB backup，且不得已有 V2 帳號。
- 1.38.0 修復兩個 Medium advisory；不建議長期回退到 1.37.5。
- CSP 保留 connector HTML 例外與 official injection knobs；主題只使用 data URI／system font，不額外放寬 CSP。

## W23-A / Design System v2 已整合結論

- `magical-girl-v2 2.0.0` 已 pin 並實測於 Vaultwarden `1.38.0`／Web Vault `2026.11.5`。
- 本版 Web Vault 的密碼庫列元件是原生 `tr[appvaultcipherrow]`，不是 `bit-item`；theme 已依實際 DOM 重構列高、字級、icon tile 與 hover。
- 側欄外殼由 inline `grid-template-columns` 與 nav inline width 控制；v2 只覆寫 expanded state，實測 collapse 248px→65px→248px 正常。
- 完整 upstream semantic map（background、foreground、border、brand、status、illustration）已重新對齊，避免只改 marker 卻殘留原生藍白介面。
- 登入使用原創月狐 WebP（153KB）內聯；CSS 約 235KB，無外部 script／font／image request。
- 重啟持久、v1↔v2 切換、native CSS 精確回退皆 PASS；回退 SHA-256 與 baseline 完全一致。
- 實體 iPhone Safari 與官方 client 仍未測，標記 UNVERIFIED。
