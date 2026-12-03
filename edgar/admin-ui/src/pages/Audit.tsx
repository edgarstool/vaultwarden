export default function Audit() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">審計日誌</h1>
      <div className="p-4 rounded-lg bg-[var(--bg-secondary)] border border-[var(--border)]">
        <p className="text-[var(--text-secondary)]">調用 GET /admin/events 顯示審計 trail</p>
      </div>
    </div>
  )
}
