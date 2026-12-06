export default function Dashboard() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">儀表板</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">Vaultwarden /alive</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">等待連線測試</div>
        </div>
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">註冊（SIGNUPS_ALLOWED）</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">主機只讀檢查，必須為 false</div>
        </div>
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">最近備份</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">本機 + Contabo 離站副本</div>
        </div>
      </div>
      <div className="mt-8 p-4 rounded-lg bg-[var(--bg-secondary)] border border-[var(--border)]">
        <div className="text-sm text-[var(--text-secondary)]">
          此頁面將在後續完成時連接 Vaultwarden Admin API 顯示真實健康狀態。正式部署是 SQLite 單容器，沒有 PostgreSQL、Redis 或 Agent Broker。
        </div>
      </div>
    </div>
  )
}
