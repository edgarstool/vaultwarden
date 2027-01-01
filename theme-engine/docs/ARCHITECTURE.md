# ARCHITECTURE — EDGAR Vault Theme Engine v1.0

本文說明 engine 的模組邊界、啟用流程、備份語意與 state schema。所有實作均為 Python 3.14 標準函式庫（stdlib-only）。

## 模組總覽（Module Layout）

```
edgar_vault_theme/
├── __init__.py      # 匯出 Manifest、load_manifest
├── __main__.py      # python -m edgar_vault_theme 進入點，委派 cli.main
├── manifest.py      # theme.json 載入與 schema 驗證
├── semver.py        # semantic version 與 range 解析、比較、satisfies
├── engine.py        # ThemeEngine：install / list / activate / deactivate / rollback / status / verify
└── cli.py           # argparse CLI，JSON stdout／stderr，exit code 規範
```

另附 `bin/edgar-vault-theme`（source checkout 執行包裝，會把 repo root 加入 `sys.path`）與 `pyproject.toml`（`edgar-vault-theme = edgar_vault_theme.cli:main` console script）。

## manifest.py

`load_manifest(theme_dir)` 讀取 `theme.json` 並回傳 frozen `Manifest` dataclass（`id`、`name`、`version`、`compatibility`、`entrypoints`、`markers`、`root`、`manifest_path`）。驗證項目：

- `schema_version` 必須為整數 `1`（boolean 會被拒絕）
- 必要欄位：`id`、`name`、`version`、`compatibility`、`entrypoints`、`markers`
- `id` 必須符合 `^[a-z0-9][a-z0-9-]{0,63}$`
- `version` 必須是有效 semver
- `compatibility.vaultwarden` 必須是支援的 range 字串（`>=`、`>`、`<`、`<=`、`=`，以空格／逗號連接）
- `entrypoints.user_scss` 必須是主題目錄內的安全相對路徑（無 `..`、無絕對路徑、無 symlink 逃逸），且檔案必須存在

所有無效輸入都以 `ValueError` 搭配明確訊息拋出。

## semver.py

- `parse_version()` — 嚴格 semver 解析，回傳 `(major, minor, patch, prerelease)`；build metadata 不參與比較
- `parse_range()` — 把 `">=1.33.0 <2.0.0"` 這類字串解析為 `((op, version), ...)`；裸 version 視為 `=`
- `compare_versions()` — 依 semver 優先序比較，包含 prerelease 規則（release 高於 prerelease；numeric identifier 低於 alphanumeric；較短 identifier 集在前綴相同時較低）
- `satisfies()` — 版本字串（或已解析 tuple）對所有 comparator 取交集（AND）

## Token schema（v1.0）

`tokens.json` 支援兩種向後相容形式：

1. 舊 flat schema：所有 top-level 值皆為字串，例如 `{"primary": "#ff4fa3"}`。
2. W22-B nested schema：top-level 字串 metadata（例如 `theme-marker`）＋ `tokens` 物件；引擎會把 `tokens.color.primary` 展開為 `color.primary`、`tokens.radius.md` 展開為 `radius.md`。

Placeholder 語法不變：`{{EDGAR_TOKEN:color.primary}}`、`{{EDGAR_TOKEN:radius.md}}`。非字串 token 或不支援的巢狀結構會被拒絕。

## engine.py

### 鎖定與原子寫入

- 所有變更操作（`install`、`activate`、`deactivate`、`rollback`）都在 `data_dir/theme-engine/.lock` 上以 `fcntl.flock(LOCK_EX)` 排他鎖定
- 所有檔案寫入都採「同目錄 `tempfile.mkstemp` + `os.replace`」的 atomic write；備份複製同樣以原子方式完成

### 啟用流程（activate）

1. 載入已安裝主題的 manifest；若有 `base_url`，先 `GET /api/version`（要求 HTTP 200，解析 JSON 字串 version），並以 `semver.satisfies` 強制執行 `compatibility.vaultwarden`；不符時拋出 `VersionIncompatible`，此時尚未動過任何檔案
2. 渲染 entrypoints：`{{EDGAR_TOKEN:key}}` 來自 `tokens.json`，`{{EDGAR_ASSET:name}}` 來自 `assets/` 並轉為 data URI；未知 token、未解析 placeholder、不安全路徑一律拒絕
3. 目標集合（affected targets）= 新 manifest 的 entrypoints ∪ 先前 state 的 entrypoints（皆過濾到已知的 `_TARGETS`：`user_scss` → `templates/scss/user.vaultwarden.scss.hbs`、`admin_template` → `templates/admin/base.hbs`）
4. **Attempt backup**：把目前 live 檔案（所有 affected targets）複製到 `backups/<UTC timestamp>/`，作為精確的 failure recovery 與歷史紀錄
5. **Native baseline**：
   - 首次從 native（無啟用中的主題）啟用時，attempt backup 同時成為 baseline，記錄於 `state['backup']`
   - 切換主題（已有啟用中的主題）時，**保留原有的 native baseline**（`state['backup']` 不變），attempt backup 另外記錄於 `state['last_attempt_backup']`
6. 寫入渲染結果；新主題省略、但先前主題有管理的 target（例如 `admin_template`），從 native baseline 還原；baseline 沒有該檔案則移除
7. 原子寫入 `state.json`，然後驗證：`GET /css/vaultwarden.css` 必須包含 `markers.css`；若啟用 admin template，`GET /admin` 必須包含 `markers.admin`
8. 驗證失敗時：從 **attempt backup** 還原確切的 pre-attempt live 檔案（存在的複製回來、不存在的移除），並還原先前的 `state.json`，再拋出 `VerificationError`

### State Schema

```json
{
  "active_theme": "magical-girl",
  "active_version": "1.0.0",
  "timestamp": "<ISO-8601 UTC>",
  "backup": "<native baseline backup 目錄路徑，或 null>",
  "last_attempt_backup": "<本次 activation 的 attempt backup 目錄路徑，或 null>",
  "entrypoints": { "user_scss": "...", "admin_template": "..." }
}
```

停用後的 state 會把 `active_theme`／`active_version` 設為 `null`、加上 `deactivated` 時間戳，並保留 `backup`、`last_attempt_backup` 與 `entrypoints` 作為歷史。

### 其他公開方法

- `deactivate()` — 從 `state['backup']`（native baseline）還原所有 target；baseline 沒有檔案、但 state 有記錄的 entrypoint 則移除該 target；冪等（已停用時為 no-op）；保留 backup 歷史
- `rollback()` — 還原 state 引用且仍有效的 backup；state 遺失／損毀時退回最新的 backup 目錄；完全沒有 backup 時拋出 `ThemeEngineError`
- `status()` — 唯讀，回傳 state 欄位與已安裝主題清單
- `verify()` — 唯讀，回傳 `{'ok': bool, 'checks': {'version', 'css', 'admin'}, 'details': {...}}`；沒有啟用中的主題時 `ok=False` 並附原因

## cli.py

`main(argv=None)` 回傳整數 exit code。全域選項 `--themes-root`、`--data-dir`、`--base-url` 在 subcommand 之前；子命令為 `install`、`list`、`status`、`activate`、`deactivate`、`rollback`、`verify`。成功時 stdout 輸出單一 JSON；`ThemeEngineError`、`ValueError`（含 manifest 驗證錯誤）、`OSError` 與 argparse 用法錯誤都以 JSON 輸出到 stderr 並非零離開；`verify` 僅在 `ok` 為 true 時以 0 離開。
