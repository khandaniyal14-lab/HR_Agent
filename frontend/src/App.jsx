import React, { useEffect, useState } from 'react';
import { getStoredAuth, persistAuth, removeAuth } from './utils/auth';
import { requestJson } from './services/api';
import Sidebar from './components/Sidebar';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Settings from './pages/Settings';
import EmailIntegration from './pages/EmailIntegration';
import Jobs from './pages/Jobs';
import People from './pages/People';
import EmailTemplates from './pages/EmailTemplates';

export default function App() {
  const [view, setView] = useState('login');
  const [auth, setAuth] = useState(getStoredAuth);
  const [user, setUser] = useState(null);
  const [email, setEmail] = useState('hr@company.com');
  const [password, setPassword] = useState('admin123');
  const [newEmail, setNewEmail] = useState('');
  const [currentPassword, setCurrentPassword] = useState('');
  const [oldPassword, setOldPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [forgotEmail, setForgotEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [settingsSaving, setSettingsSaving] = useState('');
  const [message, setMessage] = useState('');
  const [messageView, setMessageView] = useState('');

  function showMessage(text, forView) {
    setMessage(text);
    setMessageView(forView);
  }

  function changeView(nextView) {
    if (nextView !== view) {
      setMessage('');
      setMessageView('');
    }
    setView(nextView);
  }

  useEffect(() => {
    if (!auth?.token) {
      setView('login');
      return;
    }

    // Check URL for view parameter (e.g., from OAuth callback)
    const params = new URLSearchParams(window.location.search);
    const urlView = params.get('view');
    if (urlView) {
      setView(urlView);
      if (params.get('connected') === 'true') {
        showMessage('Email connected successfully', urlView);
      }
      window.history.replaceState({}, document.title, window.location.pathname);
      return;
    }

    async function loadProfile() {
      try {
        const profile = await requestJson('/auth/me', {}, auth.token);
        setUser(profile);
        setView('dashboard');
      } catch (error) {
        showMessage(error.message, 'login');
        handleLogout();
      }
    }

    loadProfile();
  }, [auth?.token]);

  function handleLogout() {
    removeAuth();
    setAuth(null);
    setUser(null);
    setView('login');
    showMessage('You have been logged out.', 'login');
  }

  async function handleLogin(event) {
    event.preventDefault();
    setLoading(true);
    showMessage('', 'login');

    try {
      const data = await requestJson('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });

      const nextAuth = { token: data.access_token, email };
      persistAuth(nextAuth);
      setAuth(nextAuth);
      setView('dashboard');
    } catch (error) {
      showMessage(error.message, 'login');
    } finally {
      setLoading(false);
    }
  }

  async function handleForgotPassword(event) {
    event.preventDefault();
    setLoading(true);
    showMessage('', 'login');

    try {
      const targetEmail = forgotEmail || email;
      const data = await requestJson('/auth/forgot-password', {
        method: 'POST',
        body: JSON.stringify({ email: targetEmail }),
      });
      showMessage(data.message || 'Recovery instructions sent.', 'login');
    } catch (error) {
      showMessage(error.message, 'login');
    } finally {
      setLoading(false);
    }
  }

  async function handleChangeEmail(event) {
    event.preventDefault();
    setSettingsSaving('email');
    showMessage('', 'settings');

    try {
      const data = await requestJson(
        '/auth/change-email',
        {
          method: 'PUT',
          body: JSON.stringify({ password: currentPassword, new_email: newEmail }),
        },
        auth.token
      );
      showMessage(data.message || 'Email updated successfully.', 'settings');
      setUser({ ...user, email: data.email });
      setCurrentPassword('');
      setNewEmail('');
    } catch (error) {
      showMessage(error.message, 'settings');
    } finally {
      setSettingsSaving('');
    }
  }

  async function handleChangePassword(event) {
    event.preventDefault();
    setSettingsSaving('password');
    showMessage('', 'settings');

    if (newPassword !== confirmPassword) {
      showMessage('New password and confirmation do not match.', 'settings');
      setSettingsSaving('');
      return;
    }

    try {
      const data = await requestJson(
        '/auth/change-password',
        {
          method: 'PUT',
          body: JSON.stringify({ old_password: oldPassword, new_password: newPassword }),
        },
        auth.token
      );
      showMessage(data.message || 'Password changed successfully.', 'settings');
      setOldPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch (error) {
      showMessage(error.message, 'settings');
    } finally {
      setSettingsSaving('');
    }
  }

  return (
    <div className="app-shell">
      <ProtectedRoute isAuthenticated={auth?.token}>
        <Sidebar
          currentView={view}
          onViewChange={changeView}
          onLogout={handleLogout}
        />
      </ProtectedRoute>

      <main className="content-panel">
        <ProtectedRoute isAuthenticated={!auth?.token} fallback={null}>
          <Login
            email={email}
            password={password}
            onEmailChange={(e) => setEmail(e.target.value)}
            onPasswordChange={(e) => setPassword(e.target.value)}
            onSubmit={handleLogin}
            loading={loading}
            onForgotPassword={handleForgotPassword}
          />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'dashboard'}>
          <Dashboard onLogout={handleLogout} onPageChange={changeView} />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'email'}>
          <EmailIntegration auth={auth} />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'settings'}>
          <Settings
            accountEmail={user?.email || auth?.email}
            newEmail={newEmail}
            currentPassword={currentPassword}
            oldPassword={oldPassword}
            newPassword={newPassword}
            confirmPassword={confirmPassword}
            onNewEmailChange={(e) => setNewEmail(e.target.value)}
            onCurrentPasswordChange={(e) => setCurrentPassword(e.target.value)}
            onOldPasswordChange={(e) => setOldPassword(e.target.value)}
            onNewPasswordChange={(e) => setNewPassword(e.target.value)}
            onConfirmPasswordChange={(e) => setConfirmPassword(e.target.value)}
            onChangeEmailSubmit={handleChangeEmail}
            onChangePasswordSubmit={handleChangePassword}
            emailSaving={settingsSaving === 'email'}
            passwordSaving={settingsSaving === 'password'}
          />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'jobs'}>
          <Jobs auth={auth} />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'people'}>
          <People auth={auth} />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'templates'}>
          <EmailTemplates auth={auth} />
        </ProtectedRoute>

        {message && messageView === view ? <div className="status-banner">{message}</div> : null}
      </main>
    </div>
  );
}
