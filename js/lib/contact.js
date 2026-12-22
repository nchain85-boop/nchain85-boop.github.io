export const SEND_FAILED = "Your enquiry didn't send. Check your connection and try again, or email me directly.";
export const SENT = "Thanks, your enquiry is on its way. I'll reply within two working days.";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

/** Check an enquiry before sending. */
export function validateEnquiry({ name, email, message }) {
  const errors = {};
  if (!String(name ?? '').trim()) errors.name = 'Enter your name';
  if (!EMAIL_RE.test(String(email ?? '').trim())) errors.email = 'Enter an email address like name@example.com';
  if (String(message ?? '').trim().length < 10) errors.message = 'Tell me a little about what you need built';
  return { ok: Object.keys(errors).length === 0, errors };
}

/** Send an enquiry through Web3Forms. Never throws. */
export async function sendEnquiry({ name, email, message, botcheck = '' }, accessKey, fetchImpl = fetch, timeoutMs = 15000) {
  if (botcheck) return { ok: true, message: SENT }; // honeypot filled: pretend it worked
  if (!accessKey) return { ok: false, message: SEND_FAILED };
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetchImpl('https://api.web3forms.com/submit', {
      method: 'POST',
      signal: controller.signal,
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({
        access_key: accessKey,
        subject: `New portfolio enquiry from ${String(name).trim()}`,
        from_name: String(name).trim(),
        email: String(email).trim(),
        message: String(message).trim(),
        botcheck,
      }),
    });
    const data = await res.json().catch(() => ({}));
    return res.ok && data.success !== false ? { ok: true, message: SENT } : { ok: false, message: SEND_FAILED };
  } catch {
    return { ok: false, message: SEND_FAILED };
  } finally {
    clearTimeout(timer);
  }
}
