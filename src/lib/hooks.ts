import { useEffect, useState, type RefObject } from 'react';
import { dayKey } from './days';

export function useToday() {
  const [today, setToday] = useState(() => dayKey(new Date()));
  useEffect(() => {
    const check = () => setToday(dayKey(new Date()));
    const timer = setInterval(check, 60_000);
    document.addEventListener('visibilitychange', check);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', check);
    };
  }, []);
  return today;
}

/** True on screens at least this wide. */
export function useWide(px: number) {
  const query = `(min-width: ${px}px)`;
  const [wide, setWide] = useState(() => window.matchMedia?.(query).matches ?? true);
  useEffect(() => {
    const media = window.matchMedia?.(query);
    const change = () => setWide(media?.matches ?? true);
    media?.addEventListener('change', change);
    return () => media?.removeEventListener('change', change);
  }, [query]);
  return wide;
}

export type Route = { page: 'today' | 'week' | 'guide' } | { page: 'plant'; id: string };

const readRoute = (): Route => {
  const [, page, id] = window.location.hash.split('/');
  if (page === 'plant' && id) return { page, id: decodeURIComponent(id) };
  return { page: page === 'week' || page === 'guide' ? page : 'today' };
};
export const plantHref = (id: string) => `#/plant/${encodeURIComponent(id)}`;

export function useRoute(): Route {
  const [route, setRoute] = useState(readRoute);
  useEffect(() => {
    const change = () => setRoute(readRoute());
    window.addEventListener('hashchange', change);
    return () => window.removeEventListener('hashchange', change);
  }, []);
  return route;
}

/** Marks an element data-still while it is off screen, so its animations rest. */
export function useStillOffscreen(ref: RefObject<HTMLElement | null>) {
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof IntersectionObserver === 'undefined') return;
    const watch = new IntersectionObserver(([entry]) => el.toggleAttribute('data-still', !entry?.isIntersecting));
    watch.observe(el);
    return () => watch.disconnect();
  }, [ref]);
}
