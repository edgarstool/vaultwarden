export default function Users() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">用戶管理</h1>
      <div className="p-4 rounded-lg bg-[var(--bg-secondary)] border border-[var(--border)]">
        <p className="text-[var(--text-secondary)]">調用 GET /admin/users 顯示用戶列表</p>
      </div>
    </div>
  )
}
