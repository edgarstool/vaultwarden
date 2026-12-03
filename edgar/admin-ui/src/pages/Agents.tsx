import { useState } from 'react'
import { Plus, RotateCw, Trash2, Ban, Eye } from 'lucide-react'

interface Agent {
  id: string
  name: string
  collection_name: string
  status: 'active' | 'revoked' | 'deleted'
  created_at: string
  last_rotated_at: string
}

const mockAgents: Agent[] = [
  {
    id: 'agent-001',
    name: 'hermes-default',
    collection_name: 'edgar-agent-default',
    status: 'active',
    created_at: '2026-12-03T09:00:00Z',
    last_rotated_at: '2026-12-03T09:00:00Z',
  },
]

export default function Agents() {
  const [agents, setAgents] = useState<Agent[]>(mockAgents)

  const rotate = (id: string) => {
    setAgents(prev => prev.map(a => a.id === id ? { ...a, last_rotated_at: new Date().toISOString() } : a))
  }
  const revoke = (id: string) => {
    setAgents(prev => prev.map(a => a.id === id ? { ...a, status: 'revoked' as const } : a))
  }
  const deleteAgent = (id: string) => {
    setAgents(prev => prev.map(a => a.id === id ? { ...a, status: 'deleted' as const } : a))
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Agent 憑證管理</h1>
        <button className="flex items-center gap-2 px-4 py-2 bg-[var(--accent)] text-white rounded hover:opacity-90">
          <Plus size={16} /> 新增 Agent
        </button>
      </div>

      <div className="overflow-x-auto rounded-lg border border-[var(--border)]">
        <table className="w-full text-sm">
          <thead className="bg-[var(--bg-tertiary)]">
            <tr>
              <th className="text-left p-3">名稱</th>
              <th className="text-left p-3">Collection</th>
              <th className="text-left p-3">狀態</th>
              <th className="text-left p-3">建立時間</th>
              <th className="text-left p-3">最後輪換</th>
              <th className="text-right p-3">操作</th>
            </tr>
          </thead>
          <tbody>
            {agents.map(agent => (
              <tr key={agent.id} className="border-t border-[var(--border)]">
                <td className="p-3 font-medium">{agent.name}</td>
                <td className="p-3 text-[var(--text-secondary)]">{agent.collection_name}</td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded text-xs ${
                    agent.status === 'active' ? 'bg-green-500/20 text-green-400' :
                    agent.status === 'revoked' ? 'bg-yellow-500/20 text-yellow-400' :
                    'bg-red-500/20 text-red-400'
                  }`}>{agent.status}</span>
                </td>
                <td className="p-3 text-[var(--text-secondary)]">{agent.created_at.slice(0, 16)}</td>
                <td className="p-3 text-[var(--text-secondary)]">{agent.last_rotated_at.slice(0, 16)}</td>
                <td className="p-3 text-right space-x-2">
                  <button onClick={() => rotate(agent.id)} className="p-1.5 hover:bg-[var(--bg-tertiary)] rounded" title="輪換">
                    <RotateCw size={14} />
                  </button>
                  <button onClick={() => revoke(agent.id)} className="p-1.5 hover:bg-[var(--bg-tertiary)] rounded text-yellow-500" title="撤銷">
                    <Ban size={14} />
                  </button>
                  <button onClick={() => deleteAgent(agent.id)} className="p-1.5 hover:bg-[var(--bg-tertiary)] rounded text-red-500" title="刪除">
                    <Trash2 size={14} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-4 text-sm text-[var(--text-secondary)]">
        ⚠️ 真實 API 整合待 Phase 3：實際建立 Vaultwarden 用戶 → 建立 collection → 生成 API Key → 審計日誌。
      </p>
    </div>
  )
}
