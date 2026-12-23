import AsyncStorage from '@react-native-async-storage/async-storage';
import { addExpense, loadExpenses, removeExpense, saveExpenses, STORAGE_KEY, totalCents } from '../src/expenses';

const now = new Date('2026-12-01T10:00:00Z');

beforeEach(() => AsyncStorage.clear());

test('adds the newest expense first', () => {
  const list = addExpense(addExpense([], 'Coffee', 350, now), 'Train', 4900, now);
  expect(list.map((expense) => expense.title)).toEqual(['Train', 'Coffee']);
});

test('removes one expense by id', () => {
  const list = addExpense([], 'Coffee', 350, now);
  expect(removeExpense(list, list[0].id)).toEqual([]);
});

test('sums the total in cents', () => {
  expect(totalCents(addExpense(addExpense([], 'Coffee', 350, now), 'Train', 4900, now))).toBe(5250);
});

test('saves and loads the list', async () => {
  const list = addExpense([], 'Coffee', 350, now);
  await saveExpenses(list);
  expect(await AsyncStorage.getItem(STORAGE_KEY)).toContain('Coffee');
  expect(await loadExpenses()).toEqual(list);
});
