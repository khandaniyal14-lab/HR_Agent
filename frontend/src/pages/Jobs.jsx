
import React, { useState, useEffect } from 'react';
import { getJobs, createJob, updateJob, deleteJob } from '../services/jobService';

export default function Jobs({ auth }) {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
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
    setLoading(true);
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
    setLoading(true);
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
      setLoading(false);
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
    setLoading(true);
    try {
      await deleteJob(jobId, auth.token);
      loadJobs();
      setMessage('Job deleted successfully');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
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
    <section className="card jobs-card">
      <div className="card-header">
        <p className="eyebrow">Job Management</p>
        <h1>{editingJob ? 'Edit Job' : 'Create New Job'}</h1>
        <p>Manage your job postings from one place.</p>
      </div>

      {message ? (
        <div className={message.includes('successfully') ? 'success-banner' : 'error-banner'}>
          <p>{message}</p>
        </div>
      ) : null}

      <form onSubmit={handleSubmit} className="form-stack">
        <label>
          Job Title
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
          <input
            type="text"
            name="description"
            value={formData.description}
            onChange={handleInputChange}
            required
          />
        </label>

        <label>
          Requirements
          <input
            type="text"
            name="requirements"
            value={formData.requirements}
            onChange={handleInputChange}
            required
          />
        </label>

        <div className="action-row">
          <button type="submit" className="primary-btn" disabled={loading}>
            {editingJob ? 'Update Job' : 'Create Job'}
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

      <div style={{ marginTop: '40px' }}>
        <h2 style={{ margin: '0 0 20px', color: '#f8e8eb' }}>All Jobs</h2>

        {loading ? (
          <div className="loading-state">Loading jobs...</div>
        ) : (
          <div className="jobs-list">
            {jobs.map(job => (
              <div
                key={job.id}
                className="job-card"
                style={{
                  background: 'rgba(145, 23, 48, 0.1)',
                  border: '1px solid rgba(145, 23, 48, 0.2)',
                  borderRadius: '16px',
                  padding: '24px',
                  marginBottom: '16px'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h3 style={{ margin: '0 0 8px', color: '#f8e8eb' }}>{job.title}</h3>
                    <p style={{ margin: '0 0 8px', color: '#c2b4b7' }}>{job.description}</p>
                    <p style={{ margin: '0 0 8px', color: '#a79da0', fontSize: '0.9rem' }}>
                      Requirements: {job.requirements}
                    </p>
                    <p style={{ margin: '0 0 12px', color: '#a79da0', fontSize: '0.85rem' }}>
                      Created: {new Date(job.created_at).toLocaleDateString()}
                    </p>
                    <span
                      className="status-badge"
                      style={{
                        display: 'inline-block',
                        padding: '4px 12px',
                        borderRadius: '8px',
                        fontSize: '0.8rem',
                        fontWeight: '600',
                        background: job.status === 'OPEN'
                          ? 'rgba(34, 197, 94, 0.2)'
                          : 'rgba(220, 38, 38, 0.2)',
                        color: job.status === 'OPEN' ? '#86efac' : '#fca5a5'
                      }}
                    >
                      {job.status}
                    </span>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    <button
                      className="secondary-btn"
                      onClick={() => handleEdit(job)}
                      style={{ fontSize: '0.9rem', padding: '8px 12px' }}
                    >
                      Edit
                    </button>
                    <button
                      className="secondary-btn"
                      onClick={() => handleStatusChange(job)}
                      style={{ fontSize: '0.9rem', padding: '8px 12px' }}
                    >
                      {job.status === 'OPEN' ? 'Close' : 'Open'}
                    </button>
                    <button
                      className="danger-btn"
                      onClick={() => handleDelete(job.id)}
                      style={{ fontSize: '0.9rem', padding: '8px 12px' }}
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
}
