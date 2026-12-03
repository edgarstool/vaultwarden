export default function Dashboard() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">儀表板</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">Vaultwarden</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">等待連線測試</div>
        </div>
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">PostgreSQL</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">等待連線測試</div>
        </div>
        <div className="p-4 rounded-lg bg-[var(--card)] border border-[var(--border)]">
          <div className="text-sm text-[var(--text-secondary)]">Agent Broker</div>
          <div className="text-2xl font-bold mt-1">--</div>
          <div className="text-xs text-[var(--text-secondary)] mt-1">等待連線測試</div>
        </div>
      </div>
      <div className="mt-8 p-4 rounded-lg bg-[var(--bg-secondary)] border border-[var(--border)]">
        <div className="text-sm text-[var(--text-secondary)]">
          此頁面將在 Phase 2 完成時連接 Vaultwarden Admin API 顯示真實健康狀態。
        </div>
      </div>
    </div>
  )
}
