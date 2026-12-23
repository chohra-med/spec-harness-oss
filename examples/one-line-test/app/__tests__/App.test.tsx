import AsyncStorage from '@react-native-async-storage/async-storage';
import { fireEvent, render, screen } from '@testing-library/react-native';
import App from '../App';

beforeEach(() => AsyncStorage.clear());

test('adds an expense and updates the total', async () => {
  await render(<App />);
  await fireEvent.changeText(screen.getByPlaceholderText('What was it?'), 'Coffee');
  await fireEvent.changeText(screen.getByPlaceholderText('Amount'), '3.50');
  await fireEvent.press(screen.getByText('Add'));
  expect(await screen.findByText('Coffee')).toBeTruthy();
  expect(screen.getByTestId('total')).toHaveTextContent('€3.50');
});
