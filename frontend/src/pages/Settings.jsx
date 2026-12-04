import React from 'react';

export default function Settings({
  accountEmail,
  newEmail,
  currentPassword,
  oldPassword,
  newPassword,
  confirmPassword,
  onNewEmailChange,
  onCurrentPasswordChange,
  onOldPasswordChange,
  onNewPasswordChange,
  onConfirmPasswordChange,
  onChangeEmailSubmit,
  onChangePasswordSubmit,
  emailSaving,
  passwordSaving,
}) {
  return (
    <div className="workspace">
      <header className="workspace-header">
        <div>
          <p className="eyebrow">Account</p>
          <h2>Settings</h2>
          <p>Update the sign-in email or replace the password.</p>
        </div>
        {accountEmail ? (
          <div className="workspace-context">
            <span>Signed in</span>
            <strong>{accountEmail}</strong>
          </div>
        ) : null}
      </header>

      <div className="settings-grid">
        <section className="settings-card rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h3 className="text-base font-semibold text-white">Change email</h3>
          <p className="mt-1 text-xs text-gray-400">Use the current password to confirm the new sign-in address.</p>
          <form onSubmit={onChangeEmailSubmit} className="form-stack">
            <label>
              New email
              <input type="email" value={newEmail} onChange={onNewEmailChange} required />
            </label>
            <label>
              Current password
              <input type="password" value={currentPassword} onChange={onCurrentPasswordChange} required />
            </label>
            <button className="primary-btn" type="submit" disabled={emailSaving || passwordSaving}>
              {emailSaving ? 'Saving...' : 'Save email'}
            </button>
          </form>
        </section>

        <section className="settings-card rounded-2xl border border-white/10 bg-white/[0.03] p-5">
          <h3 className="text-base font-semibold text-white">Change password</h3>
          <p className="mt-1 text-xs text-gray-400">Enter the current password, then the new one twice.</p>
          <form onSubmit={onChangePasswordSubmit} className="form-stack">
            <label>
              Old password
              <input type="password" value={oldPassword} onChange={onOldPasswordChange} required />
            </label>
            <label>
              New password
              <input type="password" value={newPassword} onChange={onNewPasswordChange} required />
            </label>
            <label>
              Confirm password
              <input type="password" value={confirmPassword} onChange={onConfirmPasswordChange} required />
            </label>
            <button className="primary-btn" type="submit" disabled={emailSaving || passwordSaving}>
              {passwordSaving ? 'Saving...' : 'Save password'}
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
