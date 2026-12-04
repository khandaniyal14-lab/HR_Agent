import React, { useState } from 'react';
import { retryFailedApplication } from '../../services/dashboard';

const FailedResumeList = ({ items, loading, onRetried }) => {
  const rows = (items || []).filter((item) => item.pipeline_status === 'Failed');
  const [pendingId, setPendingId] = useState(null);
  const [error, setError] = useState('');

  const handleRetry = async (applicationId) => {
    setPendingId(applicationId);
    setError('');
    try {
      await retryFailedApplication(applicationId);
      onRetried(applicationId);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not retry this resume.');
    } finally {
      setPendingId(null);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <div className="mb-3 flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-white">Failed resumes</h2>
        <span className="text-xs text-gray-400">{rows.length}</span>
      </div>

      {loading ? (
        <p className="text-sm text-gray-400">Loading failed resumes...</p>
      ) : rows.length === 0 ? (
        <p className="text-sm text-gray-400">No failed resumes for this job.</p>
      ) : (
        <div className="pipeline-scroll space-y-3">
          {rows.map((item) => {
            const title = item.subject || item.name || 'Application';
            return (
              <div
                key={item.application_id}
                className="flex items-center justify-between gap-3 rounded-xl border border-white/10 bg-black/20 px-4 py-3"
              >
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-white">{title}</p>
                  {item.sender_email && (
                    <p className="mt-1 truncate text-xs text-gray-400">{item.sender_email}</p>
                  )}
                </div>
                <button
                  type="button"
                  className="shrink-0 rounded-lg bg-red-900/40 px-3 py-1.5 text-xs font-medium text-red-100 hover:bg-red-800/50 disabled:opacity-50"
                  onClick={() => handleRetry(item.application_id)}
                  disabled={pendingId === item.application_id}
                >
                  {pendingId === item.application_id ? 'Retrying...' : 'Retry'}
                </button>
              </div>
            );
          })}
        </div>
      )}
      {error && <p className="mt-3 text-sm text-red-300">{error}</p>}
    </div>
  );
};

export default FailedResumeList;
