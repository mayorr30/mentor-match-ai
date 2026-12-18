import React, { useEffect, useState } from 'react';
import { Sparkles, Users, UserCog, LogOut } from 'lucide-react';
import { api, clearToken, getToken } from './api/client';
import AuthPage from './components/AuthPage';
import MatchesTab from './components/MatchesTab';
import ProfileTab from './components/ProfileTab';

export default function App() {
  const [user, setUser] = useState(null);
  const [allSkills, setAllSkills] = useState([]);
  const [activeTab, setActiveTab] = useState('matches');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getSkills(), getToken() ? api.getMe() : Promise.resolve(null)])
      .then(([skills, me]) => {
        setAllSkills(skills);
        setUser(me);
      })
      .catch(() => clearToken())
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="min-h-screen flex items-center justify-center text-slate-500">Загрузка...</div>;
  if (!user) return <AuthPage onAuthSuccess={setUser} />;

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2 font-bold text-lg text-blue-900">
            <Sparkles className="w-5 h-5 text-teal-600" />
            <span>MentorMatch AI</span>
          </div>
          <nav className="flex gap-2">
            <button
              onClick={() => setActiveTab('matches')}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium ${
                activeTab === 'matches' ? 'bg-blue-900 text-white' : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              <Users className="w-4 h-4" /> Подбор пар
            </button>
            <button
              onClick={() => setActiveTab('profile')}
              className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-sm font-medium ${
                activeTab === 'profile' ? 'bg-blue-900 text-white' : 'text-slate-600 hover:bg-slate-100'
              }`}
            >
              <UserCog className="w-4 h-4" /> Моя анкета и ML-теги
            </button>
          </nav>
          <div className="flex items-center gap-3">
            <div className="text-right hidden sm:block">
              <div className="text-xs font-semibold text-slate-900">{user.full_name}</div>
              <div className="text-[11px] text-slate-500">{user.role === 'mentor' ? 'Ментор' : 'Менти'}</div>
            </div>
            <button
              onClick={() => { clearToken(); setUser(null); }}
              className="p-2 text-slate-400 hover:text-red-600 rounded-lg hover:bg-slate-100"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>
      <main className="flex-1 p-4 sm:p-6">
        {activeTab === 'matches' ? (
          <MatchesTab user={user} allSkills={allSkills} />
        ) : (
          <ProfileTab user={user} allSkills={allSkills} onUserUpdated={setUser} />
        )}
      </main>
    </div>
  );
}
