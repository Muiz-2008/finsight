/** Formats the local calendar date. toISOString() converts to UTC first, which shifts the day. */
function toIsoDate(d: Date): string {
  const year = String(d.getFullYear()).padStart(4, "0");
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function startOfMonth(d = new Date()): string {
  return toIsoDate(new Date(d.getFullYear(), d.getMonth(), 1));
}

export function today(): string {
  return toIsoDate(new Date());
}

/** ISO date string N months before today, first-of-month. */
export function monthsAgoStart(months: number): string {
  const d = new Date();
  d.setDate(1);
  d.setMonth(d.getMonth() - (months - 1));
  return toIsoDate(d);
}

export function daysAgo(days: number): string {
  const d = new Date();
  d.setDate(d.getDate() - days);
  return toIsoDate(d);
}
