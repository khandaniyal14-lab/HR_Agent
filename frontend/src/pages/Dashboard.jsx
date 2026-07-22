
import React, { useState, useEffect } from 'react';
import { getDashboardStats, getJobs } from '../services/dashboard';
import StatsCards from '../components/dashboard/StatsCards';
import JobList from '../components/dashboard/JobList';
import CandidateRanking from '../components/dashboard/CandidateRanking';
import ResumeDrawer from '../components/dashboard/ResumeDrawer';

const Dashboard = ({ onLogout, onPageChange }) => {
  const [stats, setStats] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [selectedJob, setSelectedJob] = useState(null);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [loadingStats, setLoadingStats] = useState(true);
  const [loadingJobs, setLoadingJobs] = useState(true);
  const [error, setError] = useState(null);

  // Load dashboard stats
  useEffect(() => {
    const loadStats = async () => {
      try {
        setLoadingStats(true);
        const data = await getDashboardStats();
        setStats(data);
      } catch (err) {
        console.error('Failed to load stats:', err);
      } finally {
        setLoadingStats(false);
      }
    };
    loadStats();
  }, []);

  // Load jobs
  useEffect(() => {
    const loadJobs = async () => {
      try {
        setLoadingJobs(true);
        const data = await getJobs();
        setJobs(data);
        if (data.length > 0) {
          setSelectedJob(data[0]);
        }
      } catch (err) {
        console.error('Failed to load jobs:', err);
      } finally {
        setLoadingJobs(false);
      }
    };
    loadJobs();
  }, []);

  const handleSelectJob = (job) => {
    setSelectedJob(job);
    setSelectedCandidate(null);
    setDrawerOpen(false);
  };

  const handleViewResume = (candidate) => {
    setSelectedCandidate(candidate);
    setDrawerOpen(true);
  };

  return (
    <div className="min-h-screen w-full rounded-3xl border border-white/10 bg-[radial-gradient(circle_at_top_left,rgba(139,0,41,0.24),transparent_28%),linear-gradient(135deg,#030303,#131313_55%,#1b0f11)] p-6 lg:p-8">
      <div className="mb-8 flex flex-col gap-3">
        <div className="inline-flex w-fit items-center rounded-full border border-red-900/40 bg-red-900/20 px-3 py-1 text-sm font-medium text-red-300">
          Live recruitment overview
        </div>
        <div>
          <h2 className="text-3xl font-semibold text-white">Dashboard</h2>
          <p className="mt-2 max-w-2xl text-sm text-gray-400">
            Monitor job pipelines, candidate rankings, and resume insights from one unified workspace.
          </p>
        </div>
      </div>

      <StatsCards stats={stats} loading={loadingStats} />
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <JobList
          jobs={jobs}
          selectedJob={selectedJob}
          onSelectJob={handleSelectJob}
          loading={loadingJobs}
        />
        <CandidateRanking
          candidates={selectedJob?.candidates ?? []}
          selectedJob={selectedJob}
          onViewResume={handleViewResume}
          loading={loadingJobs}
        />
      </div>

      <ResumeDrawer
        candidate={selectedCandidate}
        isOpen={drawerOpen}
        onClose={() => setDrawerOpen(false)}
      />
      {error && (
        <div className="fixed bottom-6 left-1/2 -translate-x-1/2 rounded-xl border border-red-500/30 bg-red-500/20 px-6 py-3 text-red-400">
          {error}
        </div>
      )}
    </div>
  );
};

export default Dashboard;
