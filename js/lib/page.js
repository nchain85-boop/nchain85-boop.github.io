/** Split an admin-entered headline into its two display lines. The first line break divides them. */
export function headlineParts(text) {
  const [first = '', ...rest] = String(text ?? '').split(/\r?\n/);
  return [first.trim(), rest.map((s) => s.trim()).filter(Boolean).join(' ')];
}

/** Fill the shared page elements (name, headline, intro, bio, skills, email) from site settings. */
export function applySettings(settings, doc = document) {
  const s = settings ?? {};
  doc.querySelectorAll('[data-bind]').forEach((el) => {
    const value = s[el.dataset.bind];
    if (value) el.textContent = value;
  });

  const h1 = doc.getElementById('headline');
  if (h1 && s.headline) {
    const [l1, l2] = headlineParts(s.headline);
    h1.querySelector('.l1').textContent = l1;
    const second = h1.querySelector('.l2');
    second.textContent = l2;
    second.hidden = !l2;
  }

  const skills = doc.querySelector('.skills');
  if (skills && s.skills?.length) {
    skills.replaceChildren(...s.skills.map((name) => {
      const li = doc.createElement('li');
      li.textContent = name;
      return li;
    }));
    doc.querySelector('.skills-wrap').hidden = false;
  }

  const about = doc.getElementById('about');
  // About is shown by default (the usual case) so it doesn't push the page down when it fills in.
  if (about && !s.bio && !s.skills?.length) {
    about.hidden = true;
    doc.querySelector('a[href="#about"]')?.setAttribute('hidden', '');
  }

  doc.querySelectorAll('.email-link').forEach((a) => {
    if (!s.contact_email) return;
    a.textContent = s.contact_email;
    a.href = `mailto:${s.contact_email}`;
    a.closest('[hidden]')?.removeAttribute('hidden');
  });

  if (s.display_name && doc.body.classList.contains('home')) {
    doc.title = `${s.display_name} | Websites and web apps`;
  }
}
