
import React from 'react';
import { Briefcase, Target, FileText, Users, BrainCircuit } from 'lucide-react';
import LoadingSkeleton from './LoadingSkeleton';

const StatsCards = ({ stats, loading }) => {
  const statItems = [
    { key: 'totalJobs', icon: Briefcase, title: 'Roles' },
    { key: 'openJobs', icon: Target, title: 'Open' },
    { key: 'applications', icon: FileText, title: 'Applications' },
    { key: 'candidates', icon: Users, title: 'Candidates' },
    { key: 'aiRanked', icon: BrainCircuit, title: 'Ranked' },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">
      {loading ? (
        statItems.map((_, idx) => <LoadingSkeleton key={idx} type="stat" />)
      ) : (
        statItems.map((item) => {
          const Icon = item.icon;
          const value = stats?.[item.key] ?? 0;
          return (
            <div
              key={item.key}
              className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3"
            >
              <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-[#a1193f]/20 text-[#f3b4c2]">
                <Icon size={16} />
              </div>
              <div className="min-w-0">
                <p className="text-xl font-semibold leading-none text-white">{value}</p>
                <p className="mt-1 truncate text-xs text-gray-400">{item.title}</p>
              </div>
            </div>
          );
        })
      )}
    </div>
  );
};

export default StatsCards;
