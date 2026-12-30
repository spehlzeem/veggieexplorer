import type { ReactNode } from 'react';
import { CHARTS } from '../data/charts';
import { cousins, plantById } from '../data/plants';
import { plantHref } from '../lib/hooks';
import type { Meal } from '../lib/meals';
import { changesWithHeat, DOSHAS, pullOf, signs } from '../lib/moods';
import { Mark } from './PlateTable';

interface Props {
  id: string;
  raw: boolean;
  /** Plants eaten this week, to point out which relatives you have already met. */
  week: Map<string, Meal>;
  heading: 'h1' | 'h2';
  children?: ReactNode;
}

const EFFECT = { [-1]: 'settles', 0: 'mild', 1: 'stirs' } as const;

export function PlantStory({ id, raw, week, heading: Heading, children }: Props) {
  const plant = plantById(id);
  const { story } = plant;
  const pull = pullOf(plant, raw);
  const kin = cousins(id);
  const met = kin.filter((k) => week.has(k.id)).length;
  const sources = [...(story?.sources ?? []), ...(pull ? (plant.charts ?? CHARTS) : [])];

  return (
    <article className="story" aria-labelledby={`story-${id}`}>
      <header>
        <Heading id={`story-${id}`} tabIndex={-1}>{plant.name}</Heading>
        {story ? <p className="latin"><em>{story.latin}</em>, {story.family}</p> : <p className="latin">Its story is still to be written.</p>}
        {children}
      </header>
      {story && (
        <div className="prose">
          <p className="lead">{story.description}</p>
          <p>{story.history}</p>
          <h3>How it lives</h3>
          <p>{story.living}</p>
          <h3>Look closer</h3>
          <p>{story.look}</p>
          <h3>In the kitchen</h3>
          <p>{story.kitchen}</p>
        </div>
      )}
      <dl className="facts">
        {story && <div><dt>You eat</dt><dd>{story.part}</dd></div>}
        {story && <div><dt>It feeds you</dt><dd>{story.feeds}</dd></div>}
        <div>
          <dt>In Ayurveda{changesWithHeat(plant) ? (raw ? ', raw' : ', cooked') : ''}</dt>
          <dd>
            {pull ? (
              <ul className="pulls">{DOSHAS.map((d, i) => <li key={d.id}><Mark sign={signs(pull)[i]} /> <span aria-hidden="true">{EFFECT[signs(pull)[i] ?? 0]}</span> {d.name.toLowerCase()}</li>)}</ul>
            ) : 'No chart we trust covers it.'}
          </dd>
        </div>
        {story && <div><dt>In Chinese medicine</dt><dd>{story.nature}</dd></div>}
        {!!kin.length && (
          <div>
            <dt>Relatives{met > 0 && <span className="new"> · {met} eaten this week</span>}</dt>
            <dd className="kin">{kin.map((k) => <a key={k.id} href={plantHref(k.id)}>{k.name}</a>)}</dd>
          </div>
        )}
        {!!sources.length && (
          <div>
            <dt className="sr">Sources</dt>
            <dd>
              <details>
                <summary>{sources.length} sources</summary>
                <ul>{sources.map((s) => <li key={s.url + s.title}><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a></li>)}</ul>
              </details>
            </dd>
          </div>
        )}
      </dl>
    </article>
  );
}
