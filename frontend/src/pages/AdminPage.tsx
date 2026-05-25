import { useState, useEffect } from 'react'
import { adminGetVideos, adminGetUsers, type VideoTask, type User } from '../api'

export default function AdminPage() {
  const [tab, setTab] = useState<'videos' | 'users'>('videos');
  const [videos, setVideos] = useState<VideoTask[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        if (tab === 'videos') setVideos(await adminGetVideos());
        else setUsers(await adminGetUsers());
      } catch {
        alert('加载失败，请确认你有管理员权限');
      } finally {
        setLoading(false);
      }
    })();
  }, [tab]);

  const statusLabel = (s: string) =>
    s === 'completed' ? '已完成' : s === 'processing' ? '生成中' : s === 'pending' ? '等待中' : s;

  const timeStr = (t: string) => new Date(t).toLocaleString('zh-CN');

  return (
    <div className="max-w-7xl mx-auto p-4 lg:p-6">
      <h1 className="text-2xl font-bold mb-6 flex items-center gap-2">
        <span className="w-1.5 h-7 rounded-full bg-yellow-500" />
        管理后台
      </h1>

      {/* Tabs */}
      <div className="flex gap-1 mb-6 bg-gray-800/50 rounded-xl p-1 w-fit">
        <button
          onClick={() => setTab('videos')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all cursor-pointer ${
            tab === 'videos' ? 'bg-purple-500/30 text-white' : 'text-gray-400 hover:text-white'
          }`}
        >
          视频管理
        </button>
        <button
          onClick={() => setTab('users')}
          className={`px-5 py-2 rounded-lg text-sm font-medium transition-all cursor-pointer ${
            tab === 'users' ? 'bg-purple-500/30 text-white' : 'text-gray-400 hover:text-white'
          }`}
        >
          用户管理
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12 text-gray-500">加载中...</div>
      ) : tab === 'videos' ? (
        /* Videos table */
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-left text-gray-400">
                <th className="py-3 px-4">ID</th>
                <th className="py-3 px-4">用户ID</th>
                <th className="py-3 px-4">提示词</th>
                <th className="py-3 px-4">风格</th>
                <th className="py-3 px-4">分辨率</th>
                <th className="py-3 px-4">时长</th>
                <th className="py-3 px-4">状态</th>
                <th className="py-3 px-4">创建时间</th>
              </tr>
            </thead>
            <tbody>
              {videos.length === 0 ? (
                <tr><td colSpan={8} className="py-12 text-center text-gray-600">暂无视频数据</td></tr>
              ) : (
                videos.map(v => (
                  <tr key={v.id} className="border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors">
                    <td className="py-3 px-4 text-gray-400 font-mono">#{v.id}</td>
                    <td className="py-3 px-4">{v.user_id}</td>
                    <td className="py-3 px-4 max-w-[200px] truncate" title={v.prompt}>{v.prompt || '-'}</td>
                    <td className="py-3 px-4">{v.style}</td>
                    <td className="py-3 px-4 text-gray-400">{v.width}x{v.height}</td>
                    <td className="py-3 px-4">{v.duration}s</td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-xs ${
                        v.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                        v.status === 'processing' ? 'bg-yellow-500/20 text-yellow-400' :
                        v.status === 'failed' ? 'bg-red-500/20 text-red-400' : 'bg-gray-500/20 text-gray-400'
                      }`}>{statusLabel(v.status)}</span>
                    </td>
                    <td className="py-3 px-4 text-gray-500 text-xs">{timeStr(v.created_at)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      ) : (
        /* Users table */
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-800 text-left text-gray-400">
                <th className="py-3 px-4">ID</th>
                <th className="py-3 px-4">用户名</th>
                <th className="py-3 px-4">邮箱</th>
                <th className="py-3 px-4">角色</th>
                <th className="py-3 px-4">注册时间</th>
              </tr>
            </thead>
            <tbody>
              {users.length === 0 ? (
                <tr><td colSpan={5} className="py-12 text-center text-gray-600">暂无用户数据</td></tr>
              ) : (
                users.map(u => (
                  <tr key={u.id} className="border-b border-gray-800/50 hover:bg-gray-800/30 transition-colors">
                    <td className="py-3 px-4 text-gray-400 font-mono">#{u.id}</td>
                    <td className="py-3 px-4 font-medium">{u.username}</td>
                    <td className="py-3 px-4 text-gray-400">{u.email}</td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-xs ${
                        u.is_admin ? 'bg-yellow-500/20 text-yellow-400' : 'bg-gray-500/20 text-gray-400'
                      }`}>{u.is_admin ? '管理员' : '用户'}</span>
                    </td>
                    <td className="py-3 px-4 text-gray-500 text-xs">{timeStr(u.created_at)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
