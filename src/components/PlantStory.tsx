import { useId } from 'react';
import { CHARTS } from '../data/charts';
import { cousins, plantById } from '../data/plants';
import type { Meal, MealPlant } from '../lib/meals';
import { DOSHAS, moodOf, pullOf, pulls } from '../lib/moods';
import { Creature } from './Creature';

const effect = (value: number) => (value < 0 ? 'settles' : value > 0 ? 'stirs' : 'mild');

interface Props {
  eaten: MealPlant;
  /** Plants eaten this week, to point out which cousins you have already met. */
  week: Map<string, Meal>;
  onPrepare: (raw: boolean) => void;
  /** Left out when reading a plant that is not in a meal. */
  onRemove?: () => void;
}

export function PlantStory({ eaten, week, onPrepare, onRemove }: Props) {
  const title = useId();
  const plant = plantById(eaten.id);
  const { story } = plant;
  const pull = pullOf(plant, eaten.raw);
  const kin = cousins(plant.id);
  const met = kin.filter((k) => week.has(k.id)).length;
  const facts = story && [['You are eating', story.part], ['It feeds you', story.feeds], ['In Chinese medicine', story.nature], ['In the kitchen', story.kitchen]];
  const sources = [...(story?.sources ?? []), ...(pull ? (plant.charts ?? CHARTS) : [])];

  return (
    <article className="story" aria-labelledby={title}>
      <div className="story-words">
        <h2 id={title}>{plant.name}</h2>
        {story ? (
          <>
            <p className="latin"><em>{story.latin}</em>, {story.family}</p>
            <p className="description">{story.description}</p>
            <p>{story.history}</p>
            <h3 className="lives">How it lives</h3>
            <p>{story.living}</p>
            <h3 className="lives">Look closer</h3>
            <p>{story.look}</p>
          </>
        ) : (
          <p>Its story and its portrait are still to come. It counts toward your thirty all the same.</p>
        )}
      </div>

      <div className="story-facts">
        {facts && (
          <dl>
            {facts.map(([term, detail]) => (
              <div key={term}><dt>{term}</dt><dd>{detail}</dd></div>
            ))}
            {!!kin.length && (
              <div>
                <dt>Its cousins</dt>
                <dd>
                  {kin.map((k) => k.name).join(', ')}
                  {met > 0 && <span className="met">You have eaten {met} of them this week.</span>}
                </dd>
              </div>
            )}
          </dl>
        )}
        <section aria-label="Doshas">
          <div className="facts-head">
            <h3>What it does to the three</h3>
            {plant.pull?.cooked && plant.pull.raw && (
              <div className="switch" role="group" aria-label="How it was prepared">
                <button type="button" aria-pressed={!eaten.raw} onClick={() => onPrepare(false)}>Cooked</button>
                <button type="button" aria-pressed={eaten.raw} onClick={() => onPrepare(true)}>Raw</button>
              </div>
            )}
          </div>
          {pull ? (
            <ul className="pulls">
              {DOSHAS.map((d, i) => {
                const value = pulls(pull)[i] ?? 0;
                return (
                  <li key={d.id}>
                    <Creature dosha={d.id} mood={moodOf(value).mood} />
                    <span><strong>{d.name}</strong><br />{effect(value)}</span>
                  </li>
                );
              })}
            </ul>
          ) : (
            <p>I have not found a chart that covers it, so the creatures leave it out.</p>
          )}
        </section>
        {onRemove && <button type="button" className="button on-soil" onClick={onRemove}>Take it out of the meal</button>}
        {!!sources.length && (
          <details>
            <summary>Where this comes from</summary>
            <ul>
              {sources.map((s) => (
                <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a></li>
              ))}
            </ul>
          </details>
        )}
      </div>
    </article>
  );
}
