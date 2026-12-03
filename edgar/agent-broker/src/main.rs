// EDGAR Agent Broker
// 為 Hermes 等 authorized agents 建立最小權限 Vaultwarden 身分
//
// 核心原則：
//   1. 每個 agent 使用獨立的 Vaultwarden API Key
//   2. Scope = 單一 collection，無 master password
//   3. 審計日誌不含任何 vault 內容
//   4. 支持輪換 / 撤銷 / 負面測試
//
// API:
//   POST /v1/agents          — 建立新 agent 身分
//   GET  /v1/agents/:id      — 查詢 agent 狀態（不含 secret）
//   POST /v1/agents/:id/rotate — 輪換 token
//   POST /v1/agents/:id/revoke  — 撤銷 token
//   DELETE /v1/agents/:id    — 刪除 agent 身分
//   GET  /v1/agents/:id/audit  — 查詢審計日誌
//   POST /v1/test/negative    — 負面測試：越權請求應返回 403
//   GET  /health             — 健康檢查

#![allow(unused_variables)]
#![allow(dead_code)]

use std::collections::HashMap;
use std::sync::Mutex;

use chrono::{DateTime, Utc};
use rocket::serde::{Deserialize, Serialize};
use rocket::serde::json::{Json, Value, json};
use rocket::{get, post, delete, routes, State, Route};
use tracing::{info, warn, error};

// ─── 資料模型 ─────────────────────────────────────────

/// Agent 身分（不含 secret，可安全回傳）
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentIdentity {
    pub id: String,
    pub name: String,          // e.g. "hermes-default"
    pub collection_id: String, // Vaultwarden collection UUID
    pub collection_name: String,
    pub created_at: DateTime<Utc>,
    pub last_rotated_at: DateTime<Utc>,
    pub status: AgentStatus,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum AgentStatus {
    Active,
    Revoked,
    Deleted,
}

/// 建立請求（由 agent owner 提交）
#[derive(Debug, Deserialize)]
pub struct CreateAgentRequest {
    pub name: String,
    pub collection_name: String,
    pub description: Option<String>,
}

/// Token 輪換請求
#[derive(Debug, Deserialize)]
pub struct RotateRequest {
    pub reason: Option<String>,
}

/// 審計事件
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AuditEvent {
    pub timestamp: DateTime<Utc>,
    pub agent_id: String,
    pub action: AuditAction,
    pub result: AuditResult,
    pub detail: Option<String>,
    // 注意：不包含 vault 內容、不包含 master password
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum AuditAction {
    Create,
    Rotate,
    Revoke,
    Delete,
    AccessGranted,
    AccessDenied,
    NegativeTest,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub enum AuditResult {
    Success,
    Failure,
}

/// 健康檢查回應
#[derive(Debug, Serialize)]
pub struct HealthResponse {
    pub status: &'static str,
    pub version: &'static str,
    pub vw_connection: bool,
    pub broker_db: bool,
}

// ─── 狀態（實作用 Mutex 保護；production 換成 PostgreSQL） ─────────────

type AgentStore = Mutex<HashMap<String, AgentIdentity>>;
type AuditStore = Mutex<Vec<AuditEvent>>;

// ─── 路由 ─────────────────────────────────────────────

/// POST /v1/agents — 建立新 agent 身分
///
/// 流程：
///   1. 在 Vaultwarden 建立新用戶（random password，由 broker 保管）
///   2. 建立專用 collection
///   3. 授予 collection 的 manage 權限
///   4. 生成 API Key
///   5. 回傳 AgentIdentity + API Key（一次性）
///
/// ⚠️ Secret 僅回傳一次，client 必須自行安全保存
#[post("/v1/agents", format = "json", data = "<req>")]
pub fn create_agent(
    req: Json<CreateAgentRequest>,
    vw_admin_token: &State<String>,
    agents: &State<AgentStore>,
    audit: &State<AuditStore>,
) -> Json<Value> {
    let agent_id = uuid::Uuid::new_v4().to_string();
    let now = Utc::now();

    // TODO: 實作 Vaultwarden Admin API 呼叫
    // POST /admin/users (create user with random password)
    // POST /admin/collections (create collection)
    // POST /admin/users/{id}/collections (grant access)

    let identity = AgentIdentity {
        id: agent_id.clone(),
        name: req.name.clone(),
        collection_id: "TBD".to_string(),
        collection_name: req.collection_name.clone(),
        created_at: now,
        last_rotated_at: now,
        status: AgentStatus::Active,
    };

    agents.lock().unwrap().insert(agent_id.clone(), identity.clone());

    audit.lock().unwrap().push(AuditEvent {
        timestamp: now,
        agent_id: agent_id.clone(),
        action: AuditAction::Create,
        result: AuditResult::Success,
        detail: Some(format!("agent={}", req.name)),
    });

    info!("Created agent: {} ({})", req.name, agent_id);

    Json(json!({
        "id": identity.id,
        "name": identity.name,
        "collection_name": identity.collection_name,
        "status": identity.status,
        "created_at": identity.created_at,
        "api_key": "TBD-real-key-after-vw-integration",  // 一次性回傳
        "note": "Save this key securely — it will not be shown again"
    }))
}

/// GET /v1/agents/:id — 查詢 agent 狀態（不含 secret）
#[get("/v1/agents/<id>")]
pub fn get_agent(
    id: &str,
    agents: &State<AgentStore>,
    audit: &State<AuditStore>,
) -> Json<Value> {
    match agents.lock().unwrap().get(id) {
        Some(agent) => {
            audit.lock().unwrap().push(AuditEvent {
                timestamp: Utc::now(),
                agent_id: id.to_string(),
                action: AuditAction::AccessGranted,
                result: AuditResult::Success,
                detail: Some("get_agent".to_string()),
            });
            Json(json!({
                "id": agent.id,
                "name": agent.name,
                "collection_name": agent.collection_name,
                "status": agent.status,
                "created_at": agent.created_at,
                "last_rotated_at": agent.last_rotated_at,
                "secret_included": false,  // 明確標示不含 secret
            }))
        }
        None => {
            Json(json!({"error": "agent not found", "id": id}))
        }
    }
}

/// POST /v1/agents/:id/rotate — 輪換 token
#[post("/v1/agents/<id>/rotate", format = "json", data = "<req>")]
pub fn rotate_agent(
    id: &str,
    req: Json<RotateRequest>,
    agents: &State<AgentStore>,
    audit: &State<AuditStore>,
) -> Json<Value> {
    match agents.lock().unwrap().get_mut(id) {
        Some(agent) => {
            if agent.status != AgentStatus::Active {
                return Json(json!({"error": "agent is not active", "status": ?agent.status}));
            }
            agent.last_rotated_at = Utc::now();
            audit.lock().unwrap().push(AuditEvent {
                timestamp: Utc::now(),
                agent_id: id.to_string(),
                action: AuditAction::Rotate,
                result: AuditResult::Success,
                detail: req.reason.clone(),
            });
            info!("Rotated token for agent: {} ({})", agent.name, id);
            Json(json!({
                "id": agent.id,
                "name": agent.name,
                "new_api_key": "TBD-real-key-after-vw-integration",
                "rotated_at": agent.last_rotated_at,
                "note": "Save this key securely — old key is immediately invalidated"
            }))
        }
        None => Json(json!({"error": "agent not found"})),
    }
}

/// POST /v1/agents/:id/revoke — 撤銷 token（可 restoring by rotate）
#[post("/v1/agents/<id>/revoke")]
pub fn revoke_agent(
    id: &str,
    agents: &State<AgentStore>,
    audit: &State<AuditStore>,
) -> Json<Value> {
    match agents.lock().unwrap().get_mut(id) {
        Some(agent) => {
            agent.status = AgentStatus::Revoked;
            audit.lock().unwrap().push(AuditEvent {
                timestamp: Utc::now(),
                agent_id: id.to_string(),
                action: AuditAction::Revoke,
                result: AuditResult::Success,
                detail: Some("revoked by admin".to_string()),
            });
            warn!("Revoked agent token: {} ({})", agent.name, id);
            Json(json!({"id": agent.id, "name": agent.name, "status": "revoked"}))
        }
        None => Json(json!({"error": "agent not found"})),
    }
}

/// DELETE /v1/agents/:id — 刪除 agent 身分（不可恢復）
#[delete("/v1/agents/<id>")]
pub fn delete_agent(
    id: &str,
    agents: &State<AgentStore>,
    audit: &State<AuditStore>,
) -> Json<Value> {
    match agents.lock().unwrap().remove(id) {
        Some(agent) => {
            audit.lock().unwrap().push(AuditEvent {
                timestamp: Utc::now(),
                agent_id: id.to_string(),
                action: AuditAction::Delete,
                result: AuditResult::Success,
                detail: Some("deleted by admin".to_string()),
            });
            Json(json!({"id": agent.id, "name": agent.name, "deleted": true}))
        }
        None => Json(json!({"error": "agent not found"})),
    }
}

/// GET /v1/agents/:id/audit — 查詢審計日誌
#[get("/v1/agents/<id>/audit")]
pub fn get_audit(
    id: &str,
    audit: &State<AuditStore>,
) -> Json<Vec<AuditEvent>> {
    let events: Vec<AuditEvent> = audit
        .lock()
        .unwrap()
        .iter()
        .filter(|e| e.agent_id == id)
        .cloned()
        .collect();
    Json(events)
}

/// POST /v1/test/negative — 負面測試：越權請求應返回 403
///
/// 驗證：agent A 的 token 不能訪問 agent B 的 collection
#[post("/v1/test/negative", format = "json")]
pub fn negative_test() -> Json<Value> {
    // TODO: 實作具體的越權測試
    // 1. 建立 agent_a，建立 agent_b 的 collection
    // 2. 用 agent_a 的 token 嘗試訪問 agent_b 的 collection
    // 3. 期望 403
    Json(json!({
        "status": "not_implemented",
        "note": "Run after Vaultwarden integration is complete",
        "expected_behavior": "agent_a token MUST NOT access agent_b collection → HTTP 403"
    }))
}

/// GET /health — 健康檢查
#[get("/health")]
pub fn health() -> Json<HealthResponse> {
    Json(HealthResponse {
        status: "ok",
        version: env!("CARGO_PKG_VERSION"),
        vw_connection: false, // TODO: 實作實際 ping
        broker_db: true,      // SQLite in-memory 預設 OK
    })
}

// ─── Main ─────────────────────────────────────────────

#[launch]
fn rocket() -> _ {
    tracing_subscriber::fmt()
        .with_env_filter("edgar_agent_broker=warn,rocket=warn")
        .init();

    let agents: AgentStore = Mutex::new(HashMap::new());
    let audit: AuditStore = Mutex::new(Vec::new());

    info!("EDGAR Agent Broker starting v{}", env!("CARGO_PKG_VERSION"));

    rocket::build()
        .manage(agents)
        .manage(audit)
        .manage("TBD".to_string()) // VW_ADMIN_TOKEN placeholder
        .mount("/", routes![
            create_agent,
            get_agent,
            rotate_agent,
            revoke_agent,
            delete_agent,
            get_audit,
            negative_test,
            health,
        ])
        .mount("/metrics", rocket_health::routes()) // TODO: add metrics
}
