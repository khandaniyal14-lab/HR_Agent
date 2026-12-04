import React from 'react';
import hirelineLogo from '../assets/hireline-logo.png';

export default function Login({ email, password, onEmailChange, onPasswordChange, onSubmit, loading, onForgotPassword }) {
  return (
    <section className="card login-card">
      <div className="card-header login-brand">
        <img className="login-logo" src={hirelineLogo} alt="Hireline. AI-powered recruitment." />
        <p className="login-tagline">Find the right talent. Faster.</p>
      </div>

      <form onSubmit={onSubmit} className="form-stack">
        <label>
          Email
          <input type="email" value={email} onChange={onEmailChange} required />
        </label>

        <label>
          Password
          <input type="password" value={password} onChange={onPasswordChange} required />
        </label>

        <button className="primary-btn" type="submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Login'}
        </button>
      </form>

      <div className="link-row">
        <button type="button" className="text-link" onClick={onForgotPassword}>
          Forgot password?
        </button>
      </div>
    </section>
  );
}
