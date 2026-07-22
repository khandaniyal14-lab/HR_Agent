
import React, { useState } from 'react';
import { Plus } from 'lucide-react';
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
    <div className="bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-5">
        <h2 className="text-xl font-bold text-white">Jobs</h2>
        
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

      <div className="space-y-4">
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
