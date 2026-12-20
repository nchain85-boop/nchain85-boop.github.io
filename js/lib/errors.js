/** Turn a Supabase/PostgREST/Storage error into a plain-English message for the admin page. */
export function mapDbError(error) {
  const message = String(error?.message ?? 'unknown error');
  const code = String(error?.code ?? '');
  const status = Number(error?.status ?? error?.statusCode ?? 0);

  if (code === '23505' && /slug/.test(message)) return 'That web address name is already used by another project.';
  if (code === 'PGRST301' || /jwt expired/i.test(message) || status === 401) {
    return 'Your login has expired. Sign in again; your changes are still in the form.';
  }
  if (code === '42501' || /row-level security|permission denied/i.test(message) || status === 403) {
    return "Your account isn't allowed to make changes.";
  }
  if (code === 'PGRST116') {
    return "That item no longer exists, or your account isn't allowed to change it. Reload the page and try again.";
  }
  if (code === '23514' && /slug/.test(message)) {
    return 'The web address name can only use lower-case letters, numbers and single dashes.';
  }
  if (code === '23514' && /live_url/.test(message)) return 'Enter the full web address, starting with https://';
  return `Something went wrong saving: ${message}`;
}
