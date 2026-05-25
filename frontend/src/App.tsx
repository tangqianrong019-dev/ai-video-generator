import { Routes, Route, Navigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import { getStoredUser, type User } from './api'
import Navbar from './components/Navbar'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import GeneratorPage from './pages/GeneratorPage'
import AdminPage from './pages/AdminPage'

export default function App() {
  const [user, setUser] = useState<User | null>(getStoredUser);

  // On mount, refresh user data from server to get latest is_admin
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token && !getStoredUser()?.is_admin) {
      fetch('/api/auth/me', { headers: { Authorization: 'Bearer ' + token } })
        .then(r => r.ok ? r.json() : null)
        .then(data => {
          if (data) {
            localStorage.setItem('user', JSON.stringify(data));
            setUser(data);
          }
        })
        .catch(() => {});
    }
  }, []);

  useEffect(() => {
    const onStorage = () => setUser(getStoredUser());
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);

  const handleAuthChange = () => setUser(getStoredUser());

  return (
    <div className="min-h-screen bg-gray-950">
      <Navbar user={user} onLogout={handleAuthChange} />
      <Routes>
        <Route path="/login" element={
          user ? <Navigate to="/" /> : <LoginPage onLogin={handleAuthChange} />
        } />
        <Route path="/register" element={
          user ? <Navigate to="/" /> : <RegisterPage onRegister={handleAuthChange} />
        } />
        <Route path="/admin" element={
          !user ? <Navigate to="/login" /> :
          !user.is_admin ? <Navigate to="/" /> :
          <AdminPage />
        } />
        <Route path="/" element={
          !user ? <Navigate to="/login" /> : <GeneratorPage />
        } />
      </Routes>
    </div>
  );
}
