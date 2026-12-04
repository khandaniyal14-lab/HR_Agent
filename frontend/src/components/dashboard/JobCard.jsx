
import React from 'react';

const JobCard = ({ job, isSelected, onClick }) => {
  return (
    <div
      onClick={onClick}
      className={`cursor-pointer rounded-xl border bg-black/20 px-4 py-3 transition-colors ${
        isSelected
          ? 'border-[#a1193f] bg-[#a1193f]/10'
          : 'border-white/10 hover:border-white/20'
      }`}
    >
      <div className="flex justify-between items-center gap-3">
        <h3 className="text-base font-semibold text-white">{job.title}</h3>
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
      <p className="mt-1 text-sm text-gray-400">
        Applicants: {job.pipeline_total ?? job.pipeline?.length ?? job.candidates?.length ?? 0}
      </p>
    </div>
  );
};

export default JobCard;
