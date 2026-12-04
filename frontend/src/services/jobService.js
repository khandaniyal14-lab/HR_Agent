
import { requestJson } from './api';
import { apiBaseUrl } from './apiBase';

const API_BASE_URL = apiBaseUrl();

export async function getJobs(token) {
  return requestJson('/jobs', {}, token);
}

export async function createJob(data, token) {
  return requestJson('/jobs', {
    method: 'POST',
    body: JSON.stringify(data)
  }, token);
}

export async function updateJob(id, data, token) {
  return requestJson(`/jobs/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data)
  }, token);
}

export async function deleteJob(id, token) {
  return requestJson(`/cleanup/job/${id}`, {
    method: 'DELETE'
  }, token);
}

export async function uploadResume(jobId, file, token) {
  const body = new FormData();
  body.append('file', file);
  const response = await fetch(`${API_BASE_URL}/jobs/${jobId}/resume`, {
    method: 'POST',
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    body,
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload?.detail || 'Could not upload the resume');
  }
  return payload;
}

export async function getJob(id, token) {
  return requestJson(`/jobs/${id}`, {}, token);
}
