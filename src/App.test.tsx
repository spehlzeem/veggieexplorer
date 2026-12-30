import { cleanup, render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { App } from './App';
import { forgetMemory } from './lib/store';

beforeEach(() => { localStorage.clear(); forgetMemory(); });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

const log = async (text: string) => {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText(/say it plainly/i), `${text}{Enter}`);
  return user;
};
const bed = () => within(screen.getByRole('list', { name: 'Plants in this meal' })).queryAllByRole('button').map((b) => b.textContent?.trim());
const reload = () => { cleanup(); forgetMemory(); render(<App />); };

it('logs a meal and still has it after a reload', async () => {
  render(<App />);
  await log('a burrito');
  expect(screen.getByText('6 of 30 plants this week')).toBeTruthy();
  reload();
  expect(screen.getByText('6 of 30 plants this week')).toBeTruthy();
  expect(bed()).toEqual(['Black bean', 'Corn', 'Sweet pepper', 'Onion', 'Cilantro', 'Avocado']);
});

it('counts a repeated plant once and says so', async () => {
  render(<App />);
  await log('onion and kale for breakfast');
  await log('a burrito for dinner');
  expect(screen.getByText('7 of 30 plants this week')).toBeTruthy();
  expect(screen.getByText(/grew the vine by 5 knots. Onion already counted this week/)).toBeTruthy();
});

it('takes a plant out, puts it back, and remembers cooked or raw', async () => {
  render(<App />);
  const user = await log('a salad');
  await user.click(screen.getByRole('button', { name: 'Carrot' }));
  await user.click(screen.getByRole('button', { name: 'Cooked' }));
  expect(screen.getByText('All three are at ease with this meal. Enjoy it.')).toBeTruthy();
  await user.click(screen.getByRole('button', { name: 'Take it out of the meal' }));
  expect(bed()).not.toContain('Carrot');
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  reload();
  await user.click(screen.getByRole('button', { name: 'Carrot' }));
  expect(screen.getByRole('button', { name: 'Cooked' }).getAttribute('aria-pressed')).toBe('true');
});

it('asks before planting a word it does not know', async () => {
  render(<App />);
  const user = await log('salsify and chicken');
  expect(bed()).toEqual([]);
  await user.click(screen.getByRole('button', { name: 'No, leave out chicken' }));
  await user.click(screen.getByRole('button', { name: 'Yes, plant salsify' }));
  expect(bed()).toEqual(['Salsify']);
  expect(screen.getByText('1 of 30 plants this week')).toBeTruthy();
});

it('opens a new meal on a plant that has a story', async () => {
  render(<App />);
  await log('oats and garlic');
  expect(screen.getByRole('heading', { name: 'Garlic' })).toBeTruthy();
});

it('deletes a meal and can undo it', async () => {
  render(<App />);
  const user = await log('okra');
  await user.click(screen.getByRole('button', { name: 'Delete meal' }));
  expect(screen.getByText('0 of 30 plants this week')).toBeTruthy();
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  expect(bed()).toEqual(['Okra']);
});

it('logs to an earlier day without touching today', async () => {
  render(<App />);
  const user = userEvent.setup();
  await user.click(screen.getByRole('button', { name: 'Day before' }));
  await log('okra');
  expect(bed()).toEqual(['Okra']);
  await user.click(screen.getByRole('button', { name: 'Day after' }));
  expect(bed()).toEqual([]);
});

it('says so when the browser will not save', async () => {
  vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => { throw new Error('full'); });
  render(<App />);
  await log('okra');
  expect(screen.getByRole('alert').textContent).toMatch(/not letting me save/);
  expect(bed()).toEqual(['Okra']);
});

it('reads any plant in the field guide without logging it', async () => {
  // jsdom has no dialog methods, so stand in for the browser's.
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  HTMLDialogElement.prototype.close = function () { this.open = false; this.dispatchEvent(new Event('close')); };
  render(<App />);
  const user = userEvent.setup();
  await user.click(screen.getByRole('button', { name: 'Saffron' }));
  const reader = within(screen.getByRole('dialog', { name: 'Plant story' }));
  expect(reader.getByRole('heading', { name: 'Saffron' })).toBeTruthy();
  expect(reader.queryByRole('button', { name: 'Take it out of the meal' })).toBeNull();
  await user.click(reader.getByRole('button', { name: 'Next plant' }));
  expect(reader.queryByRole('heading', { name: 'Saffron' })).toBeNull();
  await user.click(reader.getByRole('button', { name: 'Close' }));
  expect(screen.queryByRole('dialog')).toBeNull();
  expect(screen.getByText('0 of 30 plants this week')).toBeTruthy();
});

it('points out cousins already eaten this week', async () => {
  render(<App />);
  await log('carrot, celery and cumin');
  expect(screen.getByText('You have eaten 2 of them this week.')).toBeTruthy();
});
