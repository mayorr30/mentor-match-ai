import React, { useEffect, useState } from 'react';
import { Sparkles, UserCheck, LogIn, UserPlus } from 'lucide-react';
import { api, setToken } from '../api/client';

export default function AuthPage({ onAuthSuccess }) {
  const [isRegister, setIsRegister] = useState(false);
  const [demoUsers, setDemoUsers] = useState([]);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    email: '', password: '', full_name: '', role: 'mentee', goal: 'Трудоустройство', timezone_offset: 3, bio: '',
  });

  useEffect(() => {
    api.getDemoUsers().then(setDemoUsers).catch(() => {});
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const res = isRegister
        ? await api.register({ ...form, timezone_offset: Number(form.timezone_offset) })
        : await api.login(form.email, form.password);
      setToken(res.access_token);
      onAuthSuccess(res.user);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDemo = async (id) => {
    try {
      const res = await api.demoLogin(id);
      setToken(res.access_token);
      onAuthSuccess(res.user);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-100">
      <div className="max-w-4xl w-full grid md:grid-cols-2 bg-white rounded-2xl shadow-lg border border-slate-200 overflow-hidden">
        <div className="p-8">
          <div className="flex items-center gap-2 text-blue-900 font-bold text-xl mb-6">
            <Sparkles className="w-6 h-6 text-teal-600" />
            <span>MentorMatch AI</span>
          </div>
          <div className="flex gap-2 mb-5 bg-slate-100 p-1 rounded-lg">
            <button type="button" onClick={() => setIsRegister(false)} className={`flex-1 py-1.5 text-sm font-medium rounded ${!isRegister ? 'bg-white shadow text-blue-900' : 'text-slate-600'}`}>Вход</button>
            <button type="button" onClick={() => setIsRegister(true)} className={`flex-1 py-1.5 text-sm font-medium rounded ${isRegister ? 'bg-white shadow text-blue-900' : 'text-slate-600'}`}>Регистрация</button>
          </div>
          {error && <div className="mb-3 p-2.5 rounded bg-red-50 text-red-700 text-xs border border-red-200">{error}</div>}
          <form onSubmit={handleSubmit} className="space-y-3">
            {isRegister && (
              <>
                <input required placeholder="Имя и фамилия" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="w-full px-3 py-2 border rounded-lg text-sm" />
                <div className="grid grid-cols-2 gap-2">
                  <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} className="px-3 py-2 border rounded-lg text-sm bg-white">
                    <option value="mentee">Менти</option>
                    <option value="mentor">Ментор</option>
                  </select>
                  <input type="number" min="-12" max="14" value={form.timezone_offset} onChange={(e) => setForm({ ...form, timezone_offset: e.target.value })} className="px-3 py-2 border rounded-lg text-sm" placeholder="UTC (+3)" />
                </div>
              </>
            )}
            <input required type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full px-3 py-2 border rounded-lg text-sm" />
            <input required type="password" placeholder="Пароль" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} className="w-full px-3 py-2 border rounded-lg text-sm" />
            <button type="submit" className="w-full py-2.5 bg-blue-900 hover:bg-blue-800 text-white font-medium rounded-lg text-sm flex items-center justify-center gap-2">
              {isRegister ? <UserPlus className="w-4 h-4" /> : <LogIn className="w-4 h-4" />}
              {isRegister ? 'Создать профиль' : 'Войти'}
            </button>
          </form>
        </div>

        <div className="bg-slate-900 text-white p-8">
          <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-teal-500/20 text-teal-300 text-xs mb-3">
            <UserCheck className="w-3.5 h-3.5" /> Демо-вход (80 профилей в БД)
          </div>
          <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
            {demoUsers.map((u) => (
              <button key={u.id} onClick={() => handleDemo(u.id)} className="w-full text-left p-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 flex items-center justify-between">
                <div>
                  <div className="text-sm font-medium">{u.full_name}</div>
                  <div className="text-xs text-slate-400">{u.goal} • UTC+{u.timezone_offset}</div>
                </div>
                <span className={`px-2 py-0.5 rounded text-[11px] ${u.role === 'mentor' ? 'bg-blue-500/20 text-blue-300' : 'bg-teal-500/20 text-teal-300'}`}>
                  {u.role === 'mentor' ? 'Ментор' : 'Менти'}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
