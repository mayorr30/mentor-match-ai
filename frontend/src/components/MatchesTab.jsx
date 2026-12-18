import React, { useEffect, useState } from 'react';
import { Award, Clock, Target } from 'lucide-react';
import { api } from '../api/client';

export default function MatchesTab({ user, allSkills }) {
  const [matches, setMatches] = useState([]);
  const [skillId, setSkillId] = useState('');

  useEffect(() => {
    api.getMatches(skillId).then(setMatches);
  }, [user, skillId]);

  return (
    <div className="max-w-4xl mx-auto space-y-5">
      <div className="bg-white p-4 rounded-2xl border border-slate-200 flex flex-wrap justify-between items-center gap-3">
        <div>
          <h2 className="text-lg font-bold">{user.role === 'mentee' ? 'Рекомендованные наставники' : 'Рекомендованные подопечные'}</h2>
          <p className="text-xs text-slate-500">Score = 0.65·S_skills + 0.20·S_goal + 0.15·S_tz</p>
        </div>
        <select value={skillId} onChange={(e) => setSkillId(e.target.value)} className="px-3 py-1.5 border rounded-lg text-sm bg-white">
          <option value="">Все навыки</option>
          {allSkills.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      </div>

      {matches.map(({ candidate, match_percent, skills_score, goal_score, tz_score, tz_diff, matched_skills }, i) => (
        <div key={candidate.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-3">
          <div className="flex justify-between items-start gap-4">
            <div>
              <div className="font-bold text-base">#{i + 1} {candidate.full_name}</div>
              <div className="flex gap-4 text-xs text-slate-500 mt-1">
                <span className="inline-flex items-center gap-1"><Target className="w-3.5 h-3.5 text-blue-800" /> {candidate.goal}</span>
                <span className="inline-flex items-center gap-1"><Clock className="w-3.5 h-3.5 text-teal-600" /> UTC+{candidate.timezone_offset} (Δ {tz_diff} ч)</span>
              </div>
            </div>
            <div className="text-right">
              <div className="inline-flex items-center gap-1 px-3 py-1 rounded-xl bg-blue-900 text-white font-bold text-sm">
                <Award className="w-4 h-4 text-teal-300" /> {match_percent}%
              </div>
              <div className="text-[11px] text-slate-400 mt-1">
                Навыки {Math.round(skills_score * 100)}% • Цель {Math.round(goal_score * 100)}% • Пояс {Math.round(tz_score * 100)}%
              </div>
            </div>
          </div>
          <p className="text-sm text-slate-600">{candidate.bio}</p>
          <div className="flex flex-wrap gap-2">
            {matched_skills.map((ms) => (
              <span key={ms.skill_id} className={`px-2.5 py-1 rounded-lg text-xs border ${ms.fit_coefficient === 1 ? 'bg-teal-50 text-teal-900 border-teal-200' : 'bg-amber-50 text-amber-900 border-amber-200'}`}>
                {ms.skill_name} (Менти L{ms.mentee_level} → Ментор L{ms.mentor_level})
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
