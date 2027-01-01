# W22-A｜Sources

每個關鍵結論對應的官方來源。所有檔案行號皆來自本地 clone：`/opt/data/W22/vaultwarden-compat/src-1.38.0/`（tag 1.38.0，commit `d9c15a57f626348db121e48341e2a4c6b56b5547`）與 `src-1.37.5/`（tag 1.37.5）。

## A. 版本地位

| 結論 | 來源 |
|------|------|
| 1.38.0 為最新穩定版（研究當下 2027-01-01T21:02Z） | GitHub API `https://api.github.com/repos/dani-garcia/vaultwarden/releases/latest` → `tag_name: 1.38.0`, `published_at: 2026-12-20T21:12:48Z`；release 頁 `https://github.com/dani-garcia/vaultwarden/releases/tag/1.38.0`（標示 Latest） |
| tag commit `d9c15a5…` | `git log -1` 於 tag 1.38.0（shallow clone） |
| main 領先約 21 commits（皆為修復） | GitHub compare `https://github.com/dani-garcia/vaultwarden/compare/1.38.0...main`（2027-01-01 經 API 抓取，含 #8143、#8145、#8156、#8136、#8144 等） |
| 1.37.5 為前一穩定版（2026-11-01） | `https://github.com/dani-garcia/vaultwarden/releases/tag/1.37.5` |

## B. 原生 SCSS 入口（結論：存在）

| 結論 | 檔案路徑與行號 |
|------|----------------|
| 路由 `GET /css/vaultwarden.css` | `src/api/web.rs:82`（`#[get("/css/vaultwarden.css")] fn vaultwarden_css`）；註冊於 `src/api/web.rs:41` |
| SCSS 模板註冊＋使用者覆寫 | `src/config.rs:1965-1966`：`reg!(@withfallback "scss/vaultwarden.scss")`、`reg!("scss/user.vaultwarden.scss")` |
| fallback／user 模板檔 | `src/static/templates/scss/vaultwarden.scss.hbs`（user include 於 221-223 行） |
| 純 Rust 編譯 | `Cargo.toml:259-260`：`# Loading a dynamic CSS Stylesheet` / `sasso-core = "0.22.3"`；呼叫於 `src/api/web.rs:121-134`（`sasso_core::compile`，OutputStyle::Compressed） |
| ETag 快取 | `src/api/web.rs:136-147` |
| SCSS 入口非 1.38.0 新增 | `src-1.37.5/src/api/web.rs:82`（同路由）；1.37.5 編譯器 `grass_compiler 0.13.4`：`src-1.37.5/Cargo.toml:257`、呼叫於 `src-1.37.5/src/api/web.rs:118-133` |

## C. Web Vault build

| 結論 | 來源 |
|------|------|
| bundled web vault = v2026.11.5 | 1.38.0 release notes「the bundled web vault is now v2026.11.5」；`docker/Dockerfile.debian:30`、`docker/Dockerfile.alpine:30`：`FROM docker.io/vaultwarden/web-vault@sha256:a13b0237bd87c1bc141f4e6e13d9edd9cd228dc055fb3ffc6fd2bfaad15ebbd7`（註解 22-28 行標明 = v2026.11.5） |
| 建置者 dani-garcia/bw_web_builds | `https://github.com/dani-garcia/bw_web_builds`（README：Scripts and CI to patch and build the Bitwarden web client） |
| release v2026.11.5（2026-12-19）＋asset sha256 | `https://github.com/dani-garcia/bw_web_builds/releases` → asset `bw_web_v2026.11.5.tar.gz`，sha256 `fe02e89015cc97632db06f9f785c189dc421f021f4cbfc9749ef0162ca52c99d`；PR #258「update to v2026.11.5 branch」 |
| 自行建置方法 | `https://raw.githubusercontent.com/dani-garcia/bw_web_builds/master/README.md`（`make full` / `make container-extract`）；wiki 連結 `https://github.com/dani-garcia/vaultwarden/wiki/Building-binary#install-the-web-vault` |
| WEB_VAULT_FOLDER／ENABLED | `src-1.38.0/.env.template:44-46` |
| 測試環境可指定 web vault commit | `src-1.38.0/playwright/test.env:74-76`、`src-1.38.0/playwright/README.md:98-101` |
| web vault 對應的 bitwarden/clients 精確 commit | 🔴 未知——bw_web_builds release 頁未揭露 |

## D. CSP

| 結論 | 檔案路徑與行號 |
|------|----------------|
| CSP 附加邏輯總覽 | `src/util.rs:70-132` |
| connector.html 豁免（WebAuthn/Duo） | `src/util.rs:70-75`（同時移除 X-Frame-Options） |
| 圖片嚴格 CSP＋缺引號瑕疵 | `src/util.rs:80-82`（`object-src 'none` 缺結尾引號）；修復：main PR #8145「Fix missing quote in image Content-Security-Policy」（1.38.0 未含） |
| 一般頁面 CSP 全文 | `src/util.rs:95-127`（`default-src 'none'`、`script-src 'self' 'wasm-unsafe-eval'`、`frame-ancestors 'self'` + Chrome/Edge/Firefox 商店擴充 ID、HIBP、mail relay connect-src 等） |
| 可配置注入點 | `src/config.rs:847`（`allowed_iframe_ancestors`）、`src/config.rs:850`（`allowed_connect_src`）；使用於 `src/util.rs:111,114,122,125-126` |
| 圖示服務 CSP 自動生成 | `src/config.rs:1533-1544`（Google 額外允許 `https://*.gstatic.com/favicon`） |
| iframe 嵌入說明 | `.env.template`（「Allows other domains to embed the web vault into an iframe」註解區塊） |
| 兩版本皆有此機制 | `src-1.37.5/src/config.rs:445-446,794,797` |

## E. API／官方 client 相容性

| 結論 | 來源 |
|------|------|
| 與官方 client 相容（官方聲明） | 官方 wiki Home：`https://github.com/dani-garcia/vaultwarden/wiki`（「compatible with the official Bitwarden clients」） |
| client 2026.12.0+ 需要 1.38.0 | 1.38.0 release notes「Upgrade notes：This update is required for clients 2026.12.0+」 |
| V2 帳號不能登入 client < 2026.10.1 | 同上（release notes）；desktop 需 ≥ 2026.10.2：`.env.template` `pm-27278-v2-password-registration` flag 註解（「a v2 account stays v2…2026.10.1 or newer (2026.10.2 for the desktop app)」，flag 清單位於 `.env.template:411-445`，`EXPERIMENTAL_CLIENT_FEATURE_FLAGS` 在 445 行） |
| 1.37.5 的 client 門檻 | 1.37.5 release notes（2026.7.1+ 開關 2FA、2026.9.0+ 緊急存取接管需 1.37.5） |
| V2 註冊／輪替 | PR #7765、#7766（release notes What's Changed） |
| Passkey 登入 | PR #7968；release notes「Log in with a passkey」（web vault＋Chrome/Edge/Opera 擴充） |
| Send controls（policy 21）／Autotype（policy 23）／Send email 驗證 | PR #7519、#7994、#7363 |
| API 對齊 Bitwarden | PR #7970、#8001、#8066、#8075；shared folder 路由 #8025；`lastActivityDate` #8030 |
| SDK live e2e 測試 | PR #7953「Run the Bitwarden SDK's live end-to-end tests against Vaultwarden」 |
| 實際 client 端對端測試 | 🟡 未執行（本包禁觸正式環境，依官方 release notes 與 SDK 測試 PR 推論） |

## F. 資料庫／rollback／安全

| 結論 | 來源 |
|------|------|
| 新增遷移清單（11 個/後端） | 目錄 diff `src-1.37.5/migrations/{mysql,postgresql,sqlite}` vs `src-1.38.0/...`：`2026-03-29-120000_add_device_trusted_encryption`（1.37.4 之後、1.37.5 前主線）、`2026-06-18-…add_sends_emails`、`2026-09-23-…add_default_user_collection`、`2026-10-08-…cipher_data_longtext`、`2026-10-09-…user_crypto_v2`、`2026-10-10-…add_custom_role_permissions`、`2026-11-02-…reset_user_key_id`、`2026-11-04-…add_v2_upgrade_token`、`2026-11-14-…custom_role_manage_reset_password`、`2026-11-15-…add_webauthn_credentials`、`2026-11-24-…add_event_send_uuid`、`2026-11-30-…mysql_column_types`、`2026-12-08-…add_organization_key_id` |
| `migrations/cockroachdb` 於 1.38.0 移除 | 目錄 diff（1.37.5 有 `cockroachdb/2026-09-02-120000_add_key_id`，1.38.0 無）；兩版本 `src/` 內 grep `cockroach` 無任何程式碼引用；release notes 未明列（動機 🔴 未知） |
| 支援引擎 sqlite/mysql/mariadb/postgres | `.env.template:57-63`（`DATABASE_URL` 範例含 mariadb 說明） |
| `ENFORCE_SINGLE_ORG_WITH_RESET_PW_POLICY` 預設翻轉 | 1.38.0 `.env.template:550`（`true`）；1.37.5 `.env.template:509`（`false`）；1.38.0 release notes upgrade notes |
| SSO trusted device encryption / Custom roles env | `.env.template:604`（`SSO_TRUSTED_DEVICE_ENCRYPTION`）、`.env.template:538`（`EXPERIMENTAL_CUSTOM_ROLES`） |
| 安全修正 GHSA-mjm7-vhfm-hjp7（6.8）、GHSA-9f85-5g8x-mrr8（5.7） | 1.38.0 release notes「Security Fixes」；advisory 頁面實測回 404（private，pending CVE）：`https://github.com/dani-garcia/vaultwarden/security/advisories/GHSA-mjm7-vhfm-hjp7` |
| rollback 前提（V2 單向、無 downgrade 遷移） | `.env.template` flag 註解「a v2 account stays v2」；migrations 目錄無 `down/` downgrade 檔（🟡 推測依 Diesel 慣例） |

## G. 本地研究產物（可重現性）

- `src-1.38.0/`：官方 repo shallow clone，branch/tag `1.38.0`
- `src-1.37.5/`：官方 repo shallow clone，branch/tag `1.37.5`
- 抓取時間：2027-01-01（UTC）
