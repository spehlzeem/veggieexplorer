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
  const user = await log('garlic');
  await user.click(screen.getByRole('button', { name: /^Pitta/ }));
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

it('starts bare and grows with every plant logged', async () => {
  const { container } = render(<App />);
  const leaves = (strand: string) => container.querySelectorAll(`${strand} .unfurl`).length;
  const growth = () => Number(document.documentElement.style.getPropertyValue('--growth'));
  expect(screen.getByText(/Nothing is growing yet/)).toBeTruthy();
  expect([leaves('.left'), leaves('.wide'), growth()]).toEqual([0, 0, 0]);
  const user = await log('salad');
  expect([leaves('.left'), leaves('.wide'), growth()]).toEqual([5, 5, 5 / 30]);
  expect(screen.queryByText(/Nothing is growing yet/)).toBeNull();
  // Up one side, then across the top. The salad stands behind while dinner is in front.
  await user.click(screen.getByRole('button', { name: 'Dinner' }));
  await log('rice, kale, garlic, peas', user);
  expect([leaves('.left'), leaves('.top-strand'), leaves('.wide')]).toEqual([7, 2, 9]);
  expect(container.querySelectorAll('.meadow img')).toHaveLength(5);
});

it('sows a seed with one tap and leaves the other seeds in place', async () => {
  render(<App />);
  const user = userEvent.setup();
  const beds = () => within(screen.getByRole('list', { name: /sow one|Still seeds/ })).getAllByRole('button').map((b) => b.textContent);
  const before = beds();
  await user.click(screen.getByRole('button', { name: new RegExp(`^Add ${before[0]} to `) }));
  expect(plants()).toEqual([before[0]]);
  expect(beds().slice(0, 5)).toEqual(before.slice(1));
  await user.click(screen.getByRole('button', { name: 'More seeds' }));
  expect(beds()).not.toContain(before[1]);
});

it('turns the garden into a list of illustrated search results that work by pointer or keyboard', async () => {
  render(<App />);
  const user = userEvent.setup();
  await user.type(field(), 'be');
  const results = screen.getByRole('listbox', { name: 'Matching plants' });
  expect(field().getAttribute('aria-controls')).toBe(results.id);
  await user.click(within(results).getByRole('option', { name: /^Beet,/ }));
  expect(plants()).toEqual(['Beet']);
  expect(document.activeElement).toBe(field());
  await user.type(field(), 'pe');
  const next = screen.getAllByRole('option')[1]!;
  await user.keyboard('{ArrowDown}');
  expect(next.getAttribute('aria-selected')).toBe('true');
  await user.keyboard('{Enter}');
  expect(plants()).toEqual(['Beet', next.textContent]);
});

it('lets a person pick individual ingredients from a dish and add the rest without duplicates', async () => {
  render(<App />);
  const user = userEvent.setup();
  await user.type(field(), 'burrito');
  expect(screen.getByRole('option', { name: 'Add burrito (6 plants)' })).toBeTruthy();
  await user.click(screen.getByRole('button', { name: /^Add Black bean to / }));
  expect(screen.getByRole('button', { name: /^Take Black bean out of / })).toBeTruthy();
  tally(1);
  expect(field().value).toBe('burrito');
  await user.click(screen.getByRole('button', { name: /^Add 5 more plants to / }));
  expect(plants()).toEqual(['Black bean', 'Corn', 'Sweet pepper', 'Onion', 'Cilantro', 'Avocado']);
  tally(6);
});

it('prevents a repeat submission of a complete dish, including when a meal is named', async () => {
  render(<App />);
  const user = await log('burrito for lunch');
  await user.click(screen.getByRole('button', { name: 'Dinner' }));
  await user.type(field(), 'burrito for lunch');
  const done = screen.getByRole('option', { name: 'Already in lunch' });
  expect(done.getAttribute('aria-disabled')).toBe('true');
  await user.click(done);
  await user.keyboard('{Enter}');
  expect(field().value).toBe('burrito for lunch');
  expect(plants()).toEqual([]);
  await user.click(screen.getByRole('button', { name: 'Clear' }));
  await user.keyboard('{Escape}');
  await user.click(screen.getByRole('button', { name: 'Undo' }));
  tally(0);
});
