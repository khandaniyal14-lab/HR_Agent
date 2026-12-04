
import React, { useState, useEffect } from 'react';
import { getJobs, createJob, updateJob, deleteJob } from '../services/jobService';

export default function Jobs({ auth }) {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [editingJob, setEditingJob] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    requirements: ''
  });

  useEffect(() => {
    loadJobs();
  }, []);

  async function loadJobs() {
    try {
      const data = await getJobs(auth.token);
      setJobs(data);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  function handleInputChange(e) {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    try {
      if (editingJob) {
        await updateJob(editingJob.id, {
          ...formData,
          status: editingJob.status
        }, auth.token);
        setEditingJob(null);
      } else {
        await createJob(formData, auth.token);
      }
      setFormData({ title: '', description: '', requirements: '' });
      loadJobs();
      setMessage(editingJob ? 'Job updated successfully' : 'Job created successfully');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleEdit(job) {
    setEditingJob(job);
    setFormData({
      title: job.title,
      description: job.description,
      requirements: job.requirements
    });
  }

  async function handleDelete(jobId) {
    if (!window.confirm('Are you sure you want to delete this job?')) {
      return;
    }
    setSaving(true);
    try {
      await deleteJob(jobId, auth.token);
      loadJobs();
      setMessage('Job deleted successfully');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(job) {
    const newStatus = job.status === 'OPEN' ? 'CLOSED' : 'OPEN';
    try {
      await updateJob(job.id, { ...job, status: newStatus }, auth.token);
      loadJobs();
      setMessage(`Job status changed to ${newStatus}`);
    } catch (error) {
      setMessage(error.message);
    }
  }

  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">Hiring</p>
          <h2>Job management</h2>
          <p>Create a role, then open or close it as hiring changes.</p>
        </div>
        <div className="workspace-context">
          <strong>{jobs.length}</strong>
          <span>{jobs.length === 1 ? 'posting' : 'postings'}</span>
        </div>
      </header>

      <div className="workspace-grid jobs-manage-grid">
        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h2 className="text-base font-semibold text-white">
            {editingJob ? 'Edit posting' : 'New posting'}
          </h2>
          <p className="mt-1 text-xs text-gray-400">
            {editingJob ? editingJob.title : 'Title, description, and requirements.'}
          </p>

          {message ? (
            <div className={`mt-4 ${message.includes('successfully') ? 'success-banner' : 'error-banner'}`}>
              <p>{message}</p>
            </div>
          ) : null}

          <form onSubmit={handleSubmit} className="form-stack">
            <label>
              Job title
              <input
                type="text"
                name="title"
                value={formData.title}
                onChange={handleInputChange}
                required
              />
            </label>

            <label>
              Description
              <textarea
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                rows={4}
                required
              />
            </label>

            <label>
              Requirements
              <textarea
                name="requirements"
                value={formData.requirements}
                onChange={handleInputChange}
                rows={3}
                required
              />
            </label>

            <div className="flex gap-3">
              <button type="submit" className="primary-btn" disabled={saving}>
                {saving ? 'Saving...' : editingJob ? 'Update job' : 'Create job'}
              </button>
              {editingJob && (
                <button
                  type="button"
                  className="secondary-btn"
                  onClick={() => {
                    setEditingJob(null);
                    setFormData({ title: '', description: '', requirements: '' });
                  }}
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <div className="mb-4 flex items-center justify-between gap-3">
            <h2 className="text-base font-semibold text-white">Postings</h2>
            <span className="text-xs text-gray-400">{jobs.length}</span>
          </div>

          {loading ? (
            <p className="text-sm text-gray-400">Loading jobs...</p>
          ) : jobs.length === 0 ? (
            <p className="text-sm text-gray-400">No job postings yet.</p>
          ) : (
            <div className="jobs-manage-scroll space-y-3">
              {jobs.map((job) => (
                <article
                  key={job.id}
                  className="rounded-xl border border-white/10 bg-black/20 p-4"
                >
                  <div className="flex items-start justify-between gap-3">
                    <h3 className="text-base font-semibold text-white">{job.title}</h3>
                    <span
                      className={`shrink-0 rounded-lg px-3 py-1 text-xs font-medium ${
                        job.status === 'OPEN'
                          ? 'bg-green-500/20 text-green-300'
                          : 'bg-red-500/20 text-red-300'
                      }`}
                    >
                      {job.status}
                    </span>
                  </div>
                  <p className="mt-2 text-sm text-gray-300">{job.description}</p>
                  <p className="mt-1 text-xs text-gray-400">Requirements: {job.requirements}</p>
                  <div className="mt-4 flex flex-wrap gap-2">
                    <button type="button" className="secondary-btn !w-auto px-3 py-2 text-sm" onClick={() => handleEdit(job)}>
                      Edit
                    </button>
                    <button type="button" className="secondary-btn !w-auto px-3 py-2 text-sm" onClick={() => handleStatusChange(job)} disabled={saving}>
                      {job.status === 'OPEN' ? 'Close' : 'Open'}
                    </button>
                    <button type="button" className="danger-btn !w-auto px-3 py-2 text-sm" onClick={() => handleDelete(job.id)} disabled={saving}>
                      Delete
                    </button>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
