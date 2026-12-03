# 分階段實施計畫
version: "0.3 (2026-12-03)"
status: in_progress
upstream_target: "1.37.5 (2026-11-01)"

## Phase 0 ✅ 上游基準同步
- [x] Fork edgarstool/vaultwarden 建立
- [x] 同步上游 1.37.5（commit 6ed6921）
- [x] Web-vault 升級至 v2026.10.1
- [x] 功能矩陣文件（docs/edgar/01-feature-matrix.md）

## Phase 1 🔄 部署基礎設施（此 PR）
- [x] Docker Compose（PostgreSQL + Redis + Vaultwarden + Agent Broker + Backup）
- [x] Oracle 部署配置（.env.example）
- [x] Agent Broker Rust 骨架（API 定義 + 審計模型）
- [ ] Agent Broker Dockerfile
- [ ] GitHub Actions CI（安全回歸測試骨架）

## Phase 2 ⏳ zh-TW 管理介面
- [ ] React + TypeScript + Tailwind 基礎
- [ ] 深色/淺色主題
- [ ] 儀表板頁面（服務健康）
- [ ] 用戶管理（調用 Admin API）
- [ ] 組織/集合管理
- [ ] 審計日誌查看
- [ ] Token 輪換/撤銷 UI

## Phase 3 ⏳ Agent Credential Workflow 深度整合
- [ ] Vaultwarden Admin API 實際呼叫
- [ ] 最小權限 collection 自動建立
- [ ] 每請求 scope 控制
- [ ] 負面測試自動化（CI + E2E）

## Phase 4 ⏳ EDGAR 整合
- [ ] EDGAR Auth OIDC SSO（auth.edgars.tools）
- [ ] EDGAR Mail SMTP（待 EDG2-91 修復）
- [ ] B2 加密備份驗證

## Phase 5 ⏳ Oracle 部署驗證
- [ ] Oracle Always Free 主機資格確認
- [ ] compose up + health check
- [ ] end-to-end 測試

## 部署阻斷點（blocker tracking）
| Blocker | 類型 | 狀態 |
|---------|------|------|
| Oracle A1 capacity | 免費主機資格 | ⏳ 待驗證 |
| EDGAR Mail SMTP | 依賴 EDG2-91 | ⏳ 待修 |
| B2 credentials | 憑證 | ⏳ 待填 |

## 已知上游未實現功能（不伪造）
- Bitwarden Public API（官方公開 API）
- Custom Roles（客戶端 UI 不開源）
- Passkey new-device protection
- Require SSO policy (client-side)
- Vault timeout policy (client-side)
- Export restriction policy (client-side)
