# RUNBOOK — EDGAR Vault Theme Engine v1.0

本手冊涵蓋隔離環境（lab）的標準操作流程，以及正式部署的 preflight。**正式部署已 DEPLOYED / PASS**，receipt 見 `evidence/production-deployment-receipt.json`。

## 隔離環境資訊（Isolated Lab）

| 項目 | 值 |
| --- | --- |
| Compose 檔 | `/home/edgar/vaultwarden-theme-test/compose.yaml` |
| Data 目錄 | `/home/edgar/vaultwarden-theme-test/data` |
| Container | `vw-theme-test` |
| Vaultwarden | `1.38.0` |
| Web Vault | `2026.11.5` |
| Isolated URL | `http://127.0.0.1:18880` |
| Isolated HTTPS URL | `https://127.0.0.1:18443` |
| Engine 原始碼 | `/home/edgar/workspace/edgar-vaultwarden/theme-engine` |

> 注意：本地測試用的 TLS reverse proxy **不代理 WebSocket**；SignalR 通知的 console error 已從瀏覽器憑證中排除並記錄於 `evidence/qa-receipt.json` 的 `harness_limitations`。

## 1. 啟動隔離環境

```bash
docker compose -f /home/edgar/vaultwarden-theme-test/compose.yaml up -d
docker compose -f /home/edgar/vaultwarden-theme-test/compose.yaml ps
```

## 2. 執行單元測試（25 tests pass）

```bash
cd /home/edgar/workspace/edgar-vaultwarden
PYTHONPATH=theme-engine python3 -m unittest discover -s theme-engine/tests -v
```

## 3. 安裝與啟用主題

```bash
cd /home/edgar/workspace/edgar-vaultwarden

# 安裝 magical-girl 到隔離環境的 themes root
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  install theme-engine/themes/magical-girl

# 啟用（會先檢查 /api/version 相容性，再渲染、備份、寫入、驗證 marker）
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  --base-url http://127.0.0.1:18880 \
  activate magical-girl

# 檢查狀態與驗證
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  --base-url http://127.0.0.1:18880 \
  status
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  --base-url http://127.0.0.1:18880 \
  verify
```

## 4. 瀏覽器驗收要點

以實際瀏覽器對隔離環境執行：login／unlock、create、search、edit、reload 後 persistence、mobile viewport、lock／unlock，並確認 theme marker 出現、無 theme 造成的 console error（排除測試 proxy 的 WebSocket／SignalR error）。截圖與結果存於 `evidence/`（見 [ACCEPTANCE.md](ACCEPTANCE.md)）。

## 5. Container 重新啟動持久性檢查

```bash
docker compose -f /home/edgar/vaultwarden-theme-test/compose.yaml restart

# 重啟後再次 verify；version / css / admin 三項都應為 true
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  --base-url http://127.0.0.1:18880 \
  verify
```

憑證記錄：重啟後 `verify` 的 version／css／admin 皆為 true；CSS SHA-256 為 `836dc8ff8fcdacc77839eb2a688f9713ae874ad1b0a8373f0bb559f0a402413a`（459402 bytes）。

## 6. 停用與基線還原檢查

```bash
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-theme-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-theme-test/data \
  deactivate

# 比對還原後的 CSS endpoint SHA-256 與 native baseline 是否完全一致
curl -fsS http://127.0.0.1:18880/css/vaultwarden.css | sha256sum
```

預期結果：還原後 CSS SHA-256 為 `6d678491cb94cc4c1c42e8c9e21feb428ff95bf243c984a29e168a186fb90e00`，與 native baseline **完全一致**（`exact_match: true`）。

## 7. 正式部署 Preflight（Production：e2-01）

> **目前狀態：DEPLOYED / PASS。** 正式環境 `e2-01` 的 `edgar-vaultwarden 1.38.0` 已套用 `magical-girl 1.1.0`。本次部署取得使用者明確核准，並在兩個短暫維護時段內重啟；公開 CSS／Admin marker、container health、Cloudflare cache 與 production-copy rollback 皆已驗證。完整證據見 `evidence/production-deployment-receipt.json`。下方 preflight 保留給未來版本更新。

Preflight 檢查清單（任一條件不滿足就 **STOP**）：

1. 確認目標主機為 `e2-01`、container 為 `edgar-vaultwarden 1.38.0`、data 為 `/srv/edgar/vaultwarden/data`。
2. 檢查 `RELOAD_TEMPLATES`：

```bash
ssh e2-01 'docker inspect edgar-vaultwarden --format "{{range .Config.Env}}{{println .}}{{end}}" | grep RELOAD_TEMPLATES'
```

   - 若 **沒有**輸出（未設定），且沒有核准的維護時段 → **STOP（BLOCKED）**。
3. 確認存在「已驗證的 non-disruptive reload 機制」或「核准的維護時段」；兩者都沒有 → **STOP**。
4. 只有在上述條件成立時才繼續：先備份 `/srv/edgar/vaultwarden/data/templates` 與 `theme-engine/state.json`，再於維護時段內執行 `install`／`activate`／`verify`，最後確認 marker 與基線還原路徑可用。

```bash
# 範例：帶有維護時段核准時才允許繼續的 preflight 骨架
if ! ssh e2-01 'docker inspect edgar-vaultwarden --format "{{range .Config.Env}}{{println .}}{{end}}" | grep -q RELOAD_TEMPLATES' \
   && [ -z "$APPROVED_MAINTENANCE_WINDOW" ]; then
  echo "BLOCKED: no RELOAD_TEMPLATES and no approved maintenance window" >&2
  exit 1
fi
```

`next_action`（來自 `evidence/acceptance-receipt.json`）：只有在核准的維護時段，或已驗證的 non-disruptive reload 機制存在時，才進行部署。

## 8. 上游監控（W22-D）

```bash
cd /home/edgar/workspace/edgar-vaultwarden

# full-window dry-run，不寫 state
python3 theme-engine/tools/upstream-watch/watch.py --dry-run

# incremental，後續只報告新項目
python3 theme-engine/tools/upstream-watch/watch.py \
  --state theme-engine/tools/upstream-watch/state.json

# machine-readable digest
python3 theme-engine/tools/upstream-watch/watch.py \
  --json --out theme-engine/tools/upstream-watch/digest.json
```

此工具只讀 official public GitHub API，不接觸 Vaultwarden 伺服器、憑證或 vault 資料。W22-D 建議每日一次；本 repo 尚未註冊正式 cron，啟用前應先檢查既有 jobs，避免重複。
