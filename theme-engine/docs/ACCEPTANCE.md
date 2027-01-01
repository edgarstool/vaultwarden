# ACCEPTANCE — EDGAR Vault Theme Engine v1.0（W21）

驗收時間：`2027-01-02 Asia/Taipei`。整體狀態：**`PASS_ISOLATED_FORMAL_DEPLOYMENT_DEPLOYED_PASS`**——隔離環境、暗色柔和樣本與正式部署均已通過；正式站為 `magical-girl 1.1.0`。

## 憑證文件（Evidence）

- [evidence/acceptance-receipt.json](../evidence/acceptance-receipt.json) — 主驗收憑證（環境、自動測試、瀏覽器驗收、持久性、rollback、限制、正式部署狀態）
- [evidence/production-deployment-receipt.json](../evidence/production-deployment-receipt.json) — 正式部署 receipt（前後 hash、重啟、cache purge、rollback、session impact）
- [evidence/qa-receipt.json](../evidence/qa-receipt.json) — 瀏覽器 QA 憑證（checks、screenshots、harness_limitations）
- 截圖（位於 `evidence/`）：
  - `native-login-desktop.png`、`native-vault-mobile.png`（native 基線 A/B 對照）
  - `magical-girl-login-desktop.png`、`magical-girl-login-mobile.png`、`magical-girl-login-dark.png`
  - `magical-girl-vault-desktop.png`、`magical-girl-vault-after-crud-desktop.png`、`magical-girl-vault-mobile.png`
  - `magical-girl-admin-desktop.png`
  - `star-neon-login-desktop.png`、`winter-tale-login-desktop.png`、`forest-sprite-login-desktop.png`

## 結果總覽

### PASS

| 項目 | 憑證 |
| --- | --- |
| 單元測試：25 passed、0 failed | `acceptance-receipt.json` → `automated_tests`（命令：`PYTHONPATH=theme-engine python3 -m unittest discover -s theme-engine/tests -v`） |
| Async review 修正：rollback 在正常／無 state 時皆移除 fresh target、activate 對 OSError／KeyboardInterrupt 完整還原含 prior active state、verify 拒絕 tampered theme path 並在 manifest OSError 時 fail-closed | `acceptance-receipt.json` → `review_fixes`；對應 `test_engine.py` 回歸測試 |
| 隔離環境實瀏覽器：login／unlock、create、search、edit、reload 後 persistence、mobile、lock／unlock、theme marker | `acceptance-receipt.json` → `browser_acceptance`；`qa-receipt.json` → `checks`（皆為 true） |
| Container 重新啟動持久性 | `acceptance-receipt.json` → `persistence`：`container_restart: PASS`；重啟後 `verify` 的 version／css／admin 皆為 true；CSS SHA-256 `836dc8ff8fcdacc77839eb2a688f9713ae874ad1b0a8373f0bb559f0a402413a`（459402 bytes） |
| 四套主題切換 | `acceptance-receipt.json` → `theme_switch_acceptance`：magical-girl／star-neon／winter-tale／forest-sprite 的 version／css／admin 皆為 true |
| `deactivate` 精確還原 native baseline | `acceptance-receipt.json` → `rollback`：還原後 CSS SHA-256 `6d678491cb94cc4c1c42e8c9e21feb428ff95bf243c984a29e168a186fb90e00` 與 baseline **完全一致**（`exact_match: true`） |

### PARTIAL

| 項目 | 現狀 | 限制 |
| --- | --- | --- |
| 行動裝置版面 | 無 theme 造成的 horizontal overflow；mobile filter drawer 與 native Vaultwarden A/B 截圖一致 | 僅使用 Chromium `390x844` viewport，**沒有實體裝置驗證** |
| HTTPS／即時通知 | HTTPS 隔離環境可運作 | 本地測試 TLS reverse proxy **不代理 WebSocket**；SignalR 通知的 console error 已從瀏覽器憑證排除，並記錄於 `qa-receipt.json` 的 `harness_limitations` |
| Admin theming | `magical-girl-admin-desktop.png` 顯示 admin 主題生效 | 採用完整 `admin/base.hbs` 覆蓋（full override），pin 在 `1.38.0`，耦合度高於 Web Vault SCSS entrypoint |

### DEPLOYED / PASS

| 項目 | 目前狀態 | 證據 |
| --- | --- | --- |
| 正式部署（production `e2-01`） | `magical-girl 1.1.0` 已套用；container healthy；公開 CSS／Admin marker 正確；Cloudflare cache 已刷新 | `evidence/production-deployment-receipt.json`；正式登入與 Admin 登入截圖 |

### UNVERIFIED

- **實體 iPhone**（physical iPhone）——行動憑證僅來自 Chromium `390x844` viewport
- 經過測試 proxy 的 **WebSocket／SignalR** 端對端行為
- 任何 `1.38.0`／`2026.11.5` 以外的 Vaultwarden／Web Vault 版本（見 [COMPATIBILITY.md](COMPATIBILITY.md)）

## W22 A／B／D 整合驗收

- A：PASS，29 列相容性 matrix 與來源保留於 `docs/upstream/w22-a/`。
- B：PASS，四套 W22 tokens／assets 已接入四個主題包，並通過 contract/render 與隔離站切換驗收。
- D：PASS，`watch.py` 接入後 `py_compile` 與 dry-run exit 0，digest 18,317 bytes。
- C：BLOCKED／REFERENCE_ONLY，未計入 PASS。

完整來源 hash 與整合方式見 [W22-INTEGRATION.md](W22-INTEGRATION.md)。

## 限制聲明（Limitations）

以上 PARTIAL／BLOCKED／UNVERIFIED 項目均直接引用自 `evidence/acceptance-receipt.json` 的 `limitations` 與 `formal_deployment` 欄位，及 `evidence/qa-receipt.json` 的 `harness_limitations`；本文件不對這些項目做出超出憑證範圍的聲明。
