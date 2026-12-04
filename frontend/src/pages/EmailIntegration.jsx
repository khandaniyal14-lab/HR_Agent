import React, { useEffect, useState } from 'react';
import { getEmailStatus, disconnectEmail, saveAuditEmail, getAuditEmail } from '../services/api';

export default function EmailIntegration({ auth, onStatusChange }) {
  const [status, setStatus] = useState(null);
  const [companyEmail, setCompanyEmail] = useState('');
  const [auditEmail, setAuditEmail] = useState('');
  const [loading, setLoading] = useState(true);
  const [disconnecting, setDisconnecting] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    fetchStatus();
  }, [auth?.token]);

  async function fetchStatus() {
    setLoading(true);
    setError("");
    setMessage("");

    try {
      const [emailStatus, audit] = await Promise.all([
        getEmailStatus(auth.token),
        getAuditEmail(auth.token),
      ]);
     
      setStatus(emailStatus);

      setAuditEmail(audit?.email || "");

      if (onStatusChange) {
        onStatusChange(emailStatus);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleConnect(e) {
    e.preventDefault();

    setError("");
    setMessage("");

    if (!companyEmail.trim()) {
      setError("Please enter your company email");
      return;
    }


    const apiUrl = window.location.port === '8000' ? '' : 'http://localhost:8000';
    fetch(`${apiUrl}/email/google/connect`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        ...(auth?.token ? { Authorization: `Bearer ${auth.token}` } : {}),
      },
      body: JSON.stringify({ company_email: companyEmail.trim() }),
    })
      .then(async (response) => {
        const payload = await response.json().catch(() => ({}));
        if (!response.ok) {
          throw new Error(payload?.detail || 'Could not start the Gmail connection');
        }
        window.location.href = payload.authorization_url;
      })
      .catch((err) => {
        setError(err.message || 'Could not start the Gmail connection');
      });
  }

  async function handleDisconnect() {
    if (!confirm('Are you sure you want to disconnect this email integration?')) {
      return;
    }

    setDisconnecting(true);
    setError('');
    setMessage('');

    try {
      await disconnectEmail(auth.token);
      setMessage('Email disconnected successfully');
      setCompanyEmail('');
      await fetchStatus();
    } catch (err) {
      setError(err.message);
    } finally {
      setDisconnecting(false);
    }
  }

  async function handleSaveAuditEmail(e) {
    e.preventDefault();

    setError('');
    setMessage('');

    if (!auditEmail.trim()) {
      setError('Please enter an audit email');
      return;
    }

    try {
      await saveAuditEmail(auditEmail.trim(), auth?.token);
      setMessage('Audit email saved successfully');
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">Inbox</p>
          <h2>Email integration</h2>
          <p>Connect the company Gmail account that receives applications.</p>
        </div>
        <div className="workspace-context">
          <strong>{status?.connected ? 'Connected' : loading ? 'Checking' : 'Not connected'}</strong>
        </div>
      </header>

      {error ? <div className="error-banner"><p>{error}</p></div> : null}
      {message ? <div className="success-banner"><p>{message}</p></div> : null}

      <div className="workspace-grid email-grid">
        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h2 className="text-base font-semibold text-white">Company inbox</h2>
          <p className="mt-1 text-xs text-gray-400">Applications are read from this mailbox.</p>

          {loading ? (
            <p className="mt-4 text-sm text-gray-400">Loading email status...</p>
          ) : status?.connected ? (
            <div className="connected-panel mt-4">
              <div className="connection-details">
                <div className="detail-row">
                  <p className="detail-label">Company email</p>
                  <p className="detail-value">{status.company_email}</p>
                </div>
                <div className="detail-row">
                  <p className="detail-label">Provider</p>
                  <p className="detail-value">{status.provider}</p>
                </div>
                {status.token_expiry ? (
                  <div className="detail-row">
                    <p className="detail-label">Token expiry</p>
                    <p className="detail-value">{new Date(status.token_expiry).toLocaleDateString()}</p>
                  </div>
                ) : null}
              </div>
              <button className="danger-btn" type="button" onClick={handleDisconnect} disabled={disconnecting}>
                {disconnecting ? 'Disconnecting...' : 'Disconnect'}
              </button>
            </div>
          ) : (
            <form onSubmit={handleConnect} className="connect-form mt-4">
              <label>
                Company email
                <input
                  type="email"
                  value={companyEmail}
                  onChange={(e) => setCompanyEmail(e.target.value)}
                  placeholder="hiring@company.com"
                  required
                />
              </label>
              <button className="primary-btn" type="submit">Connect Google</button>
            </form>
          )}
        </section>

        <section className="rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h2 className="text-base font-semibold text-white">Audit email</h2>
          <p className="mt-1 text-xs text-gray-400">Send a copy of each job audit report to this address.</p>
          <form onSubmit={handleSaveAuditEmail} className="connect-form mt-4">
            <label>
              Audit address
              <input
                type="email"
                value={auditEmail}
                onChange={(e) => setAuditEmail(e.target.value)}
                placeholder="audit@company.com"
                required
              />
            </label>
            <button className="primary-btn" type="submit">Save audit email</button>
          </form>
        </section>
      </div>
    </div>
  );
}
