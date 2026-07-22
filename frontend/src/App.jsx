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
  const [message, setMessage] = useState('');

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
      // Clean up the URL
      window.history.replaceState({}, document.title, window.location.pathname);
      return;
    }

    async function loadProfile() {
      try {
        const profile = await requestJson('/auth/me', {}, auth.token);
        setUser(profile);
        setView('dashboard');
      } catch (error) {
        setMessage(error.message);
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
    setMessage('You have been logged out.');
  }

  async function handleLogin(event) {
    event.preventDefault();
    setLoading(true);
    setMessage('');

    try {
      const data = await requestJson('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });

      const nextAuth = { token: data.access_token, email };
      persistAuth(nextAuth);
      setAuth(nextAuth);
      setView('dashboard');
      setMessage('Welcome back.');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleForgotPassword(event) {
    event.preventDefault();
    setLoading(true);
    setMessage('');

    try {
      const targetEmail = forgotEmail || email;
      const data = await requestJson('/auth/forgot-password', {
        method: 'POST',
        body: JSON.stringify({ email: targetEmail }),
      });
      setMessage(data.message || 'Recovery instructions sent.');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleChangeEmail(event) {
    event.preventDefault();
    setLoading(true);
    setMessage('');

    try {
      const data = await requestJson(
        '/auth/change-email',
        {
          method: 'PUT',
          body: JSON.stringify({ password: currentPassword, new_email: newEmail }),
        },
        auth.token
      );
      setMessage(data.message || 'Email updated successfully.');
      setUser({ ...user, email: data.email });
      setCurrentPassword('');
      setNewEmail('');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleChangePassword(event) {
    event.preventDefault();
    setLoading(true);
    setMessage('');

    if (newPassword !== confirmPassword) {
      setMessage('New password and confirmation do not match.');
      setLoading(false);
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
      setMessage(data.message || 'Password changed successfully.');
      setOldPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <ProtectedRoute isAuthenticated={auth?.token}>
        <Sidebar
          currentView={view}
          onViewChange={setView}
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
          <Dashboard onLogout={handleLogout} onPageChange={setView} />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'email'}>
          <EmailIntegration
            auth={auth}
            onStatusChange={(status) => {
              if (status?.connected) {
                setMessage('Email connected successfully');
              }
            }}
          />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'settings'}>
          <Settings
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
            loading={loading}
          />
        </ProtectedRoute>

        <ProtectedRoute isAuthenticated={auth?.token && view === 'jobs'}>
          <Jobs auth={auth} />
        </ProtectedRoute>

        {message ? <div className="status-banner">{message}</div> : null}
      </main>
    </div>
  );
}
