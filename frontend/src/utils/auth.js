export function getStoredAuth() {
  if (typeof window === 'undefined') {
    return null;
  }

  try {
    return JSON.parse(localStorage.getItem('hr_auth'));
  } catch {
    return null;
  }
}

export function persistAuth(auth) {
  localStorage.setItem('hr_auth', JSON.stringify(auth));
}

export function removeAuth() {
  localStorage.removeItem('hr_auth');
}
