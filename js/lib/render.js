import { esc } from './esc.js';

/** Return the URL only if it is an https:// address, otherwise ''. */
export function safeUrl(url) {
  return /^https:\/\//i.test(String(url ?? '')) ? String(url) : '';
}

export function projectHref(slug) {
  return `project.html?p=${encodeURIComponent(slug)}`;
}

/** Decorative stand-in when a project has no screenshots. */
export function placeholderHtml(title) {
  const letter = String(title ?? '').trim().charAt(0).toUpperCase() || '·';
  return `<div class="ph" aria-hidden="true"><span>${esc(letter)}</span></div>`;
}

function browserFrame(inner) {
  return `<div class="frame"><div class="chrome" aria-hidden="true"><i></i><i></i><i></i></div>${inner}</div>`;
}

/** A project card for the home page rail. */
export function cardHtml(project) {
  const shot = project.screenshots?.[0];
  const media = shot
    ? `<img src="${esc(shot.url)}" alt="${esc(shot.alt)}" loading="lazy" decoding="async" width="1600" height="1000">`
    : placeholderHtml(project.title);
  const live = safeUrl(project.live_url);
  const vt = `style="view-transition-name: shot-${esc(project.slug)}"`;
  return `<article class="card">
  <a class="card-media" href="${projectHref(project.slug)}" tabindex="-1" aria-hidden="true" ${vt}>${browserFrame(media)}</a>
  <h3><a href="${projectHref(project.slug)}">${esc(project.title)}</a></h3>
  <p>${esc(project.summary)}</p>
  <div class="card-links">
    <a class="link-strong" href="${projectHref(project.slug)}">View project</a>
    ${live ? `<a href="${esc(live)}" target="_blank" rel="noopener">Open live site</a>` : ''}
  </div>
</article>`;
}

/** Skeleton cards shown while content loads. */
export function skeletonCards(n = 3) {
  return Array.from({ length: n }, () =>
    `<article class="card skeleton" aria-hidden="true">${browserFrame('<div class="ph"></div>')}<h3>&nbsp;</h3><p>&nbsp;</p></article>`
  ).join('');
}
