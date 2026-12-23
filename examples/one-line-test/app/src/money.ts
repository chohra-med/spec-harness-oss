/** Parses what the user typed ("12.50") into cents. Returns null when it is not an amount. */
export function parseAmount(text: string): number | null {
  const trimmed = text.trim();
  if (!/^\d+(\.\d{1,2})?$/.test(trimmed)) return null;
  return Math.round(Number(trimmed) * 100);
}

export function formatAmount(cents: number): string {
  return `€${(cents / 100).toFixed(2)}`;
}
