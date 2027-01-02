# EDGAR Vault Design System v2｜月隙守護

版本：2.0.0
狀態：W23 設計深化樣本與隔離實機 **PASS**；正式站尚未核准，不得部署。

## 1. 設計命題

v1 的問題不是顏色不夠粉，而是**產品視覺層級沒有被重新設計**：密碼庫仍沿用上游表格、字級、間距與導覽密度，主題只覆蓋登入裝飾、吉祥物和表面色。v2 以「月隙守護」重新建立一套可閱讀、可操作、可信任的產品語言。

**品牌概念**：守護不是張揚，而是在需要時剛好出現。新月、鑰匙孔、星點與月狐構成一套克制的魔法科技語彙；梅子黑提供低眩光底，玫瑰粉代表主動操作，薰衣草紫代表專注與狀態，奶油黃與薄荷綠只做語義點綴。

**原創角色**：月狐 Lumi，EDGAR Vault 的守護者。造型來自 W23 專用生成圖，再由此發展標誌、裝飾與配色；沒有使用外部角色或現有吉祥物。

## 2. Surface-first 原則

| Surface | 使用場景 | 設計策略 |
|---|---|---|
| **Operate / Command** | 密碼庫、項目詳情 | 列表與詳情主導；密度、鍵盤路徑、選擇狀態优先於裝飾 |
| **Configure** | 管理後台、設定 | 清楚的區段、欄位、驗證與風險操作；低裝飾 |
| **Decide / Learn** | 登入、品牌介紹 | 允許一個主視覺與一個核心訊息，不使用功能卡 grid |

登入頁可以有一個完整的主視覺；密碼庫不行。密碼庫的設計好壞取決於標題、搜尋、列高、詳情層級與操作回饋。

## 3. 色彩系統

深色不是把白色反相，而是建立亮度階梯：

`canvas → surface → raised → hover`

| Token | 值 | 角色 |
|---|---|---|
| `bg` | `#141117` | 全頁 canvas |
| `surface` | `#1C181F` | 側欄、卡片、輸入框 |
| `surface-raised` | `#242029` | 下拉、對話框、詳情面板 |
| `surface-hover` | `#2B2531` | hover／選取態 |
| `text` | `#F4EDF2` | 主文字 |
| `text-secondary` | `#C8BBCB` | 內文與次要資訊 |
| `text-muted` | `#9B8EA2` | metadata、placeholder |
| `primary` | `#D7A3C2` | 主動作 |
| `primary-ink` | `#2A1624` | 主動作文字 |
| `lavender` | `#B8A6D9` | 專注、品牌、links |
| `cream` | `#F1D9A7` | 提醒、收藏、細節 |
| `mint` | `#9FD8C0` | 成功、同步、安全狀態 |
| `danger` | `#E89AA8` | 破壞性操作 |
| `focus` | `#D9C2F2` | keyboard focus |

完整 token 見 [`tokens.json`](tokens.json)，WCAG 2.1 實算報告見 [`contrast-report.json`](contrast-report.json)。一般文字最低 4.5:1；焦點與輸入邊界最低 3:1。裝飾性分隔線可以使用低對比 `border`，但不可作為唯一輸入邊界。

## 4. 字體與排版

**繁體中文優先**：

- UI／內文：`Noto Sans CJK TC`, `Noto Sans TC`, `PingFang TC`, `Microsoft JhengHei`, system-ui
- 標題／品牌：`Noto Serif CJK TC`, `Noto Serif TC`, `Songti TC`, `PMingLiU`, serif
- 數字／密碼／技術資訊：`Noto Sans Mono CJK TC`, `SFMono-Regular`, `Cascadia Code`, Menlo, monospace

| 角色 | 大小 | 字重 | 行高 | 用途 |
|---|---:|---:|---:|---|
| Display | 40px | 600 | 1.25 | 登入主標題 |
| H1 | 28px | 600 | 1.3 | 頁面標題 |
| H2 | 20px | 600 | 1.4 | 區段標題 |
| Body large | 16px | 400 | 1.65 | 詳情內文 |
| Body | 14px | 400 | 1.65 | UI 預設 |
| Small | 13px | 400 | 1.55 | metadata |
| Label | 12px | 600 | 1.4 | 欄位、狀態、overline |

規則：標題可用 serif 建立品牌辨識，但操作介面不使用手寫體；密碼與技術值使用等寬字；英文 token 名不直接顯示給使用者；行高以繁中長文閱讀為優先。

## 5. 空間、網格與層級

- 基礎節奏：4px；主要間距 8 / 12 / 16 / 24 / 32 / 48 / 64。
- 桌面側欄：248px；topbar：68px；內容最大寬度：1440px。
- 密碼庫：12-column grid；列表與詳情比例約 `1fr / 440px`。
- 手機：單欄，gutter 16px；所有可點目標至少 44×44px。
- 圓角：6px 輸入／按鈕、10px 列、14px 卡片、20px 大面板；pill 只給狀態與 tag。
- 邊框是主要分隔工具；陰影只表示浮層，不拿來補救混亂的層級。
- 一層只留一個主動作；次要操作使用 ghost／outline。

## 6. 元件規格

完整元件與狀態清單見 [`components.md`](components.md)。最低涵蓋：

登入／解鎖、側欄與 topbar、按鈕、輸入框、搜尋、卡片、密碼項目列、詳情面板、標籤、對話框、下拉選單、表格、空狀態、loading skeleton、error、toast、管理後台。

每個元件都必須定義 default、hover、focus-visible、active、disabled、loading、error（適用時），不得只有一個「正常顏色」。

## 7. 動效

- fast 120ms：hover、focus、顏色回饋。
- base 180ms：按鈕、選取、面板切換。
- slow 320ms：對話框、抽屜、Toast。
- 只做 `opacity`、`translateY(-1px)`、`scale(.99~1.01)` 級別位移；不使用無目的漂浮、閃爍或持續動畫。
- loading 使用 skeleton shimmer，不阻塞操作回饋。
- `prefers-reduced-motion: reduce` 時取消 transform、animation 與非必要 transition。

## 8. 響應式規則

| 斷點 | 行為 |
|---|---|
| `< 640px` | 單欄；側欄變抽屜；詳情全螢幕；表單按鈕全寬 |
| `640–1023px` | 側欄可收合；列表為主，詳情 overlay |
| `≥ 1024px` | 248px 側欄；列表／詳情並列 |
| `≥ 1440px` | 內容最大 1440px；維持閱讀密度，不拉伸空白 |

iPhone 實體 Safari 未測前，相關結果一律標記 **UNVERIFIED**。

## 9. Vaultwarden 實作界線

- 只使用原生 `/data/templates/scss/user.vaultwarden.scss.hbs` 與版本鎖定的 `admin/base.hbs`。
- 不改 core、API、認證、加密、官方 client 或資料結構。
- 不放外部 script；字體使用系統堆疊；圖片以 data URI 內聯。
- 主題必須可安裝、啟用、驗證、切換、停用與精確回退。
- 正式站目前仍為 `magical-girl 1.1.0`；W23 v2 未經再次明確核准不得部署。

## 10. 驗收與證據

- 19 項 WCAG contrast 全數 PASS。
- 高傳真樣本：`sample.html`。
- 隔離實作：`../../themes/magical-girl-v2/`。
- 原生與 v2 對比、CRUD、重啟持久、回退與手機證據：`../../evidence/w23/`。
- 實體 iPhone：UNVERIFIED。
