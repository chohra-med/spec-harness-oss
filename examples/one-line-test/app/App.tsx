import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import { FlatList, Pressable, StyleSheet, Text, TextInput, View } from 'react-native';
import { addExpense, Expense, loadExpenses, removeExpense, saveExpenses, totalCents } from './src/expenses';
import { formatAmount, parseAmount } from './src/money';

export default function App() {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [title, setTitle] = useState('');
  const [amount, setAmount] = useState('');

  useEffect(() => {
    loadExpenses().then(setExpenses);
  }, []);

  function update(next: Expense[]) {
    setExpenses(next);
    saveExpenses(next);
  }

  function onAdd() {
    const cents = parseAmount(amount);
    if (!title.trim() || cents === null) return;
    update(addExpense(expenses, title, cents));
    setTitle('');
    setAmount('');
  }

  return (
    <View style={styles.container}>
      <Text style={styles.total} testID="total">{formatAmount(totalCents(expenses))}</Text>
      <TextInput style={styles.input} placeholder="What was it?" value={title} onChangeText={setTitle} />
      <TextInput style={styles.input} placeholder="Amount" keyboardType="decimal-pad" value={amount} onChangeText={setAmount} />
      <Pressable style={styles.button} accessibilityRole="button" onPress={onAdd}>
        <Text style={styles.buttonText}>Add</Text>
      </Pressable>
      <FlatList
        data={expenses}
        keyExtractor={(expense) => expense.id}
        renderItem={({ item }) => (
          <View style={styles.row}>
            <Text style={styles.rowTitle}>{item.title}</Text>
            <Text>{formatAmount(item.cents)}</Text>
            <Pressable onPress={() => update(removeExpense(expenses, item.id))}>
              <Text style={styles.delete}>✕</Text>
            </Pressable>
          </View>
        )}
      />
      <StatusBar style="auto" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#fff', padding: 24, paddingTop: 72 },
  total: { fontSize: 40, fontWeight: '700', marginBottom: 24 },
  input: { borderWidth: 1, borderColor: '#ccc', borderRadius: 8, padding: 12, marginBottom: 12 },
  button: { backgroundColor: '#111', borderRadius: 8, padding: 14, alignItems: 'center', marginBottom: 24 },
  buttonText: { color: '#fff', fontWeight: '600' },
  row: { flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12 },
  rowTitle: { flex: 1 },
  delete: { color: '#b00', fontSize: 18 },
});
