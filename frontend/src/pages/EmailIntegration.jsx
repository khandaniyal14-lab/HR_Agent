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


    const apiUrl =
      import.meta.env.VITE_API_BASE_URL ||
      "http://localhost:8000";


    window.location.href =
      `${apiUrl}/email/google/connect-browser?company_email=${encodeURIComponent(companyEmail)}`;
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

  if (loading) {
    return (
      <section className="card email-integration-card">
        <div className="card-header">
          <p className="eyebrow">Email Integration</p>
          
          <p>Connect Your Companies Google Email to Process Applicants Applications </p>
        </div>
        <div className="loading-state">
          <p>Loading email status...</p>
        </div>
      </section>
    );
  }

  return (
    <section className="card email-integration-card">
      <div className="card-header">
        <p className="eyebrow">Email Integration</p>
        <p>Connect Your Companies Google Email to Process Applicants Applications </p>
      </div>

      {error && (
        <div className="error-banner">
          <p>{error}</p>
        </div>
      )}

      {message && (
        <div className="success-banner">
          <p>{message}</p>
        </div>
      )}

      {status?.connected ? (
        <div className="connected-panel">
          <div className="status-indicator">
            <div className="status-dot connected"></div>
            <div>
              <p className="status-label">Connection Status</p>
              <p className="status-value success">Connected Successfully</p>
            </div>
          </div>

          <div className="connection-details">
            <div className="detail-row">
              <p className="detail-label">Company Email</p>
              <p className="detail-value">{status.company_email}</p>
            </div>

            <div className="detail-row">
              <p className="detail-label">Provider</p>
              <p className="detail-value">{status.provider}</p>
            </div>

            {status.token_expiry && (
              <div className="detail-row">
                <p className="detail-label">Token Expiry</p>
                <p className="detail-value">
                  {new Date(status.token_expiry).toLocaleDateString()}
                </p>
              </div>
            )}
          </div>

          <button
            className="danger-btn"
            onClick={handleDisconnect}
            disabled={disconnecting}
          >
            {disconnecting ? 'Disconnecting...' : 'Disconnect'}
          </button>
        </div>
      ) : (
        <form onSubmit={handleConnect} className="connect-form">
          <label>
            Company Email
            <input
              type="email"
              value={companyEmail}
              onChange={(e) => setCompanyEmail(e.target.value)}
              placeholder="your.email@company.com"
              required
            />
          </label>

          <button
            className="primary-btn"
            type="submit"
          >
            Connect Google
          </button>
        </form>
      )}

      <form onSubmit={handleSaveAuditEmail} className="connect-form" style={{ marginTop: '1.5rem' }}>
        <label>
          Enter Email to receive Audit Reports of each job
          <input
            type="email"
            value={auditEmail}
            onChange={(e) => setAuditEmail(e.target.value)}
            placeholder="audit@company.com"
            required
          />
        </label>

        <button className="primary-btn" type="submit">
          Save Audit Email
        </button>
      </form>
    </section>
  );
}
