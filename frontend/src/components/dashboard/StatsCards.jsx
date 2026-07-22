
import React from 'react';
import { Briefcase, Target, FileText, Users, BrainCircuit, Calendar } from 'lucide-react';
import LoadingSkeleton from './LoadingSkeleton';

const StatsCards = ({ stats, loading }) => {
  const statItems = [
    {
      key: 'totalJobs',
      icon: Briefcase,
      title: 'Total Jobs',
      color: 'from-blue-500 to-blue-700',
      bgColor: 'bg-blue-500/20',
    },
    {
      key: 'openJobs',
      icon: Target,
      title: 'Open Jobs',
      color: 'from-green-500 to-emerald-700',
      bgColor: 'bg-green-500/20',
    },
    {
      key: 'applications',
      icon: FileText,
      title: 'Applications',
      color: 'from-purple-500 to-purple-700',
      bgColor: 'bg-purple-500/20',
    },
    {
      key: 'candidates',
      icon: Users,
      title: 'Candidates',
      color: 'from-orange-500 to-orange-700',
      bgColor: 'bg-orange-500/20',
    },
    {
      key: 'aiRanked',
      icon: BrainCircuit,
      title: 'AI Ranked',
      color: 'from-pink-500 to-pink-700',
      bgColor: 'bg-pink-500/20',
    },
    {
      key: 'interviews',
      icon: Calendar,
      title: 'Interviews',
      color: 'from-cyan-500 to-cyan-700',
      bgColor: 'bg-cyan-500/20',
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-5 mb-8">
      {loading ? (
        statItems.map((_, idx) => <LoadingSkeleton key={idx} type="stat" />)
      ) : (
        statItems.map((item) => {
          const Icon = item.icon;
          const value = stats?.[item.key] ?? 0;
          return (
            <div
              key={item.key}
              className="group bg-black/30 backdrop-blur-md border border-red-900/30 rounded-2xl p-6 hover:border-red-700/40 hover:shadow-xl hover:shadow-red-900/20 transition-all duration-300 transform hover:-translate-y-1"
            >
              <div
                className={`w-12 h-12 rounded-xl bg-gradient-to-br ${item.color} flex items-center justify-center mb-4 shadow-lg`}
              >
                <Icon size={24} className="text-white" />
              </div>
              <p className="text-3xl font-bold text-white mb-1">{value}</p>
              <p className="text-sm text-gray-400 mb-1">{item.title}</p>
              <p className="text-xs text-gray-500">{item.trend}</p>
            </div>
          );
        })
      )}
    </div>
  );
};

export default StatsCards;
