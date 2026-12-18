import React, { useState } from 'react';
import { Wand2, Plus, Trash2, Save, CheckCircle2 } from 'lucide-react';
import { api } from '../api/client';

const LEVELS = { 1: '1 — Новичок', 2: '2 — Junior', 3: '3 — Middle', 4: '4 — Senior' };
const GOALS = ['Трудоустройство', 'Пет-проект', 'Учёба', 'Смена стека'];

export default function ProfileTab({ user, allSkills, onUserUpdated }) {
  const [fullName, setFullName] = useState(user.full_name);
  const [goal, setGoal] = useState(user.goal);
  const [tz, setTz] = useState(user.timezone_offset);
  const [bio, setBio] = useState(user.bio);
  const [skills, setSkills] = useState(user.skills.map((s) => ({ skill_id: s.skill_id, level: s.level })));
  const [selectedId, setSelectedId] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [saved, setSaved] = useState(false);

  const skillMap = Object.fromEntries(allSkills.map((s) => [s.id, s]));

  const handleSuggest = async () => {
    if (bio.trim().length < 3) return;
    const res = await api.suggestSkills(bio);
    setSuggestions(res);
  };

  const addSkill = (id) => {
    const num = Number(id);
    if (num && !skills.some((s) => s.skill_id === num)) {
      setSkills([...skills, { skill_id: num, level: user.role === 'mentor' ? 3 : 1 }]);
    }
  };

  const handleSave = async (e) => {
    e.preventDefault();
    const updated = await api.updateMe({ full_name: fullName, goal, timezone_offset: Number(tz), bio, skills });
    onUserUpdated(updated);
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <form onSubmit={handleSave} className="max-w-3xl mx-auto space-y-5">
      <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold">Анкета профиля ({user.role === 'mentor' ? 'Ментор' : 'Менти'})</h2>
        <div className="grid md:grid-cols-3 gap-3">
          <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="px-3 py-2 border rounded-lg text-sm" placeholder="Имя" />
          <select value={goal} onChange={(e) => setGoal(e.target.value)} className="px-3 py-2 border rounded-lg text-sm bg-white">
            {GOALS.map((g) => <option key={g} value={g}>{g}</option>)}
          </select>
          <input type="number" min="-12" max="14" value={tz} onChange={(e) => setTz(e.target.value)} className="px-3 py-2 border rounded-lg text-sm" />
        </div>

        <div>
          <div className="flex justify-between items-center mb-1.5">
            <span className="text-xs text-slate-600">О себе (используется для ML-автотегов TF-IDF):</span>
            <button type="button" onClick={handleSuggest} className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-teal-600 hover:bg-teal-700 text-white text-xs font-medium">
              <Wand2 className="w-3.5 h-3.5" /> Подобрать теги ML
            </button>
          </div>
          <textarea rows={3} value={bio} onChange={(e) => setBio(e.target.value)} className="w-full px-3 py-2 border rounded-lg text-sm" />
          {suggestions.length > 0 && (
            <div className="mt-2 p-3 rounded-xl bg-teal-50 border border-teal-200 flex flex-wrap gap-2">
              {suggestions.map((s) => (
                <button key={s.skill_id} type="button" onClick={() => addSkill(s.skill_id)} className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white border border-teal-300 text-xs font-medium text-teal-900 hover:bg-teal-100">
                  <Plus className="w-3 h-3" /> {s.skill_name} ({Math.round(s.confidence * 100)}%)
                </button>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-3">
        <div className="flex gap-2">
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)} className="flex-1 px-3 py-2 border rounded-lg text-sm bg-white">
            <option value="">Выберите навык...</option>
            {allSkills.map((s) => <option key={s.id} value={s.id}>{s.name} ({s.category})</option>)}
          </select>
          <button type="button" onClick={() => { addSkill(selectedId); setSelectedId(''); }} className="px-4 py-2 bg-slate-900 text-white rounded-lg text-sm">Добавить</button>
        </div>

        <div className="divide-y">
          {skills.map((us) => (
            <div key={us.skill_id} className="py-2.5 flex items-center justify-between">
              <span className="text-sm font-medium">{skillMap[us.skill_id]?.name || us.skill_id}</span>
              <div className="flex items-center gap-2">
                <select value={us.level} onChange={(e) => setSkills(skills.map((x) => x.skill_id === us.skill_id ? { ...x, level: Number(e.target.value) } : x))} className="px-2 py-1 border rounded text-xs bg-white">
                  {Object.entries(LEVELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
                <button type="button" onClick={() => setSkills(skills.filter((x) => x.skill_id !== us.skill_id))} className="p-1 text-slate-400 hover:text-red-600"><Trash2 className="w-4 h-4" /></button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="flex items-center justify-between">
        {saved ? <span className="inline-flex items-center gap-1 text-sm text-teal-700 font-medium"><CheckCircle2 className="w-4 h-4" /> Сохранено!</span> : <span />}
        <button type="submit" className="inline-flex items-center gap-2 px-5 py-2.5 bg-blue-900 hover:bg-blue-800 text-white rounded-xl text-sm font-medium">
          <Save className="w-4 h-4" /> Сохранить анкету
        </button>
      </div>
    </form>
  );
}
