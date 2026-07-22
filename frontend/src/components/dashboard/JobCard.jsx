
import React from 'react';

const JobCard = ({ job, isSelected, onClick }) => {
  return (
    <div
      onClick={onClick}
      className={`bg-black/30 backdrop-blur-md border rounded-2xl p-5 cursor-pointer transition-all ${
        isSelected
          ? 'border-red-500 shadow-lg shadow-red-900/30'
          : 'border-red-900/30 hover:border-red-700/40'
      }`}
    >
      <div className="flex justify-between items-start mb-3">
        <h3 className="text-lg font-semibold text-white">{job.title}</h3>
        <span
          className={`px-3 py-1 rounded-lg text-xs font-medium ${
            job.status === 'OPEN'
              ? 'bg-green-500/20 text-green-400'
              : 'bg-red-500/20 text-red-400'
          }`}
        >
          {job.status}
        </span>
      </div>
      <div className="text-sm text-gray-400 space-y-1">
        <p>Applicants: {job.candidates?.length || 0}</p>
        <p className="text-xs text-gray-500">
          Created: {job.created_at ? new Date(job.created_at).toLocaleDateString() : 'N/A'}
        </p>
      </div>
    </div>
  );
};

export default JobCard;
