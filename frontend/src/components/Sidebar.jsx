import React from 'react';
import hirelineIcon from '../assets/hireline-icon.png';

export default function Sidebar({ currentView, onViewChange, onLogout }) {
  return (
    <aside className="side-panel">
      <div>
        <div className="brand-block">
          <img className="brand-logo" src={hirelineIcon} alt="" />
          <div>
            <h2>Hireline</h2>
            <p>AI-powered recruitment</p>
          </div>
        </div>

        <p className="nav-label">Menu</p>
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
            Job management
          </button>
          <button
            className={currentView === 'people' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => onViewChange('people')}
          >
            Shortlisted Candidates
          </button>
          <button
            className={currentView === 'email' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => onViewChange('email')}
          >
            Email integration
          </button>
          <button
            className={currentView === 'settings' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => onViewChange('settings')}
          >
            Settings
          </button>
          <button
            className={currentView === 'templates' ? 'nav-btn active' : 'nav-btn'}
            onClick={() => onViewChange('templates')}
          >
            Email Template
          </button>
        </nav>
      </div>

      <button className="ghost-btn side-logout" type="button" onClick={onLogout}>
        Log out
      </button>
    </aside>
  );
}
