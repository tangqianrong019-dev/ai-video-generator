const BASE = '';

interface User {
  id: number;
  username: string;
  email: string;
  is_admin: boolean;
  created_at: string;
}

interface VideoTask {
  id: number;
  user_id: number;
  prompt: string;
  style: string;
  width: number;
  height: number;
  duration: number;
  status: string;
  video_url: string;
  created_at: string;
}

function token(): string | null {
  return localStorage.getItem('token');
}

function headers(): Record<string, string> {
  const h: Record<string, string> = { 'Content-Type': 'application/json' };
  const t = token();
  if (t) h['Authorization'] = `Bearer ${t}`;
  return h;
}

export async function register(username: string, email: string, password: string) {
  const res = await fetch(`${BASE}/api/auth/register`, {
    method: 'POST', headers: headers(),
    body: JSON.stringify({ username, email, password }),
  });
  if (!res.ok) throw new Error((await res.json()).detail);
  const data = await res.json();
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify(data.user));
  return data;
}

export async function login(username: string, password: string) {
  const res = await fetch(`${BASE}/api/auth/login`, {
    method: 'POST', headers: headers(),
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) throw new Error((await res.json()).detail);
  const data = await res.json();
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify(data.user));
  return data;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

export function getStoredUser(): User | null {
  try { return JSON.parse(localStorage.getItem('user') || ''); } catch { return null; }
}

export function isAdmin(): boolean {
  return getStoredUser()?.is_admin ?? false;
}

export async function generateVideo(data: {
  prompt: string; style: string; width: number; height: number; duration: number;
}): Promise<VideoTask> {
  const res = await fetch(`${BASE}/api/videos/generate`, {
    method: 'POST', headers: headers(),
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error((await res.json()).detail);
  return res.json();
}

export async function generateVideoV2(data: {
  topic: string; style: string; width: number; height: number; duration?: number;
}): Promise<VideoTask> {
  const res = await fetch(`${BASE}/api/videos/generate-v2`, {
    method: 'POST', headers: headers(),
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error((await res.json()).detail);
  return res.json();
}

export async function getMyVideos(): Promise<VideoTask[]> {
  const res = await fetch(`${BASE}/api/videos`, { headers: headers() });
  if (!res.ok) throw new Error('Failed to fetch videos');
  return res.json();
}

export async function getVideo(id: number): Promise<VideoTask> {
  const res = await fetch(`${BASE}/api/videos/${id}`, { headers: headers() });
  if (!res.ok) throw new Error('Failed to fetch video');
  return res.json();
}

export async function adminGetVideos(): Promise<VideoTask[]> {
  const res = await fetch(`${BASE}/admin/videos`, { headers: headers() });
  if (!res.ok) throw new Error('Failed to fetch videos');
  return res.json();
}

export async function adminGetUsers(): Promise<User[]> {
  const res = await fetch(`${BASE}/admin/users`, { headers: headers() });
  if (!res.ok) throw new Error('Failed to fetch users');
  return res.json();
}

export type { User, VideoTask };
