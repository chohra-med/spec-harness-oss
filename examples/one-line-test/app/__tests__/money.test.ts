import { formatAmount, parseAmount } from '../src/money';

test('parses a typed amount into cents', () => {
  expect(parseAmount('12.50')).toBe(1250);
  expect(parseAmount(' 3 ')).toBe(300);
});

test('rejects text that is not an amount', () => {
  expect(parseAmount('abc')).toBeNull();
  expect(parseAmount('12,50')).toBeNull();
  expect(parseAmount('')).toBeNull();
});

test('formats cents as euros', () => {
  expect(formatAmount(1250)).toBe('€12.50');
});
