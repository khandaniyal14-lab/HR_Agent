import React, { useEffect, useState } from 'react';
import { getEmailTemplates, saveEmailTemplate } from '../services/api';

const EMPTY = {
  REGISTRATION: { subject: '', body: '', placeholders: [] },
  SCHEDULE: { subject: '', body: '', placeholders: [] },
};

export default function EmailTemplates({ auth }) {
  const [templates, setTemplates] = useState(EMPTY);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;

    async function load() {
      setLoading(true);
      setError('');
      try {
        const rows = await getEmailTemplates(auth.token);
        if (cancelled) return;
        const next = { ...EMPTY };
        for (const row of rows) {
          next[row.kind] = row;
        }
        setTemplates(next);
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [auth.token]);

  function updateField(kind, field, value) {
    setTemplates((current) => ({
      ...current,
      [kind]: { ...current[kind], [field]: value },
    }));
  }

  async function handleSave(event, kind) {
    event.preventDefault();
    const template = templates[kind];
    if (!template.subject.trim() || !template.body.trim()) {
      setError('Subject and message are both required.');
      setMessage('');
      return;
    }
    setSaving(kind);
    setError('');
    setMessage('');
    try {
      const saved = await saveEmailTemplate(kind, template, auth.token);
      setTemplates((current) => ({ ...current, [kind]: { ...current[kind], ...saved } }));
      setMessage(kind === 'REGISTRATION'
        ? 'Registration email saved.'
        : 'Schedule email saved.');
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving('');
    }
  }

  const cards = [
    {
      kind: 'REGISTRATION',
      title: 'Candidate registration',
      detail: 'Sent when a candidate profile is created.',
    },
    {
      kind: 'SCHEDULE',
      title: 'Interview schedule',
      detail: 'Sent when an interview is scheduled.',
    },
  ];

  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">Messages</p>
          <h2>Email templates</h2>
          <p>Set the emails Hireline sends for a new profile and for an interview.</p>
        </div>
      </header>

      {error ? <div className="error-banner"><p>{error}</p></div> : null}
      {message ? <div className="success-banner"><p>{message}</p></div> : null}

      {loading ? (
        <p className="text-sm text-gray-400">Loading templates...</p>
      ) : (
        <div className="settings-grid">
          {cards.map((card) => {
            const template = templates[card.kind];
            return (
              <section key={card.kind} className="settings-card rounded-2xl border border-white/10 bg-white/[0.03] p-5">
                <h3 className="text-base font-semibold text-white">{card.title}</h3>
                <p className="mt-1 text-xs text-gray-400">{card.detail}</p>
                <p className="mt-3 text-xs text-gray-400">
                  Placeholders: {(template.placeholders || []).map((name) => `{${name}}`).join('  ')}
                </p>
                <form className="form-stack" onSubmit={(event) => handleSave(event, card.kind)}>
                  <label>
                    Subject
                    <input
                      type="text"
                      value={template.subject}
                      maxLength={180}
                      onChange={(event) => updateField(card.kind, 'subject', event.target.value)}
                      required
                    />
                  </label>
                  <label>
                    Message
                    <textarea
                      value={template.body}
                      rows={12}
                      maxLength={5000}
                      onChange={(event) => updateField(card.kind, 'body', event.target.value)}
                      required
                    />
                  </label>
                  <button className="primary-btn" type="submit" disabled={Boolean(saving)}>
                    {saving === card.kind ? 'Saving...' : 'Save template'}
                  </button>
                </form>
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
