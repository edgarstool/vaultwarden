# 分階段實施計畫
version: "0.4 (2026-12-06)"
status: in_progress
upstream_target: "1.37.5 (2026-11-01)"

## Phase 0 ✅ 上游基準同步
- [x] Fork edgarstool/vaultwarden 建立
- [x] 同步上游 1.37.5（commit 6ed6921）
- [x] Web-vault 升級至 v2026.10.1
- [x] 功能矩陣文件（docs/edgar/01-feature-matrix.md）

## Phase 1 ✅ 部署基礎設施（SQLite 單容器，已上線）
- [x] Docker Compose（Vaultwarden + SQLite；已移除 PostgreSQL、Redis、Agent Broker）
- [x] Oracle e2-01 部署配置（.env.example）與 https://vault.edgars.tools
- [x] 每晚 /data 備份 + 離站副本 + 還原腳本（BACKUP.sh / ROLLBACK.sh）
- [x] GitHub Actions CI（compose lint + 腳本語法檢查）
- Agent Broker 已依 2026-12-03「不另建 broker」決策移除，不再列入範圍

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
- [x] 本機 + Contabo 離站加密備份（age；不再用 B2 容器備份）

## Phase 5 ⏳ Oracle 部署驗證
- [ ] Oracle Always Free 主機資格確認
- [ ] compose up + health check
- [ ] end-to-end 測試

## 部署阻斷點（blocker tracking）
| Blocker | 類型 | 狀態 |
|---------|------|------|
| Oracle A1 capacity | 免費主機資格 | ✅ 改部署到既有 e2-01（2026-12-06） |
| EDGAR Mail SMTP | 依賴 EDG2-91 | ⏳ 待修 |

## 已知上游未實現功能（不伪造）
- Bitwarden Public API（官方公開 API）
- Custom Roles（客戶端 UI 不開源）
- Passkey new-device protection
- Require SSO policy (client-side)
- Vault timeout policy (client-side)
- Export restriction policy (client-side)
