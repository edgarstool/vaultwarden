import { Routes, Route, NavLink, Navigate } from 'react-router-dom'
import { LayoutDashboard, Users, Building2, FolderOpen, ScrollText, Settings, Bot, Moon, Sun } from 'lucide-react'
import { useState, useEffect } from 'react'
import Dashboard from './pages/Dashboard'
import UsersPage from './pages/Users'
import OrgsPage from './pages/Organizations'
import CollectionsPage from './pages/Collections'
import AuditPage from './pages/Audit'
import SettingsPage from './pages/Settings'
import AgentsPage from './pages/Agents'

const navItems = [
  { to: '/admin', icon: LayoutDashboard, label: '儀表板', end: true },
  { to: '/admin/users', icon: Users, label: '用戶' },
  { to: '/admin/organizations', icon: Building2, label: '組織' },
  { to: '/admin/collections', icon: FolderOpen, label: '集合' },
  { to: '/admin/audit', icon: ScrollText, label: '審計' },
  { to: '/admin/agents', icon: Bot, label: 'Agent' },
  { to: '/admin/settings', icon: Settings, label: '設定' },
]

export default function App() {
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    if (typeof window !== 'undefined') {
      return (localStorage.getItem('theme') as 'dark' | 'light') || 'dark'
    }
    return 'dark'
  })

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  const toggleTheme = () => setTheme(t => t === 'dark' ? 'light' : 'dark')

  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      {/* Top bar */}
      <header className="h-14 border-b border-[var(--border)] bg-[var(--bg-secondary)] flex items-center px-4 justify-between">
        <div className="flex items-center gap-3">
          <span className="text-lg font-bold text-[var(--text-primary)]">EDGAR Vaultwarden</span>
          <span className="text-xs px-2 py-0.5 rounded bg-[var(--bg-tertiary)] text-[var(--text-secondary)]">管理介面</span>
        </div>
        <button onClick={toggleTheme} className="p-2 rounded hover:bg-[var(--bg-tertiary)] transition-colors" title="切換主題">
          {theme === 'dark' ? <Sun size={18} className="text-[var(--text-primary)]" /> : <Moon size={18} className="text-[var(--text-primary)]" />}
        </button>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <nav className="w-56 min-h-[calc(100vh-56px)] border-r border-[var(--border)] bg-[var(--bg-secondary)] p-3 space-y-1">
          {navItems.map(({ to, icon: Icon, label, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-2 px-3 py-2 rounded text-sm transition-colors ${
                  isActive
                    ? 'bg-[var(--accent)] text-white'
                    : 'text-[var(--text-secondary)] hover:bg-[var(--bg-tertiary)] hover:text-[var(--text-primary)]'
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* Main */}
        <main className="flex-1 p-6">
          <Routes>
            <Route path="/admin" element={<Dashboard />} />
            <Route path="/admin/users" element={<UsersPage />} />
            <Route path="/admin/organizations" element={<OrgsPage />} />
            <Route path="/admin/collections" element={<CollectionsPage />} />
            <Route path="/admin/audit" element={<AuditPage />} />
            <Route path="/admin/settings" element={<SettingsPage />} />
            <Route path="/admin/agents" element={<AgentsPage />} />
            <Route path="*" element={<Navigate to="/admin" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
