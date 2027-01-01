# EDGAR Vault Design System — Spec (W22-B)

四套可替換 design tokens：少女魔法（girl-magic）、星際霓虹（star-neon）、
冬季童話（winter-tale）、森林精靈（forest-sprite）。

- 單一真相來源：`tools/build_tokens.py`（THEMES）→ 產生 `tokens/<theme>.json` 與 `tokens/<theme>.css`
- 預覽由 `tools/build_preview.py` 從 tokens/*.json 產生，離線可開（零外部請求）
- 授權：token 與素材皆為 W22-B 原創，CC0-1.0；字體只用系統字體堆疊

## 1. Token 結構（四套完全一致）

CSS variable 命名（JSON 內同構，無前綴差異）：

| 類別 | 變數 |
|------|------|
| `--color-*` | `bg` `surface` `surface-2` `text` `text-muted` `primary` `primary-contrast` `accent` `success` `warning` `danger` `border` `focus-ring` |
| `--font-*` | `family-sans` `family-display` `family-mono` `size-xs…2xl` `weight-normal/medium/bold` `display-weight` `display-letter-spacing` `line-height-tight/base` |
| `--radius-*` | `sm` `md` `lg` `pill` |
| `--shadow-*` | `sm` `md` `lg` `glow` |
| `--motion-*` | `duration-fast/base/slow` `ease-standard` `ease-spring` `lift` |

接入方式：把 `tokens/<theme>.css` 的 `.edgar-<theme>` class 掛在任意容器上，
內部元件即取用變數；或直接複製變數區塊進自家樣式表。

### 各套規範摘要

| | 少女魔法 | 星際霓虹 | 冬季童話 | 森林精靈 |
|---|---|---|---|---|
| 氣質 | 柔和粉紫、糖果光暈 | 深空底、霓虹青/洋紅 | 冰藍雪白、銀色細節 | 苔蘚綠、大地暖褐 |
| 字體 display | 手寫感堆疊（Segoe Script→cursive） | 寬字距無襯線（letter-spacing 0.08em） | 襯線 Georgia 堆疊 | 襯線 Georgia（weight 600） |
| 字體 body | Inter / Segoe UI / system-ui | Bahnschrift / Inter / system-ui | 同少女魔法 | 同少女魔法 |
| 圓角 sm/md/lg/pill | 8 / 14 / 20 / 999px | 4 / 8 / 14 / 999px | 6 / 12 / 18 / 999px | 6 / 10 / 16 / 20px |
| 陰影性格 | 粉紫低透明擴散（0.10–0.20） | 黑底深影 + 青洋紅 glow | 冷藍灰柔和 | 深綠大地色調 |
| 動態 fast/base/slow | 120 / 220 / 420ms | 100 / 180 / 360ms | 140 / 240 / 480ms | 140 / 260 / 500ms |
| ease-standard | `cubic-bezier(0.33,1,0.68,1)` | `cubic-bezier(0.2,0,0,1)` | `cubic-bezier(0.45,0,0.55,1)` | `cubic-bezier(0.4,0,0.2,1)` |
| ease-spring（彈性） | `cubic-bezier(0.34,1.56,0.64,1)` | `cubic-bezier(0.34,1.4,0.64,1)` | `cubic-bezier(0.34,1.3,0.64,1)` | `cubic-bezier(0.34,1.35,0.64,1)` |
| hover lift | `translateY(-2px) scale(1.02)` | `translateY(-2px)` | `translateY(-1px)` | `translateY(-2px)` |

## 2. 動態規範（全主題通用規則）

1. 持續時間只允許 token 三檔：fast（微回饋 ≤150ms）、base（標準互動）、slow（大範圍過場）。
2. hover/press 用 `--motion-lift` + `--motion-ease-standard`；慶祝性/英雄元素才用 `--motion-ease-spring`。
3. 聚焦可見：`:focus-visible` 一律使用 `--color-focus-ring` 畫 3px ring（可疊 `--shadow-glow`）。
4. 必須尊重 `@media (prefers-reduced-motion: reduce)`：關閉 transform 過場（preview.html 已示範）。
5. 不使用閃爍頻率 >3Hz 的動畫（光敏安全）。

## 3. 無障礙 contrast 規則（WCAG 2.1 AA）

- 正文文字對其背景 ≥ 4.5:1；大文字（≥24px 或 ≥18.66px bold）≥ 3:1。
- UI 元件（按鈕邊界、focus ring、輸入框）對鄰接色 ≥ 3:1。
- `--color-border` 定義為裝飾性邊框（卡片內襯、分隔線），依 WCAG 1.4.11 屬
  豁免項；需要靠邊界辨識的元件請改用 `--color-accent` 或 `--color-focus-ring`。
- 半透明 `--shadow-*` 不承載任何語意，不計入對比。
- 量測方法：`tools/build_tokens.py` 內建 WCAG 2.x relative-luminance 公式，
  結果同步寫入每個 `tokens/<theme>.json` 的 `accessibility.measured`。

### 量測結果（2027-01-01 量測，ratio:1）

**少女魔法 girl-magic**（可接入標竿）

| 配對 | 比值 | 判定 |
|---|---|---|
| 正文 #4A2140 / surface #FFFFFF | 13.27 | AA |
| 正文 / bg #FFF5FA | 12.44 | AA |
| 次要文字 #8A5F84 / surface | 5.18 | AA |
| 按鈕文字 #FFFFFF / primary #C2417E | 4.83 | AA |
| primary 當文字 / surface | 4.83 | AA |
| accent #8E5BD9 / surface | 4.52 | AA |
| success #227A55 / surface | 5.27 | AA |
| warning #9A6A08 / surface | 4.73 | AA |
| danger #C22F4A / surface | 5.53 | AA |
| focus ring / surface | 4.52 | ≥3:1 UI |
| border（裝飾，豁免）/ surface | 1.42 | 豁免 |

**星際霓虹 star-neon**：正文 14.78（surface）/ 16.47（bg）、次要 6.68、按鈕
#06121B/#33E1FF 12.03、primary 當文字 10.97、accent 6.05、success 11.87、
warning 11.97、danger 5.80 — 全數 AA；border 1.44（豁免）。

**冬季童話 winter-tale**：正文 11.72 / 10.87、次要 #54748F 4.92、按鈕
5.78、primary 當文字 5.78、accent #2E739F 5.16、success 4.90、warning 4.64、
danger 6.02 — 全數 AA；border 1.35（豁免）。

**森林精靈 forest-sprite**：正文 13.33 / 12.32、次要 5.01、按鈕 6.09、
primary 當文字 6.09、accent #8F5527 6.01、success 6.09、warning 5.25、
danger 6.28 — 全數 AA；border 1.39（豁免）。

> 少女魔法為可接入標竿：全功能配對 ≥ 4.5:1，其餘三套以同一規則校驗通過。
> 任何新增色須先在 `build_tokens.py` 加進 `contrast_pairs()` 重跑，不得手工目測。

## 4. 字體授權與離線性

- 只使用系統字體堆疊（Inter 若本機未裝則退回 Segoe UI / system-ui；
  CJK 由瀏覽器系統後備處理）。不打包、不外連任何字體檔。
- preview.html 零外部請求（含圖片全為相對路徑本地檔），離線開啟完整可用。

## 5. 素材清單與來源

| 檔案 | 說明 |
|---|---|
| `assets/girl-magic/sparkle-mark.svg/.png` | 四芒星魔法標記（原創，程序化繪製） |
| `assets/star-neon/neon-constellation.svg/.png` | 深空霓虹星座標記 |
| `assets/winter-tale/frost-snowflake.svg/.png` | 六向雪花標記 |
| `assets/forest-sprite/leaf-sprite.svg/.png` | 葉片+露珠精靈標記 |

- SVG 為手寫向量原始檔（可編輯，無嵌入點陣）；PNG 512×512 透明底，
  由 `tools/build_assets.py`（Pillow）重現生成，改色碼即可再生成。
- 未使用、未描摹任何第三方品牌資產；無付費服務。
