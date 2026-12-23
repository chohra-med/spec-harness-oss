import AsyncStorage from '@react-native-async-storage/async-storage';

export type Expense = { id: string; title: string; cents: number; createdAt: string };

export const STORAGE_KEY = 'pocket-ledger/expenses';

export function addExpense(list: Expense[], title: string, cents: number, now = new Date()): Expense[] {
  const expense = { id: `${now.getTime()}-${list.length}`, title: title.trim(), cents, createdAt: now.toISOString() };
  return [expense, ...list];
}

export function removeExpense(list: Expense[], id: string): Expense[] {
  return list.filter((expense) => expense.id !== id);
}

export function totalCents(list: Expense[]): number {
  return list.reduce((sum, expense) => sum + expense.cents, 0);
}

export async function loadExpenses(): Promise<Expense[]> {
  const raw = await AsyncStorage.getItem(STORAGE_KEY);
  return raw ? (JSON.parse(raw) as Expense[]) : [];
}

export async function saveExpenses(list: Expense[]): Promise<void> {
  await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(list));
}
