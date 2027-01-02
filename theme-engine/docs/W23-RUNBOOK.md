# W23 Runbook｜EDGAR Vault Design System v2

## 1. 交付狀態

- Design System v2：完成
- 高傳真互動樣本：完成
- 隔離 Vaultwarden 1.38.0 實作：PASS
- 正式站：**未部署**，仍為 `magical-girl 1.1.0`
- 實體 iPhone Safari：UNVERIFIED
- 官方 desktop/mobile client：UNVERIFIED（本次未安裝 client；Web Vault 與 API 流程已實測）

主題為**暗色專用**：admin 的原生 light/dark/auto 切換器已隐藏，`body.theme_light` 仍會維持暗色 palette。這是預期行為，不是切換失效。

## 2. 先開樣本

直接用瀏覽器開啟：

`/home/edgar/workspace/edgar-vaultwarden/theme-engine/design-system/v2/sample.html`

或使用 Hermes Desktop preview。樣本包含：

1. 登入
2. 密碼庫
3. 項目詳情／編輯
4. 管理後台
5. 手機版

所有資料皆為虛構；CSS/JS 內聯，沒有外部 script 或字體請求。

## 3. 隔離環境

| 項目 | 值 |
|---|---|
| Container | `vw-design-v2-test` |
| Vaultwarden | `1.38.0` |
| Web Vault | `2026.11.5` |
| HTTP | `http://127.0.0.1:18881` |
| HTTPS test proxy | `https://127.0.0.1:18444` |
| Compose | `/home/edgar/vaultwarden-design-v2-test/compose.yaml` |
| Data | `/home/edgar/vaultwarden-design-v2-test/data` |
| Themes root | `/home/edgar/vaultwarden-design-v2-test/theme-engine/themes` |
| 測試帳號 | synthetic；憑證只存在本機 scratch，不進入 repo／截圖／報告 |

## 4. 安裝／啟用／驗證

以下命令只操作隔離站：

COPY START
```bash
cd /home/edgar/workspace/edgar-vaultwarden

PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-design-v2-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-design-v2-test/data \
  install theme-engine/themes/magical-girl-v2 --force

PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-design-v2-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-design-v2-test/data \
  --base-url http://127.0.0.1:18881 \
  activate magical-girl-v2

PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-design-v2-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-design-v2-test/data \
  --base-url http://127.0.0.1:18881 \
  verify
```
COPY END

預期 `verify`：`ok=true`，version／css／admin 皆 true。

## 5. 切換與回退

切回已核准的 v1：

COPY START
```bash
cd /home/edgar/workspace/edgar-vaultwarden
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-design-v2-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-design-v2-test/data \
  --base-url http://127.0.0.1:18881 \
  activate magical-girl
```
COPY END

還原原生介面：

COPY START
```bash
cd /home/edgar/workspace/edgar-vaultwarden
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root /home/edgar/vaultwarden-design-v2-test/theme-engine/themes \
  --data-dir /home/edgar/vaultwarden-design-v2-test/data \
  deactivate

curl -fsS http://127.0.0.1:18881/css/vaultwarden.css | sha256sum
```
COPY END

W23 原生基線 SHA-256：

`30dec71879e2928359d42554a66c36fcaa4cc1ab4ad523a16a3a92d8c17cf9a8`

回退後必須完全一致；W23 實測 `exact_match=true`。

## 6. 重啟持久

```bash
docker compose -f /home/edgar/vaultwarden-design-v2-test/compose.yaml restart
```

重啟後再次執行 `verify`。W23 實測重啟前後 CSS SHA-256 一致：

`1780b443c0ca0d53cbd0a618992d7b4280836f077c3a292c6b1bdbfc9033f8f9`

## 7. 驗收證據

- `evidence/w23/native/`：原生基線
- `evidence/w23/magical-girl-v2/`：v2 實機
- `evidence/w23/sample/`：高傳真樣本
- `evidence/w23/persistence-receipt.json`：重啟、切換、精確回退
- `evidence/w23/magical-girl-v2/interaction-receipt.json`：focus、collapse、reduced-motion、外部資源
- `evidence/w23/acceptance-receipt.json`：總驗收
- `evidence/w23/canonical-verify.json`：`hermes verify --json`

## 8. 正式部署閘門

**未取得 Edgar 再次明確核准前，不得部署正式站。**

正式站目前仍為 `magical-girl 1.1.0`。未來部署必須先確認：

1. 目標 host/container/data 與版本。
2. 備份現有 templates 與 theme-engine state。
3. 確認 hot-reload 或核准維護時段。
4. 在 production-data copy 演練回退。
5. 部署後驗證公開 URL、CSS/admin marker、container health 與 CDN freshness。
6. 出現功能回歸立即回退。
