# R3 ROADMAP — EDGAR Vault Theme Engine

本文列出 R3 階段的候補方向。**所有項目僅為候補清單，不包含任何部署行為。**

## 閘控條件（Gating）

- R3 使用**獨立的 lab branch**（independent lab branch），與主線與正式環境隔離
- R3 任何工作都**閘控於 R1／R2 驗收**（gated on R1/R2 acceptance）：R1／R2 的驗收必須先完成並通過，R3 才能在此基礎上展開
- R3 的產出同樣必須經過隔離環境驗收（單元測試、實瀏覽器驗收、container 重啟持久性、基線還原比對）才算完成

## 候補清單（Candidates — 不部署）

### Reuse（重用）

- 重用 `magical-girl` 的 `tokens.json` 調色盤與 `assets/`（Hermes Pets PNG、engine-authored SVG mark）作為後續主題的起點
- 重用 engine 的 baseline／attempt backup 語意與 `state.json` schema 作為 R3 實驗的基礎
- 重用現有隔離環境（`/home/edgar/vaultwarden-theme-test`）與憑證格式（`qa-receipt.json`／`acceptance-receipt.json`）

### Patch（修補）

- 評估以 minimal patch 取代 admin theming 的完整 `admin/base.hbs` 覆蓋，降低與上游 `1.38.0` 的耦合（見 [COMPATIBILITY.md](COMPATIBILITY.md)）
- 針對 [ACCEPTANCE.md](ACCEPTANCE.md) 的 PARTIAL／UNVERIFIED 項目補強驗證流程（例如實體 iPhone、WebSocket／SignalR）
- 補上 [COMPATIBILITY.md](COMPATIBILITY.md) 所列 untested versions 的隔離測試

### Build（新建）

- 新的 entrypoint 類型（例如額外的 SCSS partials）
- **Automated QA harness**（瀏覽器驗收自動化）
- **Release monitoring**（發布監控）
- 實體裝置（physical iPhone）驗證流程

## W22 負責範圍（Ownership）

以下項目由 **W22** 負責；A／B／D 已交付並接入本 repo，C 仍 BLOCKED／僅參考：

1. **Upstream compatibility research**：已整合至 `docs/upstream/w22-a/` 與 `docs/COMPATIBILITY.md`。
2. **Four theme tokens/assets**：已整合至 `design-system/w22-b/` 與四個主題包。
3. **Automated QA harness**：C 部分交付保留，但 setup／額度阻塞，未視為 PASS。
4. **Release monitoring**：已整合至 `tools/upstream-watch/`；正式 cron 尚未註冊。

## 退出條件（Exit Criteria）

- R1／R2 驗收完成並通過
- R3 候補項目在獨立 lab branch 上完成隔離驗收
- 正式部署仍須遵守 [RUNBOOK.md](RUNBOOK.md) 第 7 節的 preflight（non-disruptive reload 或核准的維護時段）；R3 本身不包含任何正式部署
