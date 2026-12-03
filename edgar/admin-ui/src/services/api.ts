// Vaultwarden Admin API client stub
// TODO: implement real calls in Phase 2
export const api = {
  async get<T>(path: string): Promise<T> {
    const res = await fetch(`/api${path}`, { headers: { 'Authorization': `Bearer ${localStorage.getItem('admin-token') || ''}` } })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  },
  async post<T>(path: string, body: unknown): Promise<T> {
    const res = await fetch(`/api${path}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
    if (!res.ok) throw new Error(`${res.status}`)
    return res.json()
  },
}
