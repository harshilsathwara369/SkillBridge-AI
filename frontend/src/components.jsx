import { useEffect, useState } from 'react';
import {
  Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';
import { CheckCircle2, Download, History as HistoryIcon, Printer, Trash2, X, FileCheck2, Sparkles } from 'lucide-react';

export function CategoryChart({ data }) {
  if (!data?.length) return null;
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height={Math.max(180, data.length * 46)}>
        <BarChart data={data} layout="vertical" margin={{ left: 10, right: 24 }}>
          <CartesianGrid horizontal={false} stroke="rgba(255,255,255,.07)" />
          <XAxis type="number" domain={[0, 100]} unit="%" stroke="#8b8fa8" fontSize={12} />
          <YAxis type="category" dataKey="category" width={130} stroke="#c9cbe0" fontSize={12} />
          <Tooltip
            cursor={{ fill: 'rgba(255,255,255,.04)' }}
            contentStyle={{ background: '#14152a', border: '1px solid #2c2e4f', borderRadius: 10, color: '#fff' }}
            formatter={(value, _n, item) => [`${value}% (${item.payload.matched}/${item.payload.required} skills)`, 'Match']}
          />
          <Bar dataKey="percentage" radius={[0, 8, 8, 0]} barSize={18}>
            {data.map((d) => (
              <Cell key={d.category} fill={d.percentage >= 80 ? '#34d399' : d.percentage >= 50 ? '#a78bfa' : '#fb923c'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ResumeQualityCard({ quality }) {
  if (!quality) return null;
  const sections = Object.entries(quality.sections || {});
  const contact = Object.entries(quality.contact || {});
  return (
    <article className="surface-card quality-card">
      <div className="card-heading">
        <div><h3>Resume quality score</h3><p>Structure, contact details, length and impact — an ATS-style check</p></div>
        <span className="heading-icon"><FileCheck2 size={18} /></span>
      </div>
      <div className="quality-top">
        <div className="quality-score"><strong>{quality.score}</strong><small>/ 100</small></div>
        <div>
          <span className={`quality-label ${quality.label.replace(' ', '-').toLowerCase()}`}>{quality.label}</span>
          <p className="muted-copy">{quality.word_count} words · {quality.action_verbs?.length || 0} action verbs</p>
        </div>
      </div>
      <div className="quality-grid">
        {[...contact, ...sections].map(([name, ok]) => (
          <span key={name} className={`check-chip ${ok ? 'ok' : 'no'}`}>
            {ok ? <CheckCircle2 size={13} /> : <X size={13} />}
            {name.charAt(0).toUpperCase() + name.slice(1)}
          </span>
        ))}
      </div>
      {quality.tips?.length > 0 && (
        <ul className="tips-list">{quality.tips.map((tip) => <li key={tip}>{tip}</li>)}</ul>
      )}
    </article>
  );
}

// Roadmap progress is stored per analysis in this browser only.
export function useRoadmapProgress(analysisId) {
  const key = `skillbridge-progress-${analysisId ?? 'none'}`;
  const [done, setDone] = useState([]);
  useEffect(() => {
    try { setDone(JSON.parse(localStorage.getItem(key) || '[]')); } catch { setDone([]); }
  }, [key]);
  function toggle(day) {
    setDone((prev) => {
      const next = prev.includes(day) ? prev.filter((d) => d !== day) : [...prev, day];
      try { localStorage.setItem(key, JSON.stringify(next)); } catch { /* storage unavailable */ }
      return next;
    });
  }
  return [done, toggle];
}

export function buildReportMarkdown(result, jobRole) {
  const rec = result.ai_recommendations;
  const lines = [
    `# SkillBridge AI report - ${result.target_role || jobRole}`,
    '',
    `- Skill match: **${Number(result.match_percentage).toFixed(1)}%** (${result.matched_skills.length}/${result.total_required_skills} required skills)`,
    result.resume_quality ? `- Resume quality score: **${result.resume_quality.score}/100** (${result.resume_quality.label})` : '',
    '',
    '## Matched skills', result.matched_skills.join(', ') || '-',
    '', '## Missing skills', result.missing_skills.join(', ') || '-',
  ];
  if (result.resume_quality?.tips?.length) {
    lines.push('', '## Resume tips', ...result.resume_quality.tips.map((t) => `- ${t}`));
  }
  if (rec) {
    lines.push('', '## Skill recommendations');
    rec.skill_recommendations.forEach((s) => {
      lines.push(`### ${s.skill} (${s.priority})`, s.reason, `- Start: ${s.beginner_action}`,
        ...s.project_ideas.map((p) => `- Project: ${p}`), ...s.learning_resources.map((r) => `- Resource: ${r}`), '');
    });
    lines.push('## 30-day roadmap');
    rec.roadmap.forEach((d) => {
      lines.push(`### Day ${d.day} - ${d.topic}`, ...d.tasks.map((t) => `- ${t}`), `*Outcome:* ${d.expected_outcome}`, '');
    });
  }
  return lines.filter((l) => l !== undefined).join('\n');
}

export function ReportActions({ result, jobRole }) {
  function download() {
    const blob = new Blob([buildReportMarkdown(result, jobRole)], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `skillbridge-report-${(result.target_role || jobRole).replace(/\W+/g, '-').toLowerCase()}.md`;
    a.click();
    URL.revokeObjectURL(url);
  }
  return (
    <div className="report-actions no-print">
      <button className="button button-secondary" onClick={download}><Download size={16} /> Download report (.md)</button>
      <button className="button button-secondary" onClick={() => window.print()}><Printer size={16} /> Print / Save as PDF</button>
    </div>
  );
}

export function HistoryPage({ items, loading, onOpen, onDelete, onStart }) {
  if (loading) return <article className="surface-card"><p className="muted-copy">Loading history...</p></article>;
  if (!items.length) {
    return (
      <article className="surface-card">
        <div className="empty-state">
          <div className="empty-icon"><HistoryIcon size={25} /></div>
          <h3>No saved analyses yet</h3>
          <p>Every analysis you run is saved here (results only — never your resume text).</p>
          <button className="button button-primary" onClick={onStart}><Sparkles size={16} /> Run your first analysis</button>
        </div>
      </article>
    );
  }
  return (
    <div className="history-list">
      {items.map((item) => (
        <article className="surface-card history-item" key={item.id}>
          <div className="history-score">{Math.round(item.match_percentage)}<small>%</small></div>
          <div className="history-copy">
            <strong>{item.target_role}</strong>
            <small>{new Date(item.created_at).toLocaleString()} · {item.filename || 'pasted text'} · {item.matched} matched · {item.missing} missing</small>
          </div>
          <button className="button button-secondary" onClick={() => onOpen(item.id)}>Open</button>
          <button className="icon-button" aria-label="Delete analysis" onClick={() => onDelete(item.id)}><Trash2 size={16} /></button>
        </article>
      ))}
    </div>
  );
}
