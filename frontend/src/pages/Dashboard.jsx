
import React, { useState, useEffect, useRef } from 'react';
import { getDashboardStats, getJobs } from '../services/dashboard';
import StatsCards from '../components/dashboard/StatsCards';
import JobList from '../components/dashboard/JobList';
import ManualResumeCard from '../components/dashboard/ManualResumeCard';
import PipelineList from '../components/dashboard/PipelineList';
import FailedResumeList from '../components/dashboard/FailedResumeList';
import CandidateRanking from '../components/dashboard/CandidateRanking';
import ResumeDrawer from '../components/dashboard/ResumeDrawer';

const pipelineIsActive = (jobs) =>
  jobs.some((job) =>
    (job.active_applications || 0) > 0
    || (job.pipeline || []).some((item) =>
      item.pipeline_status === 'Saved' || item.pipeline_status === 'Processing'
    )
  );

const PAGE_SIZE = 25;

const pageCount = (total, offset) => Math.min(PAGE_SIZE, Math.max(0, (total || 0) - offset));

const Dashboard = ({ onLogout, onPageChange }) => {
  const [stats, setStats] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [selectedJob, setSelectedJob] = useState(null);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [loadingStats, setLoadingStats] = useState(true);
  const [loadingJobs, setLoadingJobs] = useState(true);
  const [error, setError] = useState(null);
  const [interviewNotice, setInterviewNotice] = useState(null);
  useEffect(() => {
    if (!interviewNotice) return undefined;
    const timer = setTimeout(() => setInterviewNotice(null), 4000);
    return () => clearTimeout(timer);
  }, [interviewNotice]);

  const [pages, setPages] = useState({ pipeline: 0, candidates: 0 });
  const pagesRef = useRef(pages);
  const selectedId = useRef(null);
  const loadRef = useRef(async () => {});

  useEffect(() => {
    let cancelled = false;
    let timer;

    const loadDashboard = async (initial) => {
      try {
        if (initial) {
          setLoadingStats(true);
          setLoadingJobs(true);
        }
        const [nextStats, nextJobs] = await Promise.all([
          getDashboardStats(),
          getJobs({
            pipelineLimit: PAGE_SIZE,
            candidateLimit: PAGE_SIZE,
            pipelineOffset: pagesRef.current.pipeline,
            candidateOffset: pagesRef.current.candidates,
            focusJobId: selectedId.current,
          }),
        ]);
        if (cancelled) return;
        setStats(nextStats);
        setJobs(nextJobs);
        setSelectedJob((current) => {
          const next = !current
            ? nextJobs[0] ?? null
            : nextJobs.find((job) => job.id === current.id) ?? nextJobs[0] ?? null;
          selectedId.current = next?.id ?? selectedId.current;
          return next;
        });
        const wait = pipelineIsActive(nextJobs) ? 5000 : 15000;
        timer = setTimeout(() => loadDashboard(false), wait);
      } catch (err) {
        console.error('Failed to load dashboard:', err);
        if (!cancelled) {
          timer = setTimeout(() => loadDashboard(false), 15000);
        }
      } finally {
        if (initial && !cancelled) {
          setLoadingStats(false);
          setLoadingJobs(false);
        }
      }
    };

    loadRef.current = () => loadDashboard(false);
    loadDashboard(true);
    return () => {
      cancelled = true;
      clearTimeout(timer);
      loadRef.current = async () => {};
    };
  }, []);

  const handleSelectJob = (job) => {
    selectedId.current = job?.id ?? null;
    pagesRef.current = { pipeline: 0, candidates: 0 };
    setPages(pagesRef.current);
    setSelectedJob(job);
    setSelectedCandidate(null);
    setDrawerOpen(false);
    loadRef.current();
  };

  const turnPage = (key, direction) => {
    const total = key === 'pipeline' ? selectedJob?.pipeline_total : selectedJob?.candidate_total;
    const next = pagesRef.current[key] + direction * PAGE_SIZE;
    if (next < 0 || next >= (total || 0)) return;
    pagesRef.current = { ...pagesRef.current, [key]: next };
    setPages(pagesRef.current);
    loadRef.current();
  };

  const handleViewResume = (candidate) => {
    setSelectedCandidate(candidate);
    setDrawerOpen(true);
  };

  const handleRetried = (applicationId) => {
    const markSaved = (job) => {
      if (!job || job.id !== selectedJob?.id) return job;
      return {
        ...job,
        pipeline: (job.pipeline || []).map((item) =>
          item.application_id === applicationId
            ? { ...item, pipeline_status: 'Saved' }
            : item
        ),
      };
    };
    setJobs((current) => current.map(markSaved));
    setSelectedJob((current) => markSaved(current));
  };

  const applicantCount = selectedJob?.pipeline_total ?? selectedJob?.pipeline?.length ?? selectedJob?.candidates?.length ?? 0;
  const pipelineRows = (selectedJob?.pipeline ?? []).slice(0, pageCount(selectedJob?.pipeline_total, pages.pipeline));

  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">Recruitment</p>
          <h2>Dashboard</h2>
          <p>Review ranked applicants, track the queue, and add resumes for the selected role.</p>
        </div>
        {selectedJob && (
          <div className="workspace-context">
            <strong>{selectedJob.title}</strong>
            <span>{selectedJob.status}</span>
            <span>{applicantCount} applicants</span>
          </div>
        )}
      </header>

      <StatsCards stats={stats} loading={loadingStats} />
      <div className="workspace-grid">
        <div className="workspace-rail">
          <JobList
            jobs={jobs}
            selectedJob={selectedJob}
            onSelectJob={handleSelectJob}
            loading={loadingJobs}
          />
          <ManualResumeCard job={selectedJob} />
          <FailedResumeList
            items={selectedJob?.pipeline ?? []}
            loading={loadingJobs}
            onRetried={handleRetried}
          />
        </div>
        <div className="workspace-main">
          <CandidateRanking
            candidates={selectedJob?.candidates ?? []}
            total={selectedJob?.candidate_total}
            offset={pages.candidates}
            pageSize={PAGE_SIZE}
            selectedJob={selectedJob}
            onViewResume={handleViewResume}
            loading={loadingJobs}
            onPrev={() => turnPage('candidates', -1)}
            onNext={() => turnPage('candidates', 1)}
            onInterviewNotice={setInterviewNotice}
          />
          <PipelineList
            items={pipelineRows}
            total={selectedJob?.pipeline_total}
            offset={pages.pipeline}
            pageSize={PAGE_SIZE}
            loading={loadingJobs}
            onPrev={() => turnPage('pipeline', -1)}
            onNext={() => turnPage('pipeline', 1)}
          />
        </div>
      </div>

      <ResumeDrawer
        candidate={selectedCandidate}
        isOpen={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        onInterviewNotice={setInterviewNotice}
      />
      {interviewNotice && (
        <div
          className={`toast-popup ${interviewNotice.ok ? 'success-banner' : 'error-banner'}`}
          role="status"
        >
          <p>{interviewNotice.text}</p>
        </div>
      )}
      {error && (
        <div className="fixed bottom-6 left-1/2 -translate-x-1/2 rounded-xl border border-red-500/30 bg-red-500/20 px-6 py-3 text-red-400">
          {error}
        </div>
      )}
    </div>
  );
};

export default Dashboard;
