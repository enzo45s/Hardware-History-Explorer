// Local catalog assets travel with backups; external logos retain URL validation.
export function manufacturerLogoUrl(value) {
  if (typeof value !== 'string') return null;
  if (/^\/media\/[A-Za-z0-9][A-Za-z0-9._-]{0,119}$/.test(value)) return value;
  try {
    const url = new URL(value);
    return ['http:', 'https:'].includes(url.protocol) && !url.username && !url.password ? url.href : null;
  } catch { return null; }
}
