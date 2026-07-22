
import { requestJson } from './api';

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

export async function getJob(id, token) {
  return requestJson(`/jobs/${id}`, {}, token);
}
