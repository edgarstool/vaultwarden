# EDGAR Vault Theme Engine v1.0

EDGAR Vault Theme Engine v1.0 是 EDGAR Vault 的主題引擎，負責把主題套件（theme package）安裝、啟用、驗證與還原到 Vaultwarden 的 data 目錄。本版本為 **Python 3.14 標準函式庫（stdlib-only）** 實作，不依賴任何第三方套件。

> 目前狀態：隔離環境驗收 **PASS**，正式部署 **DEPLOYED / PASS**（`magical-girl 1.1.0`，見 [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md)）。
>
> **W23 更新**：Design System v2「月隙守護」高傳真樣本與 `magical-girl-v2 2.0.0` 隔離實作已完成，實機 CRUD／重啟／切換／精確回退皆 PASS。正式站仍未核准部署 v2，目前繼續使用 `magical-girl 1.1.0`。先看 [Design System v2 樣本](design-system/v2/sample.html) 與 [W23 Runbook](docs/W23-RUNBOOK.md)。

## 需求（Requirements）

- Python 3.14（僅使用標準函式庫）
- Linux（engine 使用 `fcntl.flock` 檔案鎖）
- 被管理的 Vaultwarden data 目錄

## 快速開始（Quick Start）

```bash
# 單元測試（25 tests pass）
PYTHONPATH=theme-engine python3 -m unittest discover -s theme-engine/tests -v

# 安裝主題
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root ./themes --data-dir ./data \
  install themes/magical-girl

# 啟用主題（需要可連線的 Vaultwarden）
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root ./themes --data-dir ./data \
  --base-url http://127.0.0.1:18880 \
  activate magical-girl

# 驗證、狀態、停用
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root ./themes --data-dir ./data \
  --base-url http://127.0.0.1:18880 \
  verify
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root ./themes --data-dir ./data \
  status
PYTHONPATH=theme-engine python3 -m edgar_vault_theme.cli \
  --themes-root ./themes --data-dir ./data \
  deactivate
```

也可以透過 `python -m edgar_vault_theme`、`bin/edgar-vault-theme`，或安裝後的 `edgar-vault-theme` console script（見 `pyproject.toml`）執行。

## 命令（Commands）

| Command | 用途 |
| --- | --- |
| `install SOURCE [--force]` | 驗證來源主題的 manifest 並原子性複製到 `themes_root/<id>`；預設拒絕覆蓋 |
| `list` | 列出已安裝主題（`id`/`name`/`version`，依 `id` 排序） |
| `status` | 輸出目前 state 與已安裝主題清單（唯讀） |
| `activate THEME_ID` | 渲染並寫入 entrypoints、備份、寫入 state，再向伺服器驗證 marker |
| `deactivate` | 從 native baseline 還原、標記為停用（冪等） |
| `rollback` | 還原 state 引用的最近有效 backup，找不到 backup 時拋出錯誤 |
| `verify` | 唯讀檢查 version 相容性與 css/admin marker，回傳 `ok` 與各項 `checks` |

全域選項：`--themes-root`（預設 `./themes`）、`--data-dir`（預設 `./data`）、`--base-url`（預設 `None`）。成功時 stdout 輸出一個 JSON 物件／陣列；失敗時 stderr 輸出 JSON 錯誤物件並以非零離開。`verify` 只有在 `result['ok']` 為 true 時才以 0 離開。

## 主題套件格式（Theme Package Schema）

一個主題套件目錄包含：

- `theme.json` — manifest（`schema_version: 1`、`id`、`name`、`version`、`compatibility`、`entrypoints`、`markers`）
- `tokens.json` — design token 鍵值對
- `user.vaultwarden.scss.hbs` — Web Vault SCSS entrypoint（必要）
- `admin.base.hbs` — Admin Template entrypoint（選用，為完整覆蓋）
- `assets/` — 圖片等靜態資源（會以 data URI 內聯）

Template 內只允許兩種 placeholder：

- `{{EDGAR_TOKEN:key}}` — 由 `tokens.json` 取值
- `{{EDGAR_ASSET:name}}` — 由 `assets/` 取檔（以檔名或 stem 比對），轉成 `data:<mime>;base64,...` data URI（MIME 由 `mimetypes` 推斷）

任何無法解析的 placeholder、未知 token、不安全路徑（`..`、絕對路徑、symlink 逃逸）都會被拒絕。

## 四個可替換主題

| Theme ID | 名稱 | Design token 來源 |
| --- | --- | --- |
| `magical-girl` | 少女魔法・暗色柔和 1.1.0 | W22-B `girl-magic` 暗色低眩光適配 ＋ Edgar’s Universe 角色點綴 |
| `magical-girl-bright` | 少女魔法・明亮基準 1.0.0 | 先前明亮版原貌，保留作比較／回復 |
| `star-neon` | 星際霓虹 | W22-B `star-neon` |
| `winter-tale` | 冬季童話 | W22-B `winter-tale` |
| `forest-sprite` | 森林精靈 | W22-B `forest-sprite` |

四套皆 pin 在 Vaultwarden `=1.38.0` 與 Web Vault `=2026.11.5`。W22-B 原始設計系統保留於 `design-system/w22-b/`，整合與來源 hash 見 [docs/W22-INTEGRATION.md](docs/W22-INTEGRATION.md)；詳細相容性說明見 [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md)。

## 文件索引（Documentation）

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — 模組與備份／state 設計
- [docs/RUNBOOK.md](docs/RUNBOOK.md) — 隔離環境操作手冊與正式部署 preflight
- [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md) — 已測試／未測試版本
- [docs/W22-INTEGRATION.md](docs/W22-INTEGRATION.md) — W22 A／B／D 來源、hash 與整合驗收
- [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) — 驗收結果與憑證連結（PASS／PARTIAL／BLOCKED／UNVERIFIED）
- [docs/R3-ROADMAP.md](docs/R3-ROADMAP.md) — R3 路線圖（獨立 lab branch，閘控於 R1/R2 驗收）
