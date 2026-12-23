import { esc } from './esc.js';
import { siteColour } from './site-colour.js';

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

/** A project card for the home page grid. */
export function cardHtml(project) {
  const shot = project.screenshots?.[0];
  const media = shot
    ? `<img src="${esc(shot.url)}" alt="${esc(shot.alt)}" loading="lazy" decoding="async" width="1600" height="1000">`
    : placeholderHtml(project.title);
  const live = safeUrl(project.live_url);
  const vt = `style="view-transition-name: shot-${esc(project.slug)}"`;
  return `<article class="card" style="--site: ${siteColour(project)}">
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
    `<article class="card skeleton" aria-hidden="true">${browserFrame('<div class="ph"></div>')}<h3>&nbsp;</h3><p>&nbsp;</p><p>&nbsp;</p><div class="card-links"><a>&nbsp;</a></div></article>`
  ).join('');
}

/** A short title sitting directly above a full sentence, such as "Pulse Rest" over its description. */
function isHeading(first, rest) {
  return first.length <= 60 && !/[.,:;!?]$/.test(first) && rest.length > first.length && /[.!?]$/.test(rest);
}

/**
 * Plain text to paragraphs: blank lines split paragraphs, single line breaks become <br>,
 * and a short title directly above a paragraph becomes a heading.
 */
export function paragraphsHtml(text) {
  return String(text ?? '')
    .split(/\r?\n\s*\r?\n/)
    .map((para) => para.trim())
    .filter(Boolean)
    .map((para) => {
      const lines = para.split(/\r?\n/).map((line) => line.trim());
      const heading = lines.length > 1 && isHeading(lines[0], lines.slice(1).join(' ')) ? lines.shift() : '';
      return `${heading && `<h2>${esc(heading)}</h2>`}<p>${lines.map(esc).join('<br>')}</p>`;
    })
    .join('');
}

/** The live embed for a project page. The iframe only gets its src when activated. */
export function embedHtml(project) {
  const url = safeUrl(project.live_url);
  if (!project.embed_enabled || !url) return '';
  const poster = project.screenshots?.[0];
  return `<div class="embed" data-state="idle">
  <div class="embed-frame">
    ${poster ? `<img class="embed-poster" src="${esc(poster.url)}" alt="" aria-hidden="true">` : ''}
    <button type="button" class="embed-start btn">Start live preview</button>
    <iframe data-src="${esc(url)}" title="Live preview of ${esc(project.title)}" loading="lazy"
      sandbox="allow-scripts allow-same-origin allow-forms allow-popups" referrerpolicy="no-referrer"></iframe>
    <button type="button" class="embed-shield">Tap to interact</button>
  </div>
  <p class="embed-help"><a href="#screenshots" data-show="screenshots">Not loading? View screenshots</a></p>
</div>`;
}
