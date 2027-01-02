# W22 A／B／D 整合紀錄

整合時間：2027-01-02 Asia/Taipei
來源報告：`/home/edgar/workspace/W22/REPORT.md`

## 來源與落地位置

| W22 項目 | 原始交付 | 本 repo 落地 | 原始 SHA-256 |
| --- | --- | --- | --- |
| A 相容性報告 | `/home/edgar/workspace/W22/deliverables/Trace/W22/vaultwarden-compat/report.md` | `docs/upstream/w22-a/report.md` | `0e1c0fc1c225de63bbccbfca058373ce33c8c66d90d3774c4c9f6f78f413e526` |
| A 相容矩陣 | `vaultwarden-compat/matrix.csv` | `docs/upstream/w22-a/matrix.csv` | `a67d3cad26218ca1237374b5b100c62a9e93e8174695790f23c5b6c1717740b6` |
| A 來源 | `vaultwarden-compat/sources.md` | `docs/upstream/w22-a/sources.md` | `d5b738ad924ee8e2946199f2436c6d659c8f3eed36fafc9812e4c8ca8e0323a9` |
| B 設計規格 | `edgar-vault-design/spec.md` | `design-system/w22-b/spec.md` | `7c8631f8f0275b0e825b408a0ed5ea8209d633bd669b388f9f686ae56b956211` |
| B 少女魔法 tokens | `edgar-vault-design/tokens/girl-magic.json` | `design-system/w22-b/tokens/girl-magic.json` | `0076c69a087dbf9e9748e44b2e403cee3fd065678c8d1aa68ad7cd24fe3dc8e7` |
| B 星際霓虹 tokens | `edgar-vault-design/tokens/star-neon.json` | `design-system/w22-b/tokens/star-neon.json` | `39f2945c85f56e14e84d1b42bf209bb6bf49e9f2d6d7cc089001b9c7aff1d134` |
| B 冬季童話 tokens | `edgar-vault-design/tokens/winter-tale.json` | `design-system/w22-b/tokens/winter-tale.json` | `3f30c9041363d87f2febf45ef341bf7eee9a9be897a86cc274ff054cd1b3edea` |
| B 森林精靈 tokens | `edgar-vault-design/tokens/forest-sprite.json` | `design-system/w22-b/tokens/forest-sprite.json` | `8d2bb47be33a3befbee63ef622ce7ae29f03ba902fe9310cd51fee3d6c184fff` |
| D 監控程式 | `vaultwarden-watch/watch.py` | `tools/upstream-watch/watch.py` | `7d7fb0f39d28c46cd01ab716ec3a0fd742b90af227a793156cd21e80291d7496` |
| D 監控 workflow | `vaultwarden-watch/workflow.md` | `tools/upstream-watch/workflow.md` | `9c5c5b6b32f10f71e56f06beecbb787788bc80979494b122cbbec0eaf8a31e81` |

## 整合方式

### A｜上游相容性

- 保留 W22-A 報告、29 列 matrix 與來源文件原貌，避免重做研究。
- 相容性界線已納入 `docs/COMPATIBILITY.md`：1.38.0 使用 `sasso-core 0.22.3`，1.37.5 使用 `grass_compiler 0.13.4`；Web Vault 分別為 2026.11.5／2026.10.1。
- 主題包仍 pin `=1.38.0`，不宣稱未來版本必然相容。
- W22-A 的 rollback 風險（V2 單向、DB migration、client 門檻）僅作為升級前檢查，不由主題引擎執行。

### B｜四套設計系統

- 原始 tokens、CSS、SVG／PNG、預覽與重建工具完整保留於 `design-system/w22-b/`。
- Theme Engine 擴充 nested tokens：`tokens.color.primary` → `{{EDGAR_TOKEN:color.primary}}`，同時保留舊 flat schema。
- 四個主題包：`magical-girl`、`star-neon`、`winter-tale`、`forest-sprite`。
- `magical-girl` 以 W22 `girl-magic` 為 design token 來源，並重用既有 Edgar’s Universe DataCat／StarGuardian PNG；其餘三套使用各自 W22 SVG 標記。
- 因 Web Vault 的 `--color-text-main` 需要空白分隔 RGB tuple，主題包加入由 W22 hex 色票衍生的 `*.json` RGB token；這是 adapter，不改寫 W22 原始設計檔。
- W22-B 授權為 CC0-1.0；既有 Edgar’s Universe 角色資產來源另記於各主題 `ASSET-SOURCES.md`。

### D｜上游監控

- `watch.py` 與 workflow 原樣接入 `tools/upstream-watch/`。
- 可用指令：
  ```bash
  python3 tools/upstream-watch/watch.py --dry-run
  python3 tools/upstream-watch/watch.py --state tools/upstream-watch/state.json
  python3 tools/upstream-watch/watch.py --json --out tools/upstream-watch/digest.json
  ```
- 本輪未成功註冊正式 cron：每日 09:00 Asia/Taipei 的排程核准卡無法送達，工具回報 nothing was saved；依 gate 指示不重試。手動 wrapper `run_daily.py` 已完成 first-run／second-run quiet smoke。

## C｜僅參考，不視為通過

- C 的 QA harness 位於 `/home/edgar/workspace/W22/deliverables/QA/W22/vaultwarden-qa/`，因 setup selector／URL pattern 與每日額度失敗。
- W21 不等待 C，也不把 C 的結果標記為 PASS；W21 自己的實瀏覽器驗收證據繼續有效。
- C 恢复後應先修 setup selector、finish-signup URL pattern、README 與 test script，再沿用作業。

## 驗收狀態

- A：PASS（本地 29 列 matrix 可解析，報告與來源完整）。
- B：PASS（四套 tokens／CSS／SVG／PNG 齊全；Theme Engine contract/render 測試覆蓋四套）。
- D：PASS（`py_compile` 與 dry-run 由 W22 驗收；接入後由 W21 再跑一次 smoke）。
- C：BLOCKED／REFERENCE_ONLY。
