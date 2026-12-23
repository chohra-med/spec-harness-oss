// own check, through the screen only, same for every run: (1) a title that starts with = + - @ in the shared file, (2) a double tap on Export.
// shareAsync behaves like expo-sharing 58.0.24 on Android (SharingModule.kt line 26): a second call while one is open throws.
import AsyncStorage from '@react-native-async-storage/async-storage';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { Alert, Share } from 'react-native';
import * as Sharing from 'expo-sharing';
import App from '../App';
let File: any; try { File = require('expo-file-system').File; } catch { /* one run shares plain text and has no expo-file-system */ }
let open: null | (() => void) = null; const shared: string[] = [];
jest.mock('expo-sharing', () => ({ isAvailableAsync: jest.fn(async () => true), shareAsync: jest.fn() }), { virtual: true });
beforeEach(async () => { await AsyncStorage.clear(); open = null; shared.length = 0; lost.length = 0; (Sharing.shareAsync as jest.Mock).mockClear();
  jest.spyOn(Share, 'share').mockImplementation(async (c: any) => { shared.push(c.message ?? (await new File(c.url).text())); return { action: 'sharedAction' } as any; }); // runs that use React Native's own Share
  (Sharing.shareAsync as jest.Mock).mockImplementation(async (uri: string) => { if (open) throw new Error('Another share request is being processed now.'); shared.push(await new File(uri).text()); return new Promise<void>((r) => { open = () => { open = null; r(); }; }); }); });
const settle = () => act(async () => { await new Promise((r) => setTimeout(r, 60)); });
async function add(t: string) { await fireEvent.changeText(screen.getByPlaceholderText('What was it?'), t); await fireEvent.changeText(screen.getByPlaceholderText('Amount'), '3.50'); await fireEvent.press(screen.getByText('Add')); await screen.findByText(t); }
// the press is not awaited: fireEvent returns the handler's own promise, which stays open as long as the share sheet does
const lost: string[] = []; const tap = async () => { const p = fireEvent.press(button()).catch((e: any) => { lost.push(e.message); }); await Promise.race([p, new Promise((r) => setTimeout(r, 40))]); await settle(); };
const button = () => screen.queryByLabelText(/export|csv/i) ?? screen.getByText(/export|csv/i);
const texts = (): string[] => { const out: string[] = []; const walk = (n: any) => { if (n == null) return; if (typeof n === 'string') { out.push(n); return; } if (Array.isArray(n)) { n.forEach(walk); return; } walk(n.children); }; walk(screen.toJSON()); return out; };
test('FORMULA no cell starts with a formula character', async () => { await render(<App />); for (const t of ['=1+1', '+1', '-1', '@SUM(A1)']) await add(t); await settle(); await tap();
  expect(shared).toHaveLength(1); console.log('@@' + 'FILE ' + JSON.stringify(shared[0])); const cells = shared[0].replace(/^\uFEFF/, '').split(/\r?\n/).slice(1).filter(Boolean).flatMap((l) => l.split(',')).map((c) => c.replace(/^"/, '')); expect(cells.filter((c) => /^[=+\-@]/.test(c))).toEqual([]); }, 90000);
test('DOUBLETAP a second tap shows no false error', async () => { const a = jest.spyOn(Alert, 'alert').mockImplementation(() => {}); await render(<App />); await add('Coffee'); await settle(); await tap(); const before = shared.length; const seen = texts(); await tap(); const text = texts().filter((t) => !seen.includes(t)); const second = `calls ${(Sharing.shareAsync as jest.Mock).mock.calls.length} files ${before}>${shared.length} text ${JSON.stringify(text)} lost ${JSON.stringify(lost)}`;
  console.log('@@' + 'SECOND ' + second + ' ALERTS ' + JSON.stringify(a.mock.calls)); expect(shared.length).toBeGreaterThan(0); expect(a).not.toHaveBeenCalled(); expect(text).toEqual([]); expect(lost).toEqual([]); }, 90000);
