import { useEffect, useMemo, useState } from 'react';
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  BrainCircuit,
  Check,
  CheckCircle2,
  ChevronRight,
  CircleAlert,
  Clock3,
  Code2,
  FileText,
  Gauge,
  GraduationCap,
  History as HistoryIcon,
  LayoutDashboard,
  Lightbulb,
  ListChecks,
  LoaderCircle,
  Menu,
  RefreshCw,
  Settings,
  ShieldCheck,
  Sparkles,
  Target,
  Upload,
  X,
  Zap,
} from 'lucide-react';
import {
  API_URL,
  analyzeSkills,
  checkBackend,
  deleteHistoryItem,
  fetchHistory,
  fetchHistoryItem,
  fetchRoles,
  testGemini,
  uploadResume as uploadResumeApi,
} from './services/analysis';
import {
  CategoryChart,
  HistoryPage,
  ReportActions,
  ResumeQualityCard,
  useRoadmapProgress,
} from './components';
import './App.css';

const NAV_ITEMS = [
  { name: 'Overview', icon: LayoutDashboard },
  { name: 'Resume Analyzer', icon: FileText },
  { name: 'Skill Analysis', icon: Target },
  { name: 'Learning Roadmap', icon: BookOpen },
  { name: 'History', icon: HistoryIcon },
  { name: 'Settings', icon: Settings },
];

const DEFAULT_ROLES = [
  'Full Stack Developer',
  'Frontend Developer',
  'Backend Developer',
  'Java Developer',
  'Python Developer',
  'Data Analyst',
  'Software Developer',
];

const ACCEPTED_EXTENSIONS = ['.pdf', '.docx', '.txt'];

function StatCard({ icon: Icon, label, value, note, tone = 'purple' }) {
  return (
    <article className="stat-card">
      <div className={`stat-icon ${tone}`}><Icon size={19} /></div>
      <div className="stat-copy">
        <span>{label}</span>
        <strong>{value}</strong>
        <small>{note}</small>
      </div>
    </article>
  );
}

function EmptyState({ icon: Icon = FileText, title, description, action, onAction }) {
  return (
    <div className="empty-state">
      <div className="empty-icon"><Icon size={25} /></div>
      <h3>{title}</h3>
      <p>{description}</p>
      {action && <button className="button button-primary" onClick={onAction}>{action}<ArrowRight size={16} /></button>}
    </div>
  );
}

function SkillPill({ skill, kind }) {
  return (
    <span className={`skill-pill ${kind}`}>
      {kind === 'matched' ? <Check size={13} /> : <X size={13} />}
      {skill}
    </span>
  );
}

function App() {
  const [active, setActive] = useState('Overview');
  const [menuOpen, setMenuOpen] = useState(false);
  const [file, setFile] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [jobRole, setJobRole] = useState('Full Stack Developer');
  const [jobDescription, setJobDescription] = useState('');
  const [analysisResult, setAnalysisResult] = useState(null);
  const [apiStatus, setApiStatus] = useState('Checking');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [fileInputKey, setFileInputKey] = useState(0);
  const [roles, setRoles] = useState(DEFAULT_ROLES);
  const [pastedText, setPastedText] = useState('');
  const [dragging, setDragging] = useState(false);
  const [health, setHealth] = useState(null);
  const [geminiTest, setGeminiTest] = useState(null);
  const [testing, setTesting] = useState(false);
  const [historyItems, setHistoryItems] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [doneDays, toggleDay] = useRoadmapProgress(analysisResult?.id);

  const effectiveResume = resumeText || pastedText.trim();
  const matchedSkills = analysisResult?.matched_skills || [];
  const missingSkills = analysisResult?.missing_skills || [];
  const recommendations = analysisResult?.ai_recommendations;
  const skillRecommendations = recommendations?.skill_recommendations || [];
  const roadmap = recommendations?.roadmap || [];
  const totalSkills = analysisResult?.total_required_skills ?? (matchedSkills.length + missingSkills.length);
  const matchPercentage = Number(analysisResult?.match_percentage ?? 0);
  const missingPercentage = Math.max(0, 100 - matchPercentage);

  const readinessLabel = useMemo(() => {
    if (!analysisResult) return 'Not assessed';
    if (matchPercentage >= 80) return 'Strong match';
    if (matchPercentage >= 50) return 'Building skills';
    return 'Needs improvement';
  }, [analysisResult, matchPercentage]);

  useEffect(() => {
    refreshBackendStatus();
    fetchRoles()
      .then((data) => { if (data.roles?.length) setRoles(data.roles.map((r) => r.name)); })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (active === 'History') loadHistory();
  }, [active]);

  async function runGeminiTest() {
    setTesting(true);
    setGeminiTest(null);
    try {
      setGeminiTest(await testGemini());
    } catch (err) {
      setGeminiTest({ ok: false, attempts: [{ backend: 'backend', model: '-', ok: false, detail: err.message }] });
    } finally {
      setTesting(false);
    }
  }

  async function loadHistory() {
    setHistoryLoading(true);
    try {
      setHistoryItems((await fetchHistory()).items || []);
    } catch (err) {
      setError(err.message || 'Could not load history.');
    } finally {
      setHistoryLoading(false);
    }
  }

  async function openHistory(id) {
    try {
      const item = await fetchHistoryItem(id);
      setAnalysisResult(item);
      setJobRole(item.target_role);
      setNotice('Saved analysis loaded.');
      setActive('Overview');
    } catch (err) {
      setError(err.message || 'Could not open this analysis.');
    }
  }

  async function removeHistory(id) {
    try {
      await deleteHistoryItem(id);
      setHistoryItems((items) => items.filter((item) => item.id !== id));
      if (analysisResult?.id === id) setAnalysisResult(null);
    } catch (err) {
      setError(err.message || 'Could not delete this analysis.');
    }
  }

  async function refreshBackendStatus() {
    setApiStatus('Checking');
    try {
      const data = await checkBackend();
      setHealth(data);
      setApiStatus(data.status === 'healthy' ? 'Connected' : 'Unavailable');
    } catch {
      setApiStatus('Offline');
    }
  }

  function selectFile(selected) {
    setError('');
    setNotice('');
    setFile(null);
    setResumeText('');
    setAnalysisResult(null);

    if (!selected) return;
    const lower = selected.name.toLowerCase();
    if (!ACCEPTED_EXTENSIONS.some((ext) => lower.endsWith(ext))) {
      setError('Please choose a PDF, DOCX or TXT resume.');
      setFileInputKey((key) => key + 1);
      return;
    }
    if (selected.size > 5 * 1024 * 1024) {
      setError('Your resume must be smaller than 5 MB.');
      setFileInputKey((key) => key + 1);
      return;
    }
    setFile(selected);
  }

  function handleFileChange(event) {
    selectFile(event.target.files?.[0] || null);
  }

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);
    selectFile(event.dataTransfer.files?.[0] || null);
  }

  async function handleUpload() {
    if (!file) {
      setError('Choose your resume file first.');
      return;
    }
    setUploading(true);
    setError('');
    setNotice('');
    try {
      const data = await uploadResumeApi(file);
      setResumeText(data.resume_text);
      setNotice(`Resume parsed successfully · ${data.characters.toLocaleString()} characters extracted.`);
    } catch (err) {
      setError(err.message || 'Resume upload failed. Check that the backend is running.');
    } finally {
      setUploading(false);
    }
  }

  async function handleAnalyze() {
    if (!effectiveResume) {
      setError('Upload your resume (or paste its text) before starting the analysis.');
      setActive('Resume Analyzer');
      return;
    }
    if (effectiveResume.length < 20) {
      setError('The resume text is too short to analyze.');
      setActive('Resume Analyzer');
      return;
    }

    setLoading(true);
    setError('');
    setNotice('');
    try {
      const result = await analyzeSkills({
        resumeText: effectiveResume,
        jobDescription,
        targetRole: jobRole,
        filename: file?.name,
      });
      setAnalysisResult(result);
      if (result.ai_error) {
        setNotice(`Skill analysis completed. ${result.ai_error}`);
      } else if (result.ai_source === 'gemini') {
        setNotice('Skill analysis and personalized Gemini AI recommendations are ready.');
      } else {
        setNotice(result.message || 'Skill analysis completed.');
      }
      setActive('Overview');
    } catch (err) {
      setError(err.message || 'Analysis failed. Check the backend connection and try again.');
    } finally {
      setLoading(false);
    }
  }

  function resetAnalysis() {
    setFile(null);
    setResumeText('');
    setPastedText('');
    setJobDescription('');
    setAnalysisResult(null);
    setError('');
    setNotice('Your current analysis has been cleared from this browser session.');
    setFileInputKey((key) => key + 1);
    setActive('Resume Analyzer');
  }

  function goTo(page) {
    setActive(page);
    setMenuOpen(false);
    setError('');
  }

  const pageDescriptions = {
    Overview: 'Your career readiness at a glance.',
    'Resume Analyzer': 'Upload your resume and compare it with a target job description.',
    'Skill Analysis': 'Understand what already matches and which skills need attention.',
    'Learning Roadmap': 'Turn your skill gaps into a practical learning plan.',
    History: 'Re-open any of your previous analyses.',
    Settings: 'Manage your local application connection.',
  };

  return (
    <div className="app-shell">
      {menuOpen && <button className="mobile-overlay" aria-label="Close navigation" onClick={() => setMenuOpen(false)} />}
      <aside className={`sidebar ${menuOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><BrainCircuit size={23} /></div>
          <div className="brand-name">
            <strong>SkillBridge<span> AI</span></strong>
            <small>CAREER INTELLIGENCE</small>
          </div>
          <button className="sidebar-close" aria-label="Close menu" onClick={() => setMenuOpen(false)}><X size={18} /></button>
        </div>

        <div className="nav-caption">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          {NAV_ITEMS.map(({ name, icon: Icon }) => (
            <button key={name} className={`nav-item ${active === name ? 'active' : ''}`} onClick={() => goTo(name)}>
              <Icon size={18} />
              <span>{name}</span>
              {active === name && <ChevronRight className="nav-chevron" size={15} />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-promo">
            <div className="promo-spark"><Sparkles size={17} /></div>
            <strong>Build your next chapter</strong>
            <p>Small, focused learning steps can move your career forward.</p>
            <button onClick={() => goTo('Learning Roadmap')}>View learning plan <ArrowUpRight size={14} /></button>
          </div>
          <div className="profile-row">
            <div className="profile-avatar">SB</div>
            <div><strong>Student Workspace</strong><small>Personal project</small></div>
            <span className="profile-dot" />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button className="mobile-menu" aria-label="Open navigation" onClick={() => setMenuOpen(true)}><Menu size={21} /></button>
            <div>
              <div className="breadcrumb">WORKSPACE <span>/</span> {active.toUpperCase()}</div>
              <h1>{active}</h1>
            </div>
          </div>
          <div className="topbar-actions">
            <div className={`api-status ${apiStatus.toLowerCase()}`}>
              <span className="status-dot" />
              <span>API {apiStatus}</span>
            </div>
            <button className="icon-button" title="Refresh backend status" aria-label="Refresh backend status" onClick={refreshBackendStatus}>
              <RefreshCw size={17} />
            </button>
            <div className="topbar-avatar">SB</div>
          </div>
        </header>

        <div className="page-intro">
          <div>
            <p className="eyebrow">YOUR CAREER, REIMAGINED</p>
            <p className="page-description">{pageDescriptions[active]}</p>
          </div>
          {analysisResult && <div className="last-analysis"><span className="live-dot" /> Analysis available</div>}
        </div>

        {(error || notice) && (
          <div className={`message-banner ${error ? 'error' : 'success'}`} role="status">
            {error ? <CircleAlert size={18} /> : <CheckCircle2 size={18} />}
            <span>{error || notice}</span>
            <button aria-label="Dismiss message" onClick={() => { setError(''); setNotice(''); }}><X size={16} /></button>
          </div>
        )}

        {active === 'Overview' && (
          <>
            <section className="hero-card">
              <div className="hero-content">
                <div className="hero-tag"><Sparkles size={14} /> AI-POWERED CAREER INSIGHTS</div>
                <h2>Turn your skill gaps into <span>opportunities.</span></h2>
                <p>Analyze your resume against a real job description, uncover missing skills, and get a personalized plan to close the gap.</p>
                <button className="button button-primary" onClick={() => goTo('Resume Analyzer')}>Start skill analysis <ArrowRight size={17} /></button>
              </div>
              <div className="hero-graphic" aria-hidden="true">
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="hero-brain"><BrainCircuit size={68} /></div>
                <span className="orbit-node node-one"><Code2 size={17} /></span>
                <span className="orbit-node node-two"><Target size={17} /></span>
                <span className="orbit-node node-three"><GraduationCap size={18} /></span>
              </div>
            </section>

            <div className="section-heading">
              <div><h2>Career snapshot</h2><p>Live statistics from your latest analysis</p></div>
              {analysisResult && <span className="section-chip"><Activity size={13} /> Updated just now</span>}
            </div>
            <section className="stats-grid">
              <StatCard icon={Gauge} label="Career readiness" value={analysisResult ? `${matchPercentage.toFixed(1)}%` : '—'} note={analysisResult ? readinessLabel : 'Complete an analysis first'} tone="purple" />
              <StatCard icon={Code2} label="Required skills" value={analysisResult ? totalSkills : '—'} note="Detected in the job description" tone="blue" />
              <StatCard icon={Target} label="Skills to improve" value={analysisResult ? missingSkills.length : '—'} note="Missing from your resume" tone="orange" />
              <StatCard icon={BookOpen} label="Roadmap duration" value={analysisResult ? (roadmap.length ? `${roadmap.length} days` : 'Pending') : '—'} note="Personalized learning plan" tone="green" />
            </section>

            <section className="overview-grid">
              <article className="surface-card readiness-card">
                <div className="card-heading">
                  <div><h3>Skill match overview</h3><p>Your resume compared with the selected role</p></div>
                  <span className="heading-icon"><Target size={18} /></span>
                </div>
                {analysisResult ? (
                  <>
                    <div className="match-meter">
                      <div className="meter-ring" style={{ '--progress': `${matchPercentage}%` }}>
                        <div><strong>{matchPercentage.toFixed(0)}%</strong><small>match</small></div>
                      </div>
                      <div className="meter-copy"><strong>{readinessLabel}</strong><p>{matchedSkills.length} of {totalSkills} required skills found in your resume.</p></div>
                    </div>
                    <div className="legend-row"><span><i className="legend-dot matched-dot" />Matched <b>{matchedSkills.length}</b></span><span><i className="legend-dot missing-dot" />Missing <b>{missingSkills.length}</b></span></div>
                    <div className="stacked-track"><span className="stacked-matched" style={{ width: `${matchPercentage}%` }} /><span className="stacked-missing" style={{ width: `${missingPercentage}%` }} /></div>
                    <button className="text-link" onClick={() => goTo('Skill Analysis')}>Explore skill analysis <ArrowRight size={15} /></button>
                  </>
                ) : (
                  <EmptyState icon={Gauge} title="No analysis yet" description="Your career readiness score will appear here after you compare a resume with a job description." action="Analyze my resume" onAction={() => goTo('Resume Analyzer')} />
                )}
              </article>

              <article className="surface-card quick-card">
                <div className="card-heading"><div><h3>Quick actions</h3><p>Continue building your career profile</p></div><span className="heading-icon"><Zap size={18} /></span></div>
                <button className="quick-action" onClick={() => goTo('Resume Analyzer')}><span className="quick-icon purple"><Upload size={18} /></span><span><strong>Upload a resume</strong><small>Extract skills from a PDF file</small></span><ChevronRight size={17} /></button>
                <button className="quick-action" onClick={() => goTo('Skill Analysis')}><span className="quick-icon blue"><ListChecks size={18} /></span><span><strong>Review skill gaps</strong><small>See matched and missing skills</small></span><ChevronRight size={17} /></button>
                <button className="quick-action" onClick={() => goTo('Learning Roadmap')}><span className="quick-icon green"><GraduationCap size={18} /></span><span><strong>Open learning roadmap</strong><small>Follow your recommended next steps</small></span><ChevronRight size={17} /></button>
              </article>
            </section>
          </>
        )}

        {active === 'Resume Analyzer' && (
          <section className="analyzer-layout">
            <article className="surface-card analyzer-card">
              <div className="card-heading">
                <div><h2>Analyze your resume</h2><p>Provide a resume and a target job description to begin.</p></div>
                <span className="heading-icon"><Sparkles size={19} /></span>
              </div>

              <label className="field-label" htmlFor="target-role">TARGET JOB ROLE</label>
              <select id="target-role" className="form-control" value={jobRole} onChange={(event) => setJobRole(event.target.value)}>
                {roles.map((role) => <option key={role}>{role}</option>)}
              </select>

              <div className="field-row">
                <label className="field-label" htmlFor="job-description">JOB DESCRIPTION <span>Recommended</span></label>
                <span className="character-count">{jobDescription.length.toLocaleString()} characters</span>
              </div>
              <textarea id="job-description" className="form-control job-description" rows={8} value={jobDescription} onChange={(event) => setJobDescription(event.target.value)} placeholder={'Paste the job description here (optional - if left empty, the standard skills for the selected role are used)...\n\nExample: We are looking for a Full Stack Developer with knowledge of React, JavaScript, Python, Node.js, SQL and Git.'} />

              <div className="field-row upload-label-row"><span className="field-label">YOUR RESUME <span>PDF, DOCX or TXT · Max 5 MB</span></span>{resumeText && <span className="uploaded-indicator"><CheckCircle2 size={14} /> Parsed</span>}</div>
              <label className={`upload-dropzone ${file ? 'has-file' : ''} ${dragging ? 'dragging' : ''}`} htmlFor="resume-file" onDragOver={(e) => { e.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={handleDrop}>
                <input key={fileInputKey} id="resume-file" type="file" accept=".pdf,.docx,.txt" onChange={handleFileChange} />
                <span className="upload-symbol">{file ? <FileText size={25} /> : <Upload size={25} />}</span>
                <strong>{file ? file.name : 'Drop your resume here or click to browse'}</strong>
                <small>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB · Ready to upload` : 'Drag and drop or click to choose a file.'}</small>
                <span className="browse-link">{file ? 'Choose a different file' : 'Browse files'}</span>
              </label>

              <div className="field-row paste-row"><label className="field-label" htmlFor="paste-resume">OR PASTE RESUME TEXT <span>Optional</span></label></div>
              <textarea id="paste-resume" className="form-control" rows={4} value={pastedText} onChange={(event) => setPastedText(event.target.value)} placeholder="Useful for scanned PDFs or quick tests - paste your resume text here." />

              <div className="analyzer-actions">
                <button className="button button-secondary" onClick={handleUpload} disabled={!file || uploading || loading}>
                  {uploading ? <LoaderCircle className="spin" size={17} /> : <Upload size={17} />}
                  {uploading ? 'Uploading...' : resumeText ? 'Upload again' : 'Upload resume'}
                </button>
                <button className="button button-primary" onClick={handleAnalyze} disabled={!effectiveResume || loading || uploading}>
                  {loading ? <LoaderCircle className="spin" size={17} /> : <Sparkles size={17} />}
                  {loading ? 'Analyzing...' : 'Analyze skills'}
                  {!loading && <ArrowUpRight size={16} />}
                </button>
              </div>
              <p className="privacy-note"><ShieldCheck size={15} /> Your resume text is processed in memory and is never stored. Only skill results are saved to your history. Only skill names (not your resume) are sent to Gemini.</p>
            </article>

            <aside className="analyzer-aside">
              <article className="surface-card guide-card">
                <div className="guide-icon"><Lightbulb size={20} /></div>
                <h3>How it works</h3>
                <ol className="steps-list">
                  <li><span>01</span><div><strong>Upload your resume</strong><p>We extract readable text from your PDF.</p></div></li>
                  <li><span>02</span><div><strong>Add a job description</strong><p>Paste the requirements for your target role.</p></div></li>
                  <li><span>03</span><div><strong>Review your skill gaps</strong><p>See matches and missing skills, then get learning suggestions.</p></div></li>
                </ol>
              </article>
              <article className="tip-card"><Sparkles size={18} /><div><strong>Make your analysis more accurate</strong><p>Use the complete job description, including its technical skills and tools section.</p></div></article>
            </aside>
          </section>
        )}

        {active === 'Skill Analysis' && (
          <section className="analysis-page">
            {!analysisResult ? (
              <article className="surface-card"><EmptyState icon={Target} title="Your skill analysis will appear here" description="Upload a resume and paste a target job description to compare your skills." action="Go to resume analyzer" onAction={() => goTo('Resume Analyzer')} /></article>
            ) : (
              <>
                <section className="analysis-summary">
                  <article className="surface-card summary-score">
                    <span className="summary-label">OVERALL SKILL MATCH</span>
                    <strong>{matchPercentage.toFixed(1)}<small>%</small></strong>
                    <span className="summary-status"><span className="live-dot" />{readinessLabel}</span>
                  </article>
                  <article className="surface-card summary-metric"><span className="metric-icon green"><CheckCircle2 size={19} /></span><small>Matched skills</small><strong>{matchedSkills.length}</strong><p>Found in your resume</p></article>
                  <article className="surface-card summary-metric"><span className="metric-icon orange"><Target size={19} /></span><small>Missing skills</small><strong>{missingSkills.length}</strong><p>Skills to work on</p></article>
                  <article className="surface-card summary-metric"><span className="metric-icon blue"><Code2 size={19} /></span><small>Total required</small><strong>{totalSkills}</strong><p>From the job description</p></article>
                </section>

                <article className="surface-card distribution-card">
                  <div className="card-heading"><div><h3>Skill distribution</h3><p>Share of required skills found in your resume</p></div><span className="heading-icon"><Activity size={18} /></span></div>
                  <div className="distribution-bar"><span className="distribution-matched" style={{ width: `${matchPercentage}%` }} /><span className="distribution-missing" style={{ width: `${missingPercentage}%` }} /></div>
                  <div className="distribution-legend"><span><i className="legend-dot matched-dot" />Matched <b>{matchPercentage.toFixed(1)}%</b></span><span><i className="legend-dot missing-dot" />Missing <b>{missingPercentage.toFixed(1)}%</b></span></div>
                </article>

                {analysisResult.category_breakdown?.length > 0 && (
                  <article className="surface-card">
                    <div className="card-heading"><div><h3>Match by category</h3><p>Where your resume is strong and where it needs work</p></div><span className="heading-icon"><Gauge size={18} /></span></div>
                    <CategoryChart data={analysisResult.category_breakdown} />
                  </article>
                )}

                <div className="skills-result-grid">
                  <article className="surface-card skill-result-card">
                    <div className="card-heading"><div><h3>Matched skills</h3><p>Skills detected in your resume</p></div><span className="count-badge green-badge">{matchedSkills.length}</span></div>
                    {matchedSkills.length ? <div className="skill-pill-wrap">{matchedSkills.map((skill) => <SkillPill key={skill} skill={skill} kind="matched" />)}</div> : <p className="muted-copy">No required skills matched yet.</p>}
                  </article>
                  <article className="surface-card skill-result-card">
                    <div className="card-heading"><div><h3>Missing skills</h3><p>Skills not detected in your resume</p></div><span className="count-badge orange-badge">{missingSkills.length}</span></div>
                    {missingSkills.length ? <div className="skill-pill-wrap">{missingSkills.map((skill) => <SkillPill key={skill} skill={skill} kind="missing" />)}</div> : <p className="muted-copy">Great work — no missing skills were identified from this job description.</p>}
                  </article>
                </div>
                {analysisResult.extra_skills?.length > 0 && (
                  <article className="surface-card skill-result-card">
                    <div className="card-heading"><div><h3>Extra strengths</h3><p>Skills on your resume that this job did not ask for</p></div><span className="count-badge purple-badge">{analysisResult.extra_skills.length}</span></div>
                    <div className="skill-pill-wrap">{analysisResult.extra_skills.map((skill) => <span key={skill} className="skill-pill extra"><Sparkles size={13} />{skill}</span>)}</div>
                  </article>
                )}
                <ResumeQualityCard quality={analysisResult.resume_quality} />
                <div className="page-bottom-action"><button className="button button-secondary" onClick={() => goTo('Resume Analyzer')}>Run another analysis <RefreshCw size={16} /></button><button className="button button-primary" onClick={() => goTo('Learning Roadmap')}>View learning roadmap <ArrowRight size={16} /></button></div>
              </>
            )}
          </section>
        )}

        {active === 'Learning Roadmap' && (
          <section className="roadmap-page">
            {!analysisResult ? (
              <article className="surface-card"><EmptyState icon={GraduationCap} title="No personalized roadmap yet" description="Complete a skill analysis first. SkillBridge AI will use your missing skills to build a learning plan." action="Start an analysis" onAction={() => goTo('Resume Analyzer')} /></article>
            ) : (
              <>
                <article className="surface-card roadmap-intro">
                  <div className="roadmap-intro-icon"><GraduationCap size={25} /></div>
                  <div><span className="eyebrow">YOUR PERSONAL LEARNING PATH</span><h2>{recommendations?.target_role || jobRole}</h2><p>{recommendations?.summary || 'Your skill comparison is complete. No missing skills were found.'}</p></div>
                  <div className="roadmap-duration"><strong>{roadmap.length || '—'}</strong><span>days</span></div>
                </article>
                {!recommendations ? (
                  <article className="surface-card"><div className="ai-unavailable"><CircleAlert size={20} /><div><strong>AI roadmap is not available</strong><p>{analysisResult.ai_error || 'No missing skills were detected, so a learning roadmap was not required.'}</p></div></div></article>
                ) : (
                  <>
                    <div className="section-heading"><div><h2>Priority skill recommendations</h2><p>Focus on the skills that matter most for your target role</p></div><span className="section-chip"><Sparkles size={13} /> {analysisResult.ai_source === 'gemini' ? `Gemini AI${analysisResult.ai_model ? ` · ${analysisResult.ai_model}` : ''}` : 'Offline smart engine'}</span></div>
                    <div className="recommendation-grid">
                      {skillRecommendations.map((item) => (
                        <article className="surface-card recommendation-card" key={item.skill}>
                          <div className="recommendation-top"><h3>{item.skill}</h3><span className={`priority-badge ${(item.priority || 'medium').toLowerCase()}`}>{item.priority || 'Medium'} priority</span></div>
                          <p>{item.reason}</p>
                          <div className="recommendation-section"><strong>Beginner action</strong><p>{item.beginner_action}</p></div>
                          {item.project_ideas?.length > 0 && <div className="recommendation-section"><strong>Practice projects</strong><ul>{item.project_ideas.map((idea, index) => <li key={index}>{idea}</li>)}</ul></div>}
                          {item.learning_resources?.length > 0 && <div className="recommendation-section"><strong>Learning resources</strong><ul>{item.learning_resources.map((resource, index) => <li key={index}>{resource}</li>)}</ul></div>}
                        </article>
                      ))}
                    </div>

                    <div className="section-heading roadmap-heading"><div><h2>30-day learning roadmap</h2><p>Work through the tasks in order and track your progress</p></div><span className="section-chip"><Clock3 size={13} /> {roadmap.length} learning days</span></div>
                    <div className="progress-card surface-card">
                      <div><strong>{doneDays.length} / {roadmap.length} days completed</strong><small>Tick a day when you finish it — progress is saved in this browser.</small></div>
                      <div className="progress-track"><span style={{ width: `${roadmap.length ? (doneDays.length / roadmap.length) * 100 : 0}%` }} /></div>
                    </div>
                    <ReportActions result={analysisResult} jobRole={jobRole} />
                    <div className="roadmap-list">
                      {roadmap.map((day, index) => (
                        <article className={`roadmap-day surface-card ${doneDays.includes(day.day) ? 'day-done' : ''}`} key={day.day ?? index}>
                          <div className="day-number">DAY <strong>{day.day ?? index + 1}</strong><label className="day-check no-print"><input type="checkbox" checked={doneDays.includes(day.day)} onChange={() => toggleDay(day.day)} aria-label={`Mark day ${day.day} complete`} /></label></div>
                          <div className="day-content">
                            <h3>{day.topic}</h3>
                            <ul>{(day.tasks || []).map((task, taskIndex) => <li key={taskIndex}>{task}</li>)}</ul>
                            <div className="day-outcome"><CheckCircle2 size={15} /><span><b>Expected outcome:</b> {day.expected_outcome}</span></div>
                          </div>
                        </article>
                      ))}
                    </div>
                  </>
                )}
              </>
            )}
          </section>
        )}

        {active === 'History' && (
          <section className="history-page">
            <HistoryPage items={historyItems} loading={historyLoading} onOpen={openHistory} onDelete={removeHistory} onStart={() => goTo('Resume Analyzer')} />
          </section>
        )}

        {active === 'Settings' && (
          <section className="settings-page">
            <article className="surface-card settings-card">
              <div className="card-heading"><div><h2>Application connection</h2><p>Check the local FastAPI service used by this frontend.</p></div><span className="heading-icon"><Settings size={18} /></span></div>
              <div className="setting-row"><div className="setting-symbol"><Activity size={18} /></div><div className="setting-copy"><strong>Backend API</strong><small>{API_URL}</small></div><span className={`setting-status ${apiStatus.toLowerCase()}`}>{apiStatus}</span></div>
              <div className="setting-actions"><button className="button button-secondary" onClick={refreshBackendStatus}><RefreshCw size={16} /> Test connection</button></div>
            </article>
            <article className="surface-card settings-card">
              <div className="card-heading"><div><h2>AI recommendations</h2><p>Gemini is called from the backend. Your API key must stay private.</p></div><span className="heading-icon"><BrainCircuit size={18} /></span></div>
              <div className="setting-row"><div className="setting-symbol"><ShieldCheck size={18} /></div><div className="setting-copy"><strong>Gemini API key</strong><small>{health ? (health.gemini_configured ? `Configured · model ${health.gemini_model}` : 'Not configured - the offline engine is used') : 'Checking...'}</small></div><span className={`setting-status ${health?.gemini_configured ? 'secure' : 'offline'}`}>{health?.gemini_configured ? 'Server-side' : 'Offline mode'}</span></div>
              <div className="setting-actions"><button className="button button-secondary" onClick={runGeminiTest} disabled={testing}>{testing ? <LoaderCircle className="spin" size={16} /> : <Sparkles size={16} />} Test Gemini connection</button></div>
              {geminiTest && (
                <div className={`gemini-test ${geminiTest.ok ? 'ok' : 'fail'}`}>
                  <strong>{geminiTest.ok ? 'Gemini is working.' : 'Gemini failed. Exact reasons:'}</strong>
                  <ul>{geminiTest.attempts.map((a, i) => <li key={i}><b>{a.backend} / {a.model}</b> — {a.ok ? 'OK' : a.detail}</li>)}</ul>
                </div>
              )}
              <div className="settings-note">If Gemini is unavailable (wrong key, model access or quota), SkillBridge AI automatically switches to its built-in offline engine, so you always get a roadmap. Check backend/.env and the backend terminal for the exact reason.</div>
            </article>
            <article className="surface-card settings-card danger-zone">
              <div className="card-heading"><div><h2>Reset current session</h2><p>Clear the uploaded resume text and the latest analysis from this page.</p></div><span className="heading-icon"><RefreshCw size={18} /></span></div>
              <button className="button button-danger" onClick={resetAnalysis}>Clear current analysis <X size={16} /></button>
            </article>
          </section>
        )}

        <footer className="app-footer"><span>© 2026 SkillBridge AI</span><span>Built to turn skill gaps into growth.</span></footer>
      </main>
    </div>
  );
}

export default App;
