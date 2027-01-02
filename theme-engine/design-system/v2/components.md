# EDGAR Vault Design System v2｜元件與狀態

所有元件共用 `tokens.json`。本文件描述「應有的設計與狀態」，實際 Vaultwarden theme 以原生 SCSS/template 對應，不複製上游功能邏輯。

## 1. 登入／解鎖

- 桌面：55/45 分欄。左側品牌故事、月狐主視覺與稀疏星座；右側表單。
- 手機：主視覺縮為 160–220px 高，表單優先，不出現阻擋操作的裝飾。
- 欄位：email、master password、remember email；主按鈕全寬。
- 狀態：default、focus、invalid、loading、locked、unlocked。
- 解鎖頁保留同一品牌骨架，但移除行銷文案，讓使用者快速回到工作。

## 2. 側欄／Topbar

- 側欄 248px，分组：Vaults、Send、Tools、Reports、Settings。
- 選取項：raised surface + 玫瑰粉文字 + 左側 2px 指示，不使用高飽和填色。
- Topbar 68px：頁面 title、搜尋、主動作、帳號選單。
- 手機：側欄變抽屜；topbar 保留 title、搜尋圖示與 Add。

## 3. 按鈕

| Variant | 高度 | 表面 | 文字 |
|---|---:|---|---|
| Primary | 40 / 44 mobile | `primary` | `primary-ink` |
| Secondary | 40 / 44 | transparent + `border-strong` | `text` |
| Ghost | 40 / 44 | transparent | `text-secondary` |
| Danger | 40 / 44 | danger 14% mix | `danger` |

狀態：hover 提高一階亮度；active `scale(.99)`；focus 3px `focus` ring；disabled 降對比且不可點；loading 保留原寬度並顯示 spinner／skeleton。

## 4. 輸入框與搜尋

- 高度 44px；radius 6px；surface 底；`border-strong` 為可辨識邊界。
- Label 12–13px semibold；helper 13px；error 使用 danger 圖示＋文字，不只用顏色。
- Focus：邊界转 lavender，外加 3px focus ring。
- 搜尋支援 `/` 或 Cmd/Ctrl+K shortcut hint；清除按鈕為 44px hit target。

## 5. 密碼項目列

- 桌面列高 64px；手機至少 56px。
- 結構：32–36px favicon tile → title／username → vault → updated → actions。
- Title 14px medium；username 13px muted；metadata 12px。
- Hover：`surface-hover`；selected：左側 2px primary + raised surface。
- 不把整列做成厚重卡片；用間距與分隔線建立節奏。

## 6. 詳情／編輯面板

- 桌面 440px fixed inspector；手機全螢幕 with back。
- 區段：項目名稱、登入資訊、安全評分、notes、custom fields、attachments、activity。
- 欄位使用 label/value 配對；密碼預設遮蔽，reveal 與 copy 有獨立回饋。
- 編輯態保留同一骨架，Save 固定於底部；取消不需確認，破壞性操作需 dialog。

## 7. 卡片

- surface 底、1px border、14px radius；不使用巨大圓角與彩色 icon topper。
- 卡片頭部只留 title、meta 與一個動作；內容密度由資訊決定。

## 8. Tag／Badge／Status

- Pill 只給狀態：安全、弱密碼、重用、同步中、已封存。
- 顏色＋文字／圖示並用；不可只靠玫瑰粉／綠色區別。

## 9. Dialog／Dropdown／Toast

- Dialog：overlay 72% 黑，raised surface，20px radius，max-width 480–640px；Escape 可關。
- Dropdown：raised surface、strong border、10px radius；鍵盤可上下選。
- Toast：右下或手機頂部，320ms fade/slide；success／error 都有文字與圖示；不使用阻擋式 modal。

## 10. 表格／管理後台

- 表格列高 48–56px；header 12px uppercase tracking；數值使用等寬字。
- Admin 以 Configure 為主：清楚的 settings sections、低裝飾、risk actions 隔離。
- 所有原生 admin 功能與 script 保留；只改模板外觀。

## 11. 空狀態／Loading／Error

- 空狀態：一句標題＋一行說明＋一個主動作；不放插畫堆疊。
- Loading：skeleton 保持最終布局寬度，減少 CLS。
- Error：說明發生了什麼、資料是否安全、下一步；danger 不可用高飽和紅底。

## 12. Accessibility checklist

- 文字 contrast ≥ 4.5:1；大型文字與 UI boundary ≥ 3:1。
- 所有操作可用鍵盤；focus 永遠可見。
- 點擊目標 ≥ 44px（手機）。
- 不用顏色作為唯一語義。
- 動效尊重 reduced-motion。
- 裝飾圖 `aria-hidden` 或 `pointer-events:none`，不遮擋功能。
