import { act, cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { App } from './App';
import { forgetMemory } from './lib/store';

beforeEach(() => {
  localStorage.clear();
  forgetMemory();
  window.location.hash = '';
  vi.stubGlobal('fetch', async () => new Response('<svg></svg>'));
  window.scrollTo = () => {};
  Element.prototype.scrollIntoView = () => {};
});
afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

const field = () => screen.getByRole<HTMLInputElement>('combobox', { name: /^Add to/ });
const log = async (text: string, user = userEvent.setup()) => {
  await user.type(field(), `${text}{Enter}`);
  return user;
};
const plants = () => {
  const row = screen.queryByRole('list', { name: 'Plants in this meal' });
  return row ? within(row).getAllByRole('button').map((b) => b.textContent?.trim()) : [];
};
const tally = (n: number) => expect(screen.getByRole('link', { name: `${n} of 30 plants` })).toBeTruthy();
const reload = () => { cleanup(); forgetMemory(); render(<App />); };
const visit = (hash: string) => act(async () => { window.location.hash = hash; window.dispatchEvent(new HashChangeEvent('hashchange')); });

it('logs a dish with one Enter and still has it after a reload', async () => {
  render(<App />);
  await log('burrito');
  tally(6);
  reload();
  tally(6);
  expect(plants()).toEqual(['Black bean', 'Corn', 'Sweet pepper', 'Onion', 'Cilantro', 'Avocado']);
  expect(screen.getByRole('heading', { name: 'Your burrito, before it was a burrito' })).toBeTruthy();
});

it('keeps the cursor in the field, so plants can go in one after another', async () => {
  render(<App />);
  const user = await log('kal');
  expect(document.activeElement).toBe(field());
  expect(field().value).toBe('');
  await log('carr', user);
  expect(plants()).toEqual(['Kale', 'Carrot']);
});

it('is driven by arrow keys, and Escape closes it', async () => {
  render(<App />);
  const user = userEvent.setup();
  await user.type(field(), 'pe');
  const options = screen.getAllByRole('option');
  expect(options[0]!.getAttribute('aria-selected')).toBe('true');
  await user.keyboard('{ArrowDown}');
  expect(field().getAttribute('aria-activedescendant')).toBe(options[1]!.id);
  await user.keyboard('{Escape}');
  expect(field().getAttribute('aria-expanded')).toBe('false');
  expect(plants()).toEqual([]);
});

it('never invents a plant on Enter, but adds one when asked', async () => {
  render(<App />);
  const user = await log('salsify');
  expect(plants()).toEqual([]);
  await user.keyboard('{ArrowDown}{Enter}');
  expect(plants()).toEqual(['Salsify']);
  tally(1);
});

it('undoes changes one at a time, newest first', async () => {
  render(<App />);
  const user = await log('kale, corn and onion');
  await user.click(screen.getByRole('button', { name: 'Remove Kale' }));
  expect(document.activeElement).toBe(field());
  expect(field().getAttribute('aria-expanded')).toBe('false');
  await user.click(screen.getByRole('button', { name: 'Remove Corn' }));
  expect(plants()).toEqual(['Onion']);
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  expect(plants()).toEqual(['Corn', 'Onion']);
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  expect(plants()).toEqual(['Kale', 'Corn', 'Onion']);
});

it('remembers cooked or raw', async () => {
  render(<App />);
  const user = await log('raw carrot');
  await user.click(screen.getByRole('button', { name: /^Carrot is raw/ }));
  reload();
  expect(screen.getByRole('button', { name: /^Carrot is cooked/ })).toBeTruthy();
});

it('clears a meal and can bring it back', async () => {
  render(<App />);
  const user = await log('okra');
  await user.click(screen.getByRole('button', { name: /^Clear / }));
  tally(0);
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  expect(plants()).toEqual(['Okra']);
});

it('logs to an earlier day without touching today', async () => {
  render(<App />);
  const user = userEvent.setup();
  await user.click(screen.getByRole('button', { name: 'Previous day' }));
  await log('okra', user);
  expect(plants()).toEqual(['Okra']);
  await user.click(screen.getByRole('button', { name: 'Back to today' }));
  expect(plants()).toEqual([]);
});

it('explains a dosha when its creature is pressed', async () => {
  render(<App />);
  await userEvent.setup().click(screen.getByRole('button', { name: /^Pitta/ }));
  expect(screen.getByText(/Fire with a little water/)).toBeTruthy();
});

it('says so when the browser will not save', async () => {
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('full'); });
  render(<App />);
  await log('okra');
  expect(screen.getByRole('alert').textContent).toMatch(/not letting us save/);
  expect(plants()).toEqual(['Okra']);
});

it('shows the week with each plant on its vine', async () => {
  render(<App />);
  await log('kale and corn');
  await visit('#/week');
  expect(screen.getByRole('heading', { name: '2 of 30 plants' })).toBeTruthy();
  expect(screen.getAllByRole('link', { name: 'Kale' }).length).toBeGreaterThan(0);
});

it('finds a plant in the guide, reads it and adds it to a meal', async () => {
  render(<App />);
  await visit('#/guide');
  const user = userEvent.setup();
  await user.type(screen.getByRole('searchbox'), 'saff');
  expect(screen.getByText('1 plants shown')).toBeTruthy();
  expect(screen.getByRole('link', { name: /Saffron/ }).getAttribute('href')).toBe('#/plant/saffron');
  await visit('#/plant/saffron');
  expect(document.activeElement).toBe(screen.getByRole('heading', { name: 'Saffron' }));
  await user.click(screen.getByRole('button', { name: /^Add to today/ }));
  tally(1);
});

it('points out relatives already eaten this week', async () => {
  render(<App />);
  await log('carrot, celery and cumin');
  expect(screen.getByText(/2 eaten this week/)).toBeTruthy();
});
