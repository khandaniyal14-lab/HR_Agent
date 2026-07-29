
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// Create axios instance with auth token from localStorage
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add interceptor to include token in requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

export const normalizeDashboardStats = (data = {}) => ({
  totalJobs: data.total_jobs ?? data.totalJobs ?? 0,
  openJobs: data.open_jobs ?? data.openJobs ?? 0,
  applications: data.total_applications ?? data.applications ?? 0,
  pendingApplications: data.pending_applications ?? data.pendingApplications ?? 0,
  processedApplications: data.processed_applications ?? data.processedApplications ?? 0,
  candidates: data.total_candidates ?? data.candidates ?? 0,
  aiRanked: data.total_scores ?? data.aiRanked ?? 0,
  interviews: data.interviews ?? 0,
});

export const getDashboardStats = async () => {
  const response = await api.get('/dashboard');
  return normalizeDashboardStats(response.data);
};

export const getDashboardJobs = async () => {
  const response = await api.get('/dashboard/jobs');
  return response.data;
};

export const getJobRanking = async (jobId) => {
  const response = await api.get(`/matching/jobs/${jobId}/ranking`);
  return response.data;
};

export const getJobs = async () => {
  const response = await api.get('/dashboard/jobs');
  return response.data;
};

export const sendInterviewInvitation = async ({ candidateId, interviewDate, interviewTime }) => {
  const response = await api.post('/communication/interview', {
    candidate_id: candidateId,
    interview_date: interviewDate,
    interview_time: interviewTime,
  });
  return response.data;
};

export const hireCandidate = async (candidateId) => {
  const response = await api.post('/candidates/hire', {
    candidate_id: candidateId,
  });
  return response.data;
};

export const getCandidateResume = async (candidateId) => {

  const response = await api.get(
    `/candidates/${candidateId}/resume`,
    {
      responseType: "blob",
    }
  );


  return {
    Blob: response.data,
    type: response.headers["x-resume-type"]
  };

};
