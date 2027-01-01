# EDGAR Vault 設計系統 — README（W22-B）

四套可替換 design tokens（少女魔法／星際霓虹／冬季童話／森林精靈）＋
離線預覽＋原創素材。詳細規範見 `spec.md`。

## 接入方式

```html
<!-- 方式一：引進 CSS，容器掛 class -->
<link rel="stylesheet" href="tokens/girl-magic.css">
<div class="edgar-girl-magic">
  <button style="background: var(--color-primary);
                 color: var(--color-primary-contrast);
                 border-radius: var(--radius-md);
                 transition: transform var(--motion-duration-base) var(--motion-ease-standard)">
    確認
  </button>
</div>
```

```css
/* 方式二：直接複製 tokens/<theme>.css 內的變數區塊到你自己的選擇器 */
:root { /* 貼上 --color-* / --font-* / --radius-* / --shadow-* / --motion-* */ }
```

預覽：直接用瀏覽器開啟 `preview.html`（雙擊即可，零外部請求、離線完整）。
頂部導覽可在四主題間跳轉；hover 按鈕/卡片看動態，Tab 看聚焦環。

## 檔案結構

```
edgar-vault-design/
├── tokens/            girl-magic|star-neon|winter-tale|forest-sprite 的 .json + .css
├── spec.md            字體、圓角、陰影、動態、無障礙 contrast 規則與量測
├── preview.html       四主題並排離線預覽
├── assets/            四套原創 SVG（可編輯向量）+ PNG 512×512 透明底
└── tools/
    ├── build_tokens.py    單一真相來源：改 THEMES 後重跑即再生成 tokens
    ├── build_assets.py    Pillow 生成 PNG 素材（可重跑、可改色）
    └── build_preview.py   從 tokens/*.json 生成 preview.html
```

## 驗收結果

| 項目 | 結果 |
|---|---|
| 四套 tokens 完整、CSS variable 命名一致 | ✅ 五組 token 類別 × 四主題同構，皆由 `build_tokens.py` 產生 |
| 少女魔法 contrast 檢查與可接入說明 | ✅ 11 組配對以 WCAG 2.x 公式量測，功能配對全數 ≥ 4.5:1（spec.md §3）；量測數據同步寫入 `tokens/girl-magic.json` 的 `accessibility.measured` |
| 預覽 HTML 可離線開啟 | ✅ `preview.html` 零外部 URL（grep 驗證），字體為系統堆疊；已以本機瀏覽器實測四主題區塊渲染 |
| 原創素材可編輯、來源清楚 | ✅ SVG 手寫向量原始檔；PNG 由 `tools/build_assets.py` 重現；CC0-1.0，未使用任何第三方品牌資產或付費服務 |

注意：本環境的 headless 瀏覽器缺 CJK 字型，截圖中中文顯示為方框；這是
測試環境字型問題，檔案本身含中文文字，一般在桌面瀏覽器正常顯示。

## 授權

- 所有 token、CSS、SVG、PNG、腳本：原創，CC0-1.0。
- 字體：僅系統字體堆疊，無打包字體檔，無外部請求。
