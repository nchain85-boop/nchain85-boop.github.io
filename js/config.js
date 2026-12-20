// Public settings only. Everything in this file is safe to be seen in a browser.
// NEVER put the Supabase "service_role" key here or anywhere else in this repository.

// Supabase: Settings -> API -> Project URL
export const SUPABASE_URL = 'https://YOUR-PROJECT-REF.supabase.co';

// Supabase: Settings -> API -> Project API keys -> "anon" "public"
export const SUPABASE_ANON_KEY = 'YOUR-ANON-PUBLIC-KEY';

// Web3Forms access key (public by design; it can only send mail to you)
export const WEB3FORMS_KEY = '';

// Supabase JavaScript library, pinned to an exact version
export const SUPABASE_JS_URL = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.0/+esm';
