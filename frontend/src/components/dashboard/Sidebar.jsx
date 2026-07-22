
import React from 'react';
import { Layout, Briefcase, FileText, Users, Mail, Settings } from 'lucide-react';

const Sidebar = ({ activePage, onPageChange }) => {
  const pages = [
    { id: 'dashboard', name: 'Dashboard', icon: Layout },
    { id: 'jobs', name: 'Jobs', icon: Briefcase },
    { id: 'applications', name: 'Applications', icon: FileText },
    { id: 'candidates', name: 'Candidates', icon: Users },
    { id: 'email', name: 'Email Integration', icon: Mail },
    { id: 'settings', name: 'Settings', icon: Settings },
  ];

  return (
    <aside className="w-72 bg-black/40 backdrop-blur-md border-r border-red-900/30 flex flex-col">
      <div className="flex-1 py-8 px-4">
        <nav className="flex flex-col gap-2">
          {pages.map((page) => {
            const Icon = page.icon;
            const isActive = activePage === page.id;
            return (
              <button
                key={page.id}
                onClick={() => onPageChange(page.id)}
                className={`flex items-center gap-3 px-4 py-4 rounded-xl transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-red-700/90 to-red-900/90 text-white shadow-lg shadow-red-900/30'
                    : 'text-gray-400 hover:bg-white/5 hover:text-white'
                }`}
              >
                <Icon size={22} />
                <span className="font-medium">{page.name}</span>
              </button>
            );
          })}
        </nav>
      </div>
    </aside>
  );
};

export default Sidebar;
