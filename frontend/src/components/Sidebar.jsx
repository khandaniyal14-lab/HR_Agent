import React from 'react';

export default function Sidebar({ currentView, onViewChange, onLogout }) {
  return (
    <aside className="side-panel">
      <div className="brand-block">
        <div className="brand-mark">HR</div>
        <div>
          <h2>HR Agent</h2>
          <p>Executive workspace</p>
        </div>
      </div>

      <nav className="nav-links">
        <button
          className={currentView === 'dashboard' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => onViewChange('dashboard')}
        >
          Dashboard
        </button>
        <button
          className={currentView === 'jobs' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => onViewChange('jobs')}
        >
          Job Management
        </button>
        <button
          className={currentView === 'email' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => onViewChange('email')}
        >
          Email Integration
        </button>
        <button
          className={currentView === 'settings' ? 'nav-btn active' : 'nav-btn'}
          onClick={() => onViewChange('settings')}
        >
          Settings
        </button>
        <button className="nav-btn muted">People</button>
        <button className="nav-btn muted">Reports</button>
      </nav>

      <div className="panel-footer">
        <p>Secure access</p>
        <button className="ghost-btn" onClick={onLogout}>
          Logout
        </button>
      </div>
    </aside>
  );
}
