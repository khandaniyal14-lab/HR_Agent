
import React from 'react';
import { Bell, Mail, User } from 'lucide-react';

const Navbar = ({ onLogout }) => {
  return (
    <nav className="flex items-center justify-between px-8 py-5 bg-black/40 backdrop-blur-md border-b border-red-900/30">
      <div className="flex items-center gap-4">
        <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-red-700 to-red-900 flex items-center justify-center font-bold text-white shadow-lg shadow-red-900/40">
          HR
        </div>
        <div>
          <h1 className="text-xl font-bold text-white">HR AI Agent</h1>
        </div>
      </div>
      <div className="flex items-center gap-5">
        <div className="flex items-center gap-2 px-4 py-2 bg-green-900/20 border border-green-700/30 rounded-xl">
          <Mail size={18} className="text-green-400" />
          <span className="text-sm text-green-300 font-medium">Gmail Connected</span>
        </div>
        <div className="relative">
          <button className="p-3 bg-white/5 rounded-xl hover:bg-white/10 transition">
            <Bell size={22} className="text-gray-300" />
          </button>
          <span className="absolute top-1 right-1 w-5 h-5 bg-red-500 rounded-full text-xs font-bold flex items-center justify-center">3</span>
        </div>
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-red-600 to-pink-600 flex items-center justify-center">
            <User size={20} className="text-white" />
          </div>
          <div className="hidden sm:block">
            <p className="text-sm font-medium text-white">HR Admin</p>
            <p className="text-xs text-gray-400">hr@company.com</p>
          </div>
        </div>
        <button
          onClick={onLogout}
          className="px-4 py-2 bg-white/5 border border-red-900/30 rounded-xl hover:bg-white/10 text-sm text-gray-300 hover:text-white transition"
        >
          Logout
        </button>
      </div>
    </nav>
  );
};

export default Navbar;
