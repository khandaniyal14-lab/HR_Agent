
import React from 'react';
import { Bell } from 'lucide-react';

const NotificationBell = () => {
  return (
    <div className="relative">
      <button className="p-3 bg-white/5 rounded-xl hover:bg-white/10 transition">
        <Bell size={22} className="text-gray-300" />
      </button>
      <span className="absolute top-1 right-1 w-5 h-5 bg-red-500 rounded-full text-xs font-bold flex items-center justify-center">
        3
      </span>
    </div>
  );
};

export default NotificationBell;
