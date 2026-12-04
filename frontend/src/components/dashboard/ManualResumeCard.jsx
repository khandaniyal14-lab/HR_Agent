import React, { useState } from 'react';
import { uploadResume } from '../../services/jobService';
import { getStoredAuth } from '../../utils/auth';

const ManualResumeCard = ({ job }) => {
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleFile = async (file) => {
    if (!file || !job) return;
    setUploading(true);
    setMessage('');
    setError('');
    try {
      const result = await uploadResume(job.id, file, getStoredAuth()?.token);
      setMessage(`${result.subject} queued. It will show as Saved.`);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <h2 className="text-base font-semibold text-white">Enter candidate CV manually</h2>
      <p className="mt-1 text-xs text-gray-400">
        {job ? `For ${job.title}. PDF or DOCX, up to 10 MB.` : 'Select a job first.'}
      </p>
      <label
        className="resume-drop"
        style={{ marginTop: 12, padding: 12 }}
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault();
          handleFile(event.dataTransfer.files?.[0]);
        }}
      >
        {uploading ? 'Uploading...' : 'Drop a CV here or click to choose'}
        <input
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          disabled={!job || uploading}
          onChange={(event) => {
            handleFile(event.target.files?.[0]);
            event.target.value = '';
          }}
        />
      </label>
      {message ? <p className="mt-2 text-xs text-green-300">{message}</p> : null}
      {error ? <p className="mt-2 text-xs text-red-300">{error}</p> : null}
    </div>
  );
};

export default ManualResumeCard;
