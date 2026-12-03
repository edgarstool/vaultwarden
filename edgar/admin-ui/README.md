# EDGAR Vaultwarden · zh-TW 管理介面

## 技術棧
- React 19 + TypeScript 5
- Tailwind CSS 4（深色/淺色主題）
- Vite 6
- React Router v7

## 頁面地圖

```
/admin
├── /dashboard          # 儀表板：服務健康、統計、最近事件
├── /users              # 用戶管理（列表、邀請、角色變更、停用）
├── /organizations      # 組織管理（列表、集合、群組）
├── /collections        # 集合管理（访问控制）
├── /audit              # 審計日誌查看
├── /settings           # Vaultwarden 配置編輯
└── /agents             # Agent 憑證工作流程（建立/輪換/撤銷/審計）
```

## 主題

```css
/* dark mode default */
:root {
  --bg-primary: #0f1117;
  --bg-secondary: #1a1d27;
  --bg-tertiary: #242836;
  --text-primary: #e8eaed;
  --text-secondary: #9aa0a6;
  --accent: #5b8def;
  --accent-hover: #7aa7f7;
  --border: #2d3148;
  --success: #34d399;
  --warning: #fbbf24;
  --danger: #f87171;
  --card: #1e2233;
}

/* light mode */
[data-theme="light"] {
  --bg-primary: #ffffff;
  --bg-secondary: #f5f7fa;
  --bg-tertiary: #e8ecf0;
  --text-primary: #1a1d27;
  --text-secondary: #5f6368;
  --accent: #1a73e8;
  --accent-hover: #1557b0;
  --border: #dadce0;
  --success: #1e8e3e;
  --warning: #f29900;
  --danger: #d93025;
  --card: #ffffff;
}
```

## 服務健康指標（dashboard）

| 指標 | 來源 | 說明 |
|------|------|------|
| Vaultwarden HTTP /health | Vaultwarden 內建 | 200 = OK |
| PostgreSQL pg_isready | postgres container | tcp 檢查 |
| Redis ping | redis container | PONG |
| Agent Broker /health | broker container | 200 = OK |
| DB 連接數 | PostgreSQL pg_stat_activity | 警告 >80% max_connections |
| Disk 使用率 | Docker volume | 警告 >80% |
| 最近備份時間 | B2 manifest | 警告 >48h |

## Vaultwarden Admin API 對照

| 功能 | API 端點 | 權限 |
|------|---------|------|
| 用戶列表 | GET /admin/users | ADMIN_TOKEN |
| 建立用戶 | POST /admin/users | ADMIN_TOKEN |
| 邀請用戶 | POST /admin/users/invite | ADMIN_TOKEN |
| 組織列表 | GET /admin/organizations | ADMIN_TOKEN |
| 集合列表 | GET /admin/collections | ADMIN_TOKEN |
| 審計事件 | GET /admin/events | ADMIN_TOKEN |
| 配置讀取 | GET /admin/config | ADMIN_TOKEN |
| 配置寫入 | PUT /admin/config | ADMIN_TOKEN |

**重要**：Admin API 需要 `ADMIN_TOKEN`（環境變數），不使用用戶密碼。

## 狀態

- [x] 設計文件
- [ ] React scaffold（待 Phase 2 實作）
- [ ] 各頁面元件（待 Phase 2 實作）
