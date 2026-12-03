# EDGAR Vaultwarden · 上游功能矩陣（1.37.5 基準）

> 目標版本：上游 1.37.5（2026-11-01），web-vault v2026.10.1  
> 當前 fork 狀態：web-vault v2026.4.1（lagging），無自定義業務邏輯  
> 部署目標：Oracle Always Free Ampere A1（待驗證可用容量）

## A. 上游完整功能矩陣（1.37.5）

### A1 核心密碼庫
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| 個人密碼庫 (Personal Vault) | ✅ 完整 | 無 | 資料夾、收藏、搜尋、重新整理 |
| 密碼庫匯入/匯出 | ✅ 完整 | 無 | Bitwarden/LastPass/1Password 格式 |
| 檔案附件 | ✅ 完整 | 無 | 附配額控管 |
| Bitwarden Send | ✅ 完整 | 無 | 文字/檔案分享，有時效性 |
| 網站圖示 (Favicon) | ✅ 完整 | 無 | 快取到 icon_cache |
| 個人 API Key | ✅ 完整 | 無 | /access-token |
| 垃圾桶 (Trash) | ✅ 完整 | 無 | 自動刪除可設定 |
| Master password re-prompt | ✅ 完整 | 無 | 無需重登即可再次驗證主密碼 |
| TOTP Authenticator | ✅ 完整 | 無 | 內建 TOTP 產生器 |

### A2 組織 (Organizations)
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| 組織密碼庫 | ✅ 完整 | 待整合 EDGAR org | 集合、角色、群組 |
| Collections 集合 | ✅ 完整 | 待整合 | 訪問控制清單 |
| 成員角色 | ✅ 完整 | 待整合 | Owner/Admin/Manager/Custom |
| 群組 (Groups) | ✅ 完整 | 待整合 | 集合 + 成員批量指派 |
| 密碼共享 | ✅ 完整 | 待整合 | 跨用戶/組織 |
| 事件日誌 (Event Logs) | ✅ 完整 | 待整合 | 審計 trail |
| Admin Password Reset | ✅ 完整 | 待整合 | 管理員重置用戶密碼 |
| Directory Connector | ⚠️ 部分 | 不適用 | 僅 Bitwarden DC，需外部 sync |
| 組織政策 (Policies) | ✅ 15+ | 待整合 | 見下方 B2 |

### A3 雙因素認證 (2FA)
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| Authenticator (TOTP) | ✅ | 無 | Google/Microsoft Authenticator |
| Email 2FA | ✅ | 整合 EDGAR Mail | 驗證碼寄信 |
| FIDO2 WebAuthn | ✅ | 無 | YubiKey/Nitrokey/Solokey |
| Duo Security | ✅ | 待配置 | 需 Duo 帳號 |
| YubiKey OTP | ✅ | 無 | 需 YubiKey |

### A4 單一登入 (SSO)
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| OpenID Connect SSO | ✅ 完整 | 整合 EDGAR Auth | Keycloak/Auth0/Authentik 等 |
| SSO_ONLY 模式 | ✅ | 待確認 | 關閉 email/master password 登入 |

### A5 緊急訪問 (Emergency Access)
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| Emergency Access | ✅ | 整合 | 需 web-vault 2026.9.0+ |
| 新密碼載荷 | ✅ 1.37.5+ | 同步 | PR #7746/#7747 |

### A6 管理後台 (Admin Panel)
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| /admin 頁面 | ✅ | 無 | ADMIN_TOKEN 保護 |
| 用戶/組織列表 | ✅ | 待整合 zh-TW 介面 | |
| 邀請用戶 | ✅ | 無 | 即使關閉註冊也可 |
| 角色變更 | ✅ | 待整合 | |
| 停用/刪除用戶 | ✅ | 待整合 | |
| 診斷頁面 | ✅ | 無 | DNS/連線檢查 |
| 配置編輯 | ✅ | 無 | config.json |

### A7 Web 客戶端
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| 網頁版 Vault | ✅ v2026.4.1→v2026.10.1 | 待升級 | 當前 lagging |
| 桌面瀏覽器擴充 | ✅ | 無 | 官方 Bitwarden 擴充 |
| 行動 App | ✅ | 無 | iOS/Android 官方 App |
| CLI (bw) | ✅ | 待驗證 | Bitwarden CLI |
| 即時同步 (WebSocket) | ✅ | 無 | 預設開啟 |
| Push notifications | ✅ | 配置 Bitwarden push relay | 需安裝 ID/Key |

### A8 安全
| 功能 | 上游狀態 | edgarstool 改動 | 備註 |
|------|---------|-----------------|------|
| 端對端加密 | ✅ | **不得改動** | 上游加密層 |
| PBKDF2/KDF | ✅ | **不得改動** | |
| 審計日誌 | ✅ | 整合 Audit Log API | |
| 安全回歸測試 CI | ⚠️ | 建立 GitHub Actions | |

### A9 未實現（上游明確列出）
| 功能 | 狀態 | 說明 |
|------|------|------|
| Bitwarden Public API | ❌ 未實現 | 非核心，不可冒充 |
| 自定義角色 (Custom Roles) | ❌ 未實現 | 幾乎不會合併 |
| Require SSO policy | ⚠️ 部分 | 客戶端 UI 不開源 |
| Vault timeout policy | ⚠️ 部分 | 客戶端 UI 不開源 |
| 匯出限制策略 | ⚠️ 部分 | 客戶端 UI 不開源 |
| Passkey 新裝置保護 | ⚠️ 計劃中 | Issue #246 |

---

## B. EDGAR 自定義層（新增）

### B1 zh-TW 管理介面
| 功能 | 目標 | 實作方式 |
|------|------|---------|
| 深色/淺色主題 | ✅ | CSS 變數 + localStorage |
| 管理儀表板 | ✅ | 替代 /admin，zh-TW 介面 |
| 用戶管理 | ✅ | 調用 Vaultwarden Admin API |
| 組織/集合管理 | ✅ | 調用 Vaultwarden Org API |
| 邀請/SMTP | ⚠️ | 依賴 SMTP 配置 |
| 審計日誌查看 | ✅ | 調用事件 API |

### B2 EDGAR Agent 憑證工作流程
| 功能 | 目標 | 實作方式 |
|------|------|---------|
| 最小權限身分 | ✅ | 專用 Vaultwarden org + collection |
| 隔離金鑰 | ✅ | 每 Agent 獨立 API Key |
| 每請求範圍 | ✅ | Token scope = 單一 collection |
| 審計日誌 | ✅ | 不漏印 vault 內容 |
| 輪換/撤銷 | ✅ | Admin API + 審計 trail |
| 負面測試 | ✅ | 越權請求 → 403 驗證 |
| **無 master password** | ✅ | API Key / Client Secret |
| **無 vault contents in model ctx** | ✅ | 嚴格分離 |

### B3 EDGAR 整合
| 整合點 | 目標 | 說明 |
|--------|------|------|
| EDGAR Mail (SMTP) | ⚠️ 條件性 | Contabo 郵件棧尚未完全可用 |
| EDGAR Auth (SSO) | ✅ | 以 OIDC provider 方式整合 |
| B2 加密備份 | ✅ | 在配額內自動備份 |

### B4 部署
| 項目 | 目標 | 說明 |
|------|------|------|
| Oracle Always Free | 🔄 待驗證 | A1 Flex 2 OCPU / E2.1.Micro |
| Docker Compose | ✅ | 單一 compose 文件 |
| 升級/回滾 | ✅ | 版本釘選 + health check |
| CI 安全回歸 | ✅ | GitHub Actions |

---

## C. 能力矩陣摘要

| 能力 | 上游 | edgarstool | 部署 |
|------|------|-----------|------|
| Personal Vault | ✅ 1.37.5 | 🔄 待驗證 | 🔄 Oracle |
| Organizations | ✅ | 🔄 zh-TW UI | 🔄 |
| 2FA/MFA | ✅ | 🔄 EDGAR Mail整合 | 🔄 |
| SSO/OIDC | ✅ | 🔄 EDGAR Auth | 🔄 |
| Emergency Access | ✅ 1.37.5 | 🔄 | 🔄 |
| Send | ✅ | 🔄 | 🔄 |
| Attachments | ✅ | 🔄 B2備份 | 🔄 |
| Admin Panel | ✅ | 🔄 zh-TW UI | 🔄 |
| Agent Credentials | ❌ | 🔄 新建 | 🔄 |
| WebSocket Sync | ✅ | 無 | 🔄 |
| Push Notifications | ✅ | 配置 | 🔄 |
| B2 Backup | ❌ | 🔄 新建 | 🔄 |
| CI Security Tests | ⚠️ | 🔄 新建 | N/A |
