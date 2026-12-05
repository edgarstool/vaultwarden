# Phase 2 計畫：Vaultwarden 用 edgars auth 登入（SSO / OIDC）

> 狀態：**只寫步驟，尚未執行**。不動 auth.edgars.tools 正式環境；要做時先在 edgars auth 開 PR、證證審、德德點頭再部署。
> 標記：VERIFIED＝2026-12-06 實際查過；INFERENCE＝推論；UNKNOWN＝未驗證。

## 0. 先講清楚 SSO 會改變什麼
- SSO 只取代「登入」這一步；**主密碼還是要**，它是解密你密碼庫的鑰匙（Vaultwarden 伺服器看不到明文）。（VERIFIED：Vaultwarden wiki「Enabling SSO support using OpenId Connect」）
- 先不開 `SSO_ONLY`：保留 email＋主密碼登入當備援，SSO 壞了也進得去。

## 1. 現況差距（VERIFIED，來源 https://auth.edgars.tools/.well-known/openid-configuration 與 edgar-auth-server@1a67618 `edgar_auth/oidc.py`）
| 項目 | 現況 | Vaultwarden 需要 |
|---|---|---|
| issuer / discovery | `https://auth.edgars.tools`，有 discovery | ✅ |
| PKCE | `S256` | ✅（`SSO_PKCE=true`） |
| client 驗證 | `client_secret_basic`/`post`/`none` | ✅ |
| `email` claim | 只在 `/userinfo`（scope 含 email） | ✅（INFERENCE：Vaultwarden 會合併 userinfo） |
| `email_verified` claim | **沒有**（claims_supported 也沒列） | ❌ 必須補，否則登入被拒；不建議用 `SSO_ALLOW_UNKNOWN_EMAIL_VERIFICATION=true`（wiki 明講搭配 email 比對有帳號接管風險） |
| `offline_access` / refresh | 支援 | 可選 |

## 2. edgars auth 要改的（開一支小 PR，不直接改正式機）
1. `/userinfo`：scope 含 `email` 時，同時回 `email_verified`（只有確認過擁有權的信箱才給 `true`；目前唯一帳號 `edgar@edgars.tools` 是本人網域信箱）。
2. ID token：scope 含 `email` 時加 `email`、`email_verified`（讓不打 userinfo 的 client 也能用）。
3. discovery 的 `claims_supported` 加 `email_verified`。
4. 測試：新增 `tests/test_oidc_email_verified.py`，驗 userinfo 與 id_token 都有 `email_verified`，沒有 `email` scope 時兩者都沒有。
5. 證證審 → 德德說「上」→ 行行照 BACKUP/ROLLBACK 流程部署。

## 3. 在 edgars auth 建 OIDC client（部署 §2 之後）
- client id：`vaultwarden`
- 類型：confidential（`client_secret_basic`），PKCE S256
- redirect URI（唯一）：`https://vault.edgars.tools/identity/connect/oidc-signin`（VERIFIED：wiki，callback 由 DOMAIN 自動產生）
- scopes：`openid email profile offline_access`
- client secret 只放 e2-01 `/srv/edgar/vaultwarden/.env`（600），不進 repo、不貼聊天。

## 4. Vaultwarden 這邊（e2-01）
1. `sudo sh deploy/oracle/BACKUP.sh`
2. 在 `/srv/edgar/vaultwarden/.env` 加：
   ```
   SSO_ENABLED=true
   SSO_CLIENT_ID=vaultwarden
   SSO_CLIENT_SECRET=<只放主機>
   ```
   （`SSO_AUTHORITY=https://auth.edgars.tools`、`SSO_SCOPES`、`SSO_PKCE=true`、`SSO_SIGNUPS_MATCH_EMAIL=true` 已在 compose 預設）
3. `docker compose up -d` → 打 `https://vault.edgars.tools/alive`。
4. 驗收：
   - 網頁版按「使用單一登入」→ 跳到 auth.edgars.tools → 密碼＋TOTP → 回來輸入主密碼 → 進得去。
   - 手機 Bitwarden App：伺服器設 `https://vault.edgars.tools`，「SSO 識別碼」隨便填（INFERENCE：Vaultwarden 不檢查）。
   - email＋主密碼登入仍可用。
5. 回滾：`.env` 刪掉 3 行 SSO 設定再 `docker compose up -d`；或 `ROLLBACK.sh`。

## 5. 未決
- Vaultwarden 是否一定打 userinfo 拿 email（UNKNOWN；§2 第 2 點把 email 放進 ID token 就不必賭）。
- 要不要之後開 `SSO_ONLY=true`（建議等跑一個月都正常再說）。
