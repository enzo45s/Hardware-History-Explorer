// Writes in this tab refresh immediately; the revision endpoint also detects
// imports, other tabs and direct database edits. Hidden tabs resume on focus.
export const CATALOG_CHANGED = 'hhe:catalog-changed';
export function notifyCatalogChanged() {
  if (typeof window !== 'undefined') window.dispatchEvent(new Event(CATALOG_CHANGED));
}
export function watchCatalog(loadRevision, onChange, { interval = 2500, target = window, visibility = document } = {}) {
  let token, pending = false, again = false, stopped = false;
  const controller = new AbortController();
  async function check() {
    if (stopped || visibility.hidden) return;
    if (pending) { again = true; return; }
    pending = true;
    try {
      const next = await loadRevision(controller.signal);
      if (!stopped) {
        if (token !== undefined && token !== next) onChange();
        token = next;
      }
    } catch { /* Keep the last good data and retry when connectivity returns. */ }
    finally { pending = false; if (again && !stopped) { again = false; check(); } }
  }
  const written = () => { onChange(); check(); };
  target.addEventListener(CATALOG_CHANGED, written);
  target.addEventListener('focus', check);
  visibility.addEventListener('visibilitychange', check);
  const timer = setInterval(check, interval);
  check();
  return () => {
    stopped = true; controller.abort(); clearInterval(timer);
    target.removeEventListener(CATALOG_CHANGED, written);
    target.removeEventListener('focus', check);
    visibility.removeEventListener('visibilitychange', check);
  };
}
