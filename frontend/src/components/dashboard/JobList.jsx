
import React, { useState } from 'react';
import SearchBar from './SearchBar';
import JobCard from './JobCard';
import LoadingSkeleton from './LoadingSkeleton';

const JobList = ({ jobs, selectedJob, onSelectJob, loading }) => {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('ALL');

  const filteredJobs = jobs?.filter(job => {
    const matchesSearch = job.title.toLowerCase().includes(search.toLowerCase());
    const matchesFilter = filter === 'ALL' || job.status === filter;
    return matchesSearch && matchesFilter;
  }) || [];

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-white">Roles</h2>
        <span className="text-xs text-gray-400">{filteredJobs.length}</span>
      </div>

      <div className="flex flex-col sm:flex-row gap-4 mb-5">
        <SearchBar value={search} onChange={setSearch} placeholder="Search jobs..." />
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="px-4 py-3 bg-black/30 border border-red-900/30 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-red-500/30"
        >
          <option value="ALL">All Status</option>
          <option value="OPEN">Open</option>
          <option value="CLOSED">Closed</option>
        </select>
      </div>

      <div className="job-list-scroll space-y-2">
        {loading ? (
        Array(3).fill(0).map((_, idx) => <LoadingSkeleton key={idx} type="job" />)
      ) : filteredJobs.length > 0 ? (
          filteredJobs.map(job => (
            <JobCard
              key={job.id}
              job={job}
              isSelected={selectedJob?.id === job.id}
              onClick={() => onSelectJob(job)}
            />
          ))
        ) : (
          <div className="text-center py-10 text-gray-500">No jobs found</div>
        )}
      </div>
    </div>
  );
};

export default JobList;
