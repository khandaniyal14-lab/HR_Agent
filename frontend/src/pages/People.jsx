import React, { useEffect, useState } from 'react';
import { getJobs } from '../services/jobService';
import { deletePeopleForJob, deletePerson, getPeople } from '../services/api';

export default function People({ auth }) {
  const [jobs, setJobs] = useState([]);
  const [jobId, setJobId] = useState('');
  const [people, setPeople] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  useEffect(() => {
    let cancelled = false;

    async function loadJobs() {
      try {
        const data = await getJobs(auth.token);
        if (cancelled) return;
        setJobs(data);
        if (data.length > 0) {
          setJobId(String(data[0].id));
        } else {
          setLoading(false);
        }
      } catch (error) {
        if (!cancelled) {
          setMessage(error.message);
          setLoading(false);
        }
      }
    }

    loadJobs();
    return () => {
      cancelled = true;
    };
  }, [auth.token]);

  useEffect(() => {
    if (!jobId) return undefined;
    let cancelled = false;

    async function loadPeople() {
      setLoading(true);
      setMessage('');
      try {
        const data = await getPeople(jobId, auth.token);
        if (!cancelled) setPeople(data.people || []);
      } catch (error) {
        if (!cancelled) setMessage(error.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    loadPeople();
    return () => {
      cancelled = true;
    };
  }, [jobId, auth.token]);

  const selectedJob = jobs.find((job) => String(job.id) === String(jobId));

  async function handleDeletePerson(person) {
    const name = person.name || 'this person';
    if (!window.confirm(`Delete ${name}? This removes the application, score, emails, and resume. The job stays.`)) {
      return;
    }
    try {
      await deletePerson(person.candidate_id, auth.token);
      setPeople((current) => current.filter((item) => item.candidate_id !== person.candidate_id));
      setMessage(`${name} was deleted.`);
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function handleDeleteJobPeople() {
    if (!selectedJob) return;
    if (!window.confirm(`Delete every interview and hired profile for ${selectedJob.title}? Ranked applicants who were not interviewed or hired stay on the dashboard.`)) {
      return;
    }
    try {
      const result = await deletePeopleForJob(selectedJob.id, auth.token);
      setPeople([]);
      setMessage(`Deleted ${result.deleted} profile${result.deleted === 1 ? '' : 's'}.`);
    } catch (error) {
      setMessage(error.message);
    }
  }

  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">People</p>
          <h2>Interview and hired</h2>
          <p>These profiles stay with the job after an interview invitation or a hire.</p>
        </div>
        <div className="workspace-context">
          <strong>{people.length}</strong>
          <span>{people.length === 1 ? 'profile' : 'profiles'}</span>
        </div>
      </header>

      {message ? <div className="status-banner"><p>{message}</p></div> : null}

      <div className="workspace-grid jobs-manage-grid">
        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h2 className="text-base font-semibold text-white">Job</h2>
          <p className="mt-1 text-xs text-gray-400">Choose the role whose interview and hired profiles you want to see.</p>
          <label className="mt-4 block">
            Role
            <select value={jobId} onChange={(event) => setJobId(event.target.value)}>
              {jobs.length === 0 ? <option value="">No jobs</option> : null}
              {jobs.map((job) => (
                <option key={job.id} value={job.id}>
                  {job.title}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            className="danger-btn mt-4"
            onClick={handleDeleteJobPeople}
            disabled={!selectedJob || people.length === 0}
          >
            Delete all for this job
          </button>
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <div className="mb-4 flex items-center justify-between gap-3">
            <h2 className="text-base font-semibold text-white">Profiles</h2>
            <span className="text-xs text-gray-400">{selectedJob?.title || 'No role'}</span>
          </div>
          {loading ? (
            <p className="text-sm text-gray-400">Loading people...</p>
          ) : people.length === 0 ? (
            <p className="text-sm text-gray-400">No interview or hired profiles for this job.</p>
          ) : (
            <div className="people-list-scroll space-y-3">
              {people.map((person) => (
                <article key={person.candidate_id} className="rounded-xl border border-white/10 bg-black/20 p-4">
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <h3 className="text-base font-semibold text-white">{person.name || 'Unknown'}</h3>
                      <p className="mt-1 text-sm text-gray-300">{person.email || 'No email'}</p>
                      <p className="text-xs text-gray-400">{person.phone || 'No phone'}</p>
                    </div>
                    <span className="shrink-0 rounded-lg bg-white/10 px-3 py-1 text-xs font-medium text-gray-100">
                      {person.stage}
                    </span>
                  </div>
                  {person.interview_date ? (
                    <p className="mt-3 text-xs text-gray-400">
                      {person.interview_date}{person.interview_time ? ` at ${person.interview_time}` : ''}
                    </p>
                  ) : null}
                  <button
                    type="button"
                    className="danger-btn mt-4 !w-auto px-3 py-2 text-sm"
                    onClick={() => handleDeletePerson(person)}
                  >
                    Delete
                  </button>
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
