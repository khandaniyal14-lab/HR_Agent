import React from 'react';

export default function Settings({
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
  loading,
}) {
  return (
    <section className="card settings-card">
      <div className="card-header">
        <p className="eyebrow">Preferences</p>
        <h1>Account settings</h1>
        <p>Update your contact details and secure your account.</p>
      </div>

      <div className="settings-grid">
        <form onSubmit={onChangeEmailSubmit} className="form-stack">
          <h3>Change email</h3>
          <label>
            New email
            <input type="email" value={newEmail} onChange={onNewEmailChange} required />
          </label>
          <label>
            Current password
            <input type="password" value={currentPassword} onChange={onCurrentPasswordChange} required />
          </label>
          <button className="primary-btn" type="submit" disabled={loading}>
            Save
          </button>
        </form>

        <form onSubmit={onChangePasswordSubmit} className="form-stack">
          <h3>Change password</h3>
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
          <button className="primary-btn" type="submit" disabled={loading}>
            Save
          </button>
        </form>
      </div>
    </section>
  );
}
