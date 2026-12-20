export const MAX_SIDE = 1600;
export const MAX_BYTES = 5 * 1024 * 1024;

/** Scale dimensions down (never up) so the longest side is at most max. */
export function fitWithin(width, height, max = MAX_SIDE) {
  const scale = Math.min(1, max / Math.max(width, height));
  return { width: Math.round(width * scale), height: Math.round(height * scale) };
}

/** Storage path for a new screenshot of a project. */
export function screenshotPath(projectId, now = Date.now(), rand = Math.random) {
  const id = Array.from({ length: 6 }, () => Math.floor(rand() * 36).toString(36)).join('');
  return `projects/${projectId}/${now}-${id}.webp`;
}

/** Browser only: shrink an image file and re-encode it as WebP. */
export async function compressToWebp(file, quality = 0.82) {
  if (!file?.type?.startsWith('image/')) throw new Error("That file isn't an image.");
  let bitmap;
  try {
    bitmap = await createImageBitmap(file);
  } catch {
    throw new Error("That image couldn't be read. Try saving it as PNG or JPEG first.");
  }
  const { width, height } = fitWithin(bitmap.width, bitmap.height);
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  canvas.getContext('2d').drawImage(bitmap, 0, 0, width, height);
  bitmap.close?.();
  const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/webp', quality));
  if (!blob || blob.type !== 'image/webp') {
    // Safari before 17 can't encode WebP: fall back to JPEG.
    const jpeg = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', quality));
    if (!jpeg) throw new Error("That image couldn't be converted.");
    return jpeg;
  }
  if (blob.size > MAX_BYTES) throw new Error('That image is still over 5 MB after shrinking.');
  return blob;
}
