# W22-A｜Vaultwarden 上游相容性研究報告

- **研究時間**：2027-01-01（UTC）
- **目標正式版**：Vaultwarden 1.38.0（tag commit `d9c15a57f626348db121e48341e2a4c6b56b5547`，2026-12-20 發佈）
- **對照組**：**1.38.0 即為執行當下的最新穩定版**（GitHub API `/releases/latest` 於 2027-01-01T21:02Z 回傳 `1.38.0`），因此對照組與目標重合；本報告另以**前一個穩定版 1.37.5**（2026-11-01）作為 rollback／差異對照基準，並檢視 main 分支（領先 1.38.0 約 21 commits，皆為修復，無新 tag）作為前瞻風險。
- **驗證方式**：clone 官方 repo（tag 1.38.0 與 1.37.5 各一份）、讀取官方 release notes、官方 wiki、bw_web_builds 官方 release、GitHub API。未接觸任何正式 Vaultwarden 實例、憑證或密碼庫。
- **標記約定**：🟢 已驗證（有官方 source／commit／行號）｜🟡 推測（依官方文件合理推導，未逐項實測）｜🔴 未知／無法取得。

---

## 1. 版本相容矩陣（人讀摘要；機器版見 `matrix.csv`）

| # | 項目 | Vaultwarden 1.38.0（目標） | Vaultwarden 1.37.5（rollback 基準） | 最新穩定版（執行當下） | 狀態 |
|---|------|---------------------------|------------------------------------|------------------------|------|
| 1 | 版本地位 | 最新穩定版（2026-12-20） | 前一穩定版（2026-11-01） | = 1.38.0 | 🟢 已驗證 |
| 2 | 原生 SCSS 入口 | **存在**：`GET /css/vaultwarden.css` 路由，由 Rust 內建模組 `sasso-core 0.22.3` 編譯 | 存在，但編譯器為 `grass_compiler 0.13.4` | = 1.38.0 | 🟢 已驗證 |
| 3 | SCSS 模板檔 | `scss/vaultwarden.scss.hbs`（內建 fallback）＋ `scss/user.vaultwarden.scss.hbs`（使用者覆寫入口） | 同 | 同 | 🟢 已驗證 |
| 4 | Web Vault（bundled） | v2026.11.5，Docker 以 digest `sha256:a13b023…bd7` 固定 | v2026.10.1 | = 1.38.0 | 🟢 已驗證 |
| 5 | Web Vault 上游建置 | dani-garcia/bw_web_builds v2026.11.5（2026-12-19，patched Bitwarden clients web app） | v2026.10.1 | = 1.38.0 | 🟢 已驗證 |
| 6 | CSP 預設值 | 嚴格 CSP（`default-src 'none'` 等），兩個可配置注入點 `ALLOWED_IFRAME_ANCESTORS`、`ALLOWED_CONNECT_SRC` | 同機制（程式碼位置不同） | = 1.38.0 | 🟢 已驗證 |
| 7 | CSP 已知缺陷 | 圖片 CSP 少一個引號（main 已修 #8145，**1.38.0 未含**） | 無此項目差異紀錄 | 1.38.0 之後的 main 已修 | 🟢 已驗證 |
| 8 | API／官方 client 相容 | 需 1.38.0 才能支援 client 2026.12.0+；V2 加密帳號無法用 < 2026.10.1 的 client 登入（desktop 需 ≥ 2026.10.2） | 支援 client 至 2026.10.1 捆綁版；2026.7.1+ 需 1.37.5 開關 2FA、2026.9.0+ 緊急存取接管 | = 1.38.0 | 🟢 已驗證（出自 release notes） |
| 9 | 加密演算法 | 支援並預設 V2 encryption（新帳號）；帳號升級 V2 為**單向** | 僅 V1 | = 1.38.0 | 🟢 已驗證 |
| 10 | 資料庫遷移 | 新增 11 個遷移/後端（含 `user_crypto_v2`、`organization_key_id`、`webauthn_credentials` 等） | 為遷移起點 | = 1.38.0 | 🟢 已驗證 |
| 11 | CockroachDB | `migrations/cockroachdb` **目錄被移除** | 存在（僅 1 個遷移檔） | 移除 | 🟢 已驗證（目錄差異） |
| 12 | 支援 DB 引擎 | sqlite / mysql / mariadb / postgres（`DATABASE_URL`） | 同 | 同 | 🟢 已驗證 |
| 13 | 安全修正 | 修復 GHSA-mjm7-vhfm-hjp7（Medium 6.8）與 GHSA-9f85-5g8x-mrr8（Medium 5.7），advisory 目前 private（存取回 404） | 含此二漏洞 | = 1.38.0 | 🟢 已驗證（advisory 404 已實測） |
| 14 | 新功能 | V2 加密、Passkey 登入（web＋Chromium 系擴充）、My Items、Send controls／email 驗證、SSO trusted device encryption、實驗性 Custom Roles | 無 | = 1.38.0 | 🟢 已驗證 |

## 2. 原生 SCSS 入口判定（結論：**存在**）

**判定：1.38.0 具備原生 SCSS 入口，且為純 Rust in-process 編譯，執行期不需要 Node／外部 `sass` 二進位檔。**

證據鏈（詳見 `sources.md`）：
1. 路由：`src/api/web.rs:82` — `#[get("/css/vaultwarden.css")] fn vaultwarden_css()`，註冊於 `web.rs:41`。
2. 模板註冊：`src/config.rs:1965-1966` — `reg!(@withfallback "scss/vaultwarden.scss")`、`reg!("scss/user.vaultwarden.scss")`，支援以 `TEMPLATES_FOLDER` 下的同名 `.hbs` 覆寫。
3. 編譯：`src/api/web.rs:110-134` — 先 render `scss/vaultwarden.scss` 模板，再以 `sasso_core::compile()`（`Cargo.toml:260`，`sasso-core = "0.22.3"`，Cargo 註解「Loading a dynamic CSS Stylesheet」）壓縮輸出 CSS；失敗時退回不含 user stylesheet 的 fallback 模板。
4. 快取：以 CSS 內容 SHA-256 作 ETag（`web.rs:136-147`），`reload_templates=true` 時每次重編。
5. **1.38.0 的變化**：SCSS 入口**不是** 1.38.0 新增——1.37.5 已有完全相同的路由與模板（`1.37.5/src/api/web.rs:82`），差異僅在編譯器由 `grass_compiler 0.13.4`（1.37.5 `Cargo.toml:257`）換為 `sasso-core 0.22.3`。兩者皆為 Rust 原生 Sass 編譯器，行為風險低但屬行為可觀察的變更（🟡 推測：對既有 `user.vaultwarden.scss` 覆寫語法相容，未實測差異）。

## 3. Web Vault 建置方式

- **官方捆綁路徑（建議）**：Docker image `docker.io/vaultwarden/server`（alpine/debian 兩種 Dockerfile）皆以 `FROM docker.io/vaultwarden/web-vault@sha256:a13b0237bd87c1bc141f4e6e13d9edd9cd228dc055fb3ffc6fd2bfaad15ebbd7`（= `v2026.11.5`）取用 web vault，複製到容器 `/web-vault`（`Dockerfile.debian:30,200`）。此 image 由官方 **dani-garcia/bw_web_builds** repo 建置：對 Bitwarden clients web app（`bitwarden/clients`，GPL 授權部分）套用 Vaultwarden 相容性 patch（branding、server URL 等），以 CI 產出 release asset。
- **對應 release**：bw_web_builds `v2026.11.5`（2026-12-19，BlackDex 發佈），asset `bw_web_v2026.11.5.tar.gz`，官方公佈 sha256 `fe02e89015cc97632db06f9f785c189dc421f021f4cbfc9749ef0162ca52c99d`。🟡 推測：其內容對應 `bitwarden/clients` 的 `v2026.11.5` branch（bw_web_builds PR #258 標題即為「update to v2026.11.5 branch」）。
- **自行建置**：官方 README 提供 `make full`（node＋npm）或 `make container-extract`（Docker/Podman），產出 tar.gz 後以 `WEB_VAULT_FOLDER` 指定（`.env.template:45`）；非 Docker 部署亦可直接下載 release tar.gz 解壓使用。web vault 可用 `WEB_VAULT_ENABLED=false` 整個停用（`.env.template:46`）。
- **Playwright 測試環境**可用 `PW_VW_REPO_URL`／`PW_VW_COMMIT_HASH` 指定其他 `vw_web_builds` commit（`playwright/test.env:74-76`）。

## 4. CSP 注意事項

全部出自 `src/util.rs:70-132`（Fairing 層對所有回應附加），細節：

1. **`*-connector.html` 不送 CSP 與 X-Frame-Options**（`util.rs:73-75`）：WebAuthn／Duo 彈窗需要，與上游 Bitwarden 行為一致。反向代理層**不要**自行加 CSP 蓋掉此特例。
2. **圖片回應有獨立更嚴格 CSP**（`util.rs:80-82`）：`default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'`，防止 SVG 內嵌 script。已知缺陷：`object-src 'none` 少結尾引號，main 已於 #8145 修復（**1.38.0 未含**，屬字串瑕疵，瀏覽器解析行為依實作，風險低）。🟢 已驗證存在於 1.38.0 原始碼。
3. **一般頁面 CSP**（`util.rs:95-127`）：`default-src 'none'`、`script-src 'self' 'wasm-unsafe-eval'`、`style-src 'self' 'unsafe-inline'`、Duo frame 來源、`frame-ancestors` 僅允許本站＋三個官方商店擴充 ID。
4. **兩個可配置注入點**（反向代理之外的官方放行管道）：
   - `ALLOWED_IFRAME_ANCESTORS`（`src/config.rs:847`；`.env.template` 「Allows other domains to embed the web vault into an iframe」註解處）。
   - `ALLOWED_CONNECT_SRC`（`src/config.rs:850`）。
   - 圖示服務 CSP 由 `ICON_SERVICE` 自動生成（`src/config.rs:1533-1544`；Google 服務會額外加 `https://*.gstatic.com/favicon`）。
5. **升級注意**：1.38.0 之後的 main 對 CSP／框架修了多項（#8145 圖片 CSP 引號、#8136 healthcheck IPv6 等），若部署對 CSP 嚴格度敏感，追蹤下一版。🟢 已驗證為 main commit。

## 5. API 與官方 client 相容性

- 官方 wiki 首頁明示：「compatible with the official Bitwarden clients」，支援個人/組織 vault、Send、Emergency Access、SSO、event logs、行動 push、WebSocket live sync 等。🟢
- **版本門檻（release notes 官方原文）**：
  - 「This update is required for clients 2026.12.0+」——client 2026.12.0+ 需要 server 1.38.0。🟢
  - 「Accounts created with 1.38.0 and accounts upgraded to V2 encryption can't be used with clients older than 2026.10.1.」🟢；feature flag 註解進一步指明 desktop 需 ≥ 2026.10.2（`.env.template` `pm-27278-v2-password-registration` 條目）。🟢
- **1.38.0 新增的 API 面**：V2 註冊（#7765）與金鑰輪替（#7766）、passkey 登入（#7968）、Send email 驗證（#7363）、Send controls policy（policy 21，#7519）、Autotype GA policy（policy 23，#7994）、多項與 Bitwarden 對齊的回應/狀態碼（#7970、#8001、#8066、#8075）、shared folder cipher 路由（#8025）、device `lastActivityDate`（#8030）。🟢
- **官方 client feature flags**：`EXPERIMENTAL_CLIENT_FEATURE_FLAGS`（`.env.template:445`）控制約 20 項 client 端 flag，每項皆註明適用 client 版本區間；其中 V2 註冊 flag（`pm-27278-v2-password-registration`、`enable-account-encryption-v2-jit-password-registration`）**不可逆**。🟢
- **SDK 相容**：PR #7953 讓 Bitwarden SDK 的 live end-to-end tests 直接對 Vaultwarden 執行——上游以官方 SDK 測試 API 相容性。🟢
- 🟡 推測：實際用 2026.12.x 官方 client 對 1.38.0 的登入/同步/附件等主流程未在本次（禁觸正式環境的前提下）做端對端實測；以 release notes 與 SDK 測試 PR 為準。
- 🔴 未知：web vault 捆綁的 `bitwarden/clients` 精確 commit hash（bw_web_builds 未在 release 頁揭露，需入 repo 查 patch 才能定位）。

## 6. 升級風險（1.37.5 → 1.38.0）

1. **不可逆項（最高風險）**：
   - V2 encryption：新帳號預設 V2；既有帳號一經 client 升級即為 V2，**無法降級回 V1**（flag 註解原文「a v2 account stays v2」）。升級後 rollback 到 1.37.5 會使 V2 帳號無法登入。🟢
   - `ENFORCE_SINGLE_ORG_WITH_RESET_PW_POLICY` 預設由 `false`（1.37.5 `.env.template:509`）改為 `true`（1.38.0 `.env.template:550`），對齊 Bitwarden；依賴舊行為需顯式設 `false`。🟢
2. **資料庫遷移**：新增 11 個/後端遷移（`2026-10-08` 至 `2026-12-08`），含欄位型別變更（`cipher_data_longtext`、`mysql_column_types`）。Diesel 遷移無官方 downgrade script（🟡 推測，依遷移目錄慣例），rollback 需靠升級前的 DB 備份還原。🟢（遷移清單已驗證）
3. **CockroachDB 移除**：`migrations/cockroachdb` 目錄於 1.38.0 移除；兩版本原始碼皆無 CockroachDB 連線程式碼引用（grep 無命中），實際支援的引擎始終是 `DATABASE_URL` 的 sqlite/mysql/mariadb/postgres。若有人只拿該目錄檔案自用，需另存。🟢（目錄差異＋grep 已驗證；官方未在 release notes 明列此變更，動機🔴 未知）
4. **功能行為變更**：My Items 需已開「Enforce organization data ownership」的組織**關閉再重開**政策才會建立集合（release notes 明載）。🟢
5. **編譯器更換**：SCSS 編譯 grass→sasso-core（見 §2），自訂 user SCSS 若用到兩者語法支援差異處可能輸出不同。🟡 推測。
6. **尚未進 1.38.0 的 main 修復**（升級後可留意 1.38.1/1.39.0）：SQLite `BEGIN IMMEDIATE`（#8143）、IPv6 以 /64 計算 rate limit（#8156）、受密碼保護 Send 建立時強制密碼（#8144）、image CSP 引號（#8145）等。🟢

## 7. Rollback 建議

前提：任何升級前先備份（① DB 完整備份 ② attachments/Sends 檔案目錄 ③ `data/` 下 RSA key 與 config ④ 所用 web vault 版本編號）。

1. **二進位層 rollback**：直接換回 1.37.5 binary/image 即可，**前提是升級後沒有任何帳號升級到 V2 encryption、且 DB 已還原至升級前備份**（Diesel 遷移無官方 downgrade）。🟢（機制）/🟡（操作面）
2. **web vault rollback**：1.37.5 捆綁 web vault v2026.10.1（1.37.5 release notes）；非 Docker 部署以 `WEB_VAULT_FOLDER` 指回對應 `bw_web_v2026.10.1.tar.gz`。🟢
3. **client 面約束**：rollback 後必須同時把 client 釘在 2026.10.1～2026.11.x 之間：2026.12.0+ 需要 1.38.0，< 2026.10.1 無法登入 V2 帳號（若已發生 V2 升級則不可 rollback）。🟢
4. **建議順序**：升級前記錄「當下是否有 V2 帳號」（admin 頁面/DB 查 user crypto 欄位）→ 升級 → 觀察期 → 若需回退，先還原 DB 備份再換 binary＋web vault。🟡 推測（程序面）。

## 8. 安全性

- 1.38.0 修復兩個 Medium advisory：admin panel role changes（GHSA-mjm7-vhfm-hjp7，6.8）與 account recovery enrollment（GHSA-9f85-5g8x-mrr8，5.7）。兩者目前 private（實測 advisory 頁面 404），CVE 未指派。🟢
- 因此 1.37.5 及更早版本帶有此二漏洞，若部署面向網際網路，rollback 決策需將此列入（寧可保持 1.38.0 並修 rollback 前置條件，也不建議長期回退到含漏洞版本）。🟢（存在性）/🟡（風險評級為官方標示）

## 9. 已驗證／推測／未知總覽

- **已驗證**：版本地位、SCSS 入口與編譯器、web vault 版本與 digest、CSP 程式碼與注入點、client 版本門檻、新遷移清單、預設值翻轉、advisory 存在性與 private 狀態、main 領先 commits。
- **推測**：user SCSS 在 sasso-core 下的完全相容性、web vault 對應的 `bitwarden/clients` branch 精確內容、rollback 操作細節（基於官方機制推導）、Diesel 無 downgrade script。
- **未知**：GHSA advisory 細節（private）、web vault 捆綁的 clients 精確 commit、CockroachDB 目錄移除的官方動機（未見於 release notes）、真實 client 端對端相容性實測（本包禁觸正式環境）。
