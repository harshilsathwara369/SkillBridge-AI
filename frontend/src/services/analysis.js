const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

async function readResponse(response) {
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await response.json()
    : { detail: await response.text() };

  if (!response.ok) {
    const detail = data.detail;
    const message = typeof detail === 'string'
      ? detail
      : detail
        ? JSON.stringify(detail)
        : `Request failed (${response.status})`;
    throw new Error(message);
  }
  return data;
}

export async function checkBackend() {
  return readResponse(await fetch(`${API_URL}/health`));
}

export async function testGemini() {
  return readResponse(await fetch(`${API_URL}/api/gemini/test`));
}

export async function fetchRoles() {
  return readResponse(await fetch(`${API_URL}/api/roles`));
}

export async function uploadResume(file) {
  const formData = new FormData();
  formData.append('file', file);
  return readResponse(await fetch(`${API_URL}/api/resume/upload`, { method: 'POST', body: formData }));
}

// One call: skill gap + resume quality + Gemini (or offline) roadmap, saved to history.
export async function analyzeSkills({ resumeText, jobDescription, targetRole, filename }) {
  return readResponse(await fetch(`${API_URL}/api/analysis/full`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      resume_text: resumeText,
      job_description: jobDescription,
      target_role: targetRole,
      filename: filename || '',
    }),
  }));
}

export async function fetchHistory() {
  return readResponse(await fetch(`${API_URL}/api/history`));
}

export async function fetchHistoryItem(id) {
  return readResponse(await fetch(`${API_URL}/api/history/${id}`));
}

export async function deleteHistoryItem(id) {
  return readResponse(await fetch(`${API_URL}/api/history/${id}`, { method: 'DELETE' }));
}

export { API_URL };
