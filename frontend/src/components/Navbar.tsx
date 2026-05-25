import { Link } from 'react-router-dom'
import { logout, type User } from '../api'

interface Props {
  user: User | null;
  onLogout: () => void;
}

export default function Navbar({ user, onLogout }: Props) {
  const handleLogout = () => {
    logout();
    onLogout();
  };

  return (
    <nav className="border-b border-gray-800 bg-gray-900/80 backdrop-blur-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 text-lg font-bold">
          <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center text-sm">AI</span>
          <span className="bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">视频生成</span>
        </Link>

        {user && (
          <div className="flex items-center gap-4 text-sm">
            <Link to="/" className="text-gray-300 hover:text-white transition-colors">工作台</Link>
            {user.is_admin && (
              <Link to="/admin" className="text-yellow-400 hover:text-yellow-300 transition-colors">管理后台</Link>
            )}
            <span className="text-gray-500">|</span>
            <span className="text-gray-400">
              {user.username}
              {user.is_admin && <span className="ml-1 text-xs text-yellow-500">(管理员)</span>}
            </span>
            <button onClick={handleLogout} className="text-gray-400 hover:text-red-400 transition-colors">退出</button>
          </div>
        )}
      </div>
    </nav>
  );
}
