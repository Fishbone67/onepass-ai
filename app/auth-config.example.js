/* Example: fully configured auth-config.js (do NOT commit real secrets here) */
window.OP_AUTH_CONFIG = {
  supabase: {
    url: 'https://YOUR-PROJECT.supabase.co',
    anonKey: 'eyJhbGciOi...your-anon-key'
  },
  oauth: {
    google: true,
    apple: true,
    github: true,
    twitter: true,
    facebook: true
  },
  sms: {
    provider: 'twilio'
  }
};
