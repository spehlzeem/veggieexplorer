import { useId, useMemo, useRef, useState, type KeyboardEvent, type RefObject } from 'react';
import { plantImage } from '../art/art';
import { offer, type Option } from '../lib/options';
import { PickingGarden } from './PickingGarden';
import type { MealPlant, Slot } from '../lib/meals';
import { Icon } from './Icon';

interface Props {
  label: string;
  feedback: React.ReactNode;
  around: Parameters<typeof offer>[1];
  slot: Slot;
  onView: () => void;
  plateFor: (slot: Slot) => MealPlant[];
  onRemove: (id: string, slot: Slot) => void;
  onAdd: (option: Option) => void;
  inputRef: RefObject<HTMLInputElement | null>;
}

/** Search, dishes and whole lists in one field. A listbox combobox, so it works by keyboard and by screen reader. */
export function Adder({ label, feedback, around, slot, plateFor, onView, onRemove, onAdd, inputRef }: Props) {
  const id = useId();
  const [text, setText] = useState('');
  const [open, setOpen] = useState(false);
  const [at, setAt] = useState<number>();
  const list = useRef<HTMLDivElement>(null);
  const { groups, hint } = useMemo(() => offer(text, around), [text, around]);
  const options = groups.flatMap((g) => g.options);
  // Enter takes the first match, but never invents a new plant or repeats a meal unasked.
  const first = text.trim() && options[0] && options[0].kind !== 'custom' ? 0 : -1;
  const active = at === undefined ? first : Math.min(at, options.length - 1);

  const inGarden = open && !!text.trim() && options.length > 0 && options.every((o) => o.kind === 'plant');
  const preview = text.trim() && options[0]?.kind === 'group' ? options[0] : undefined;
  const oneDish = !!preview && options.length === 1;
  // Keep the whole recipe visible, but offer only the ingredients still missing.
  const target = preview?.slot ?? slot;
  const plate = target === slot ? around.plate : plateFor(target);
  const remaining = preview?.plants.filter((p) => !plate.some((item) => item.id === p.id)).length;
  const complete = remaining === 0;
  const partial = !!preview && remaining !== preview.plants.length;
  const noun = remaining === 1 ? 'plant' : 'plants';
  const dishLabel = !preview ? '' : complete ? `Already in ${target}`
    : partial ? `Add ${remaining} remaining ${noun}`
    : `Add ${preview.dish ?? 'all'} (${remaining} ${noun})`;
  const listId = `${id}-list`;

  const type = (value: string) => {
    setText(value);
    setAt(undefined);
    setOpen(true);
  };
  const choose = (option: Option) => {
    if (option === preview && complete) return;
    onAdd(option);
    setText('');
    setAt(undefined);
    setOpen(false);
    inputRef.current?.focus({ preventScroll: true });
  };
  const move = (to: number) => {
    const next = (to + options.length) % options.length;
    setAt(next);
    list.current?.querySelector(`#${CSS.escape(`${listId}-${next}`)}`)?.scrollIntoView({ block: 'nearest' });
  };
  const submit = () => {
    const pick = options[active];
    if (pick && (open || first >= 0)) choose(pick);
    else {
      inputRef.current?.focus();
      setOpen(true);
    }
  };
  const onKey = (e: KeyboardEvent) => {
    if (e.nativeEvent.isComposing) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (!open) setOpen(true);
      else if (options.length) move(e.key === 'ArrowDown' ? active + 1 : active < 0 ? options.length - 1 : active - 1);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      submit();
    } else if (e.key === 'Escape' && open) {
      e.preventDefault();
      setOpen(false);
    }
  };

  const current = options[active];
  const disabled = complete && current === preview;
  const submitLabel = !current || !text.trim() ? 'Show suggestions'
    : current === preview ? complete ? dishLabel : `${dishLabel} to ${target}`
    : `Add ${current.title}`;
  let n = -1;
  return (
    <>
      <div className="adder" data-dish={oneDish && open ? true : undefined} onBlur={(e) => !e.currentTarget.contains(e.relatedTarget) && setOpen(false)}>
        <label htmlFor={`${id}-in`}>{label}</label>
        <div className="adder-field">
          <Icon name="search" />
          <input
            id={`${id}-in`} ref={inputRef} type="text" role="combobox" autoComplete="off" autoCapitalize="off" spellCheck={false} enterKeyHint="done"
            placeholder="Search plants or dishes"
            aria-expanded={open && options.length > 0} aria-controls={listId} aria-autocomplete="list" aria-activedescendant={open && active >= 0 ? `${listId}-${active}` : undefined}
            value={text} onChange={(e) => type(e.target.value)} onClick={() => setOpen(true)} onKeyDown={onKey}
          />
          {text && <button type="button" className="icon-button" aria-label="Clear" onClick={() => { type(''); inputRef.current?.focus(); }}><Icon name="close" /></button>}
          <button type="button" className="submit" disabled={disabled} aria-label={submitLabel}
            onPointerDown={(e) => e.preventDefault()} onClick={submit}><Icon name={disabled ? 'check' : 'arrow'} /></button>
        </div>
        {!inGarden && <div className={oneDish ? 'dish-match' : 'adder-menu'} hidden={!open || (!options.length && !hint)}>
          <div id={listId} ref={list} role="listbox" aria-label="Plants and dishes">
            {groups.map((group, g) => (
              <div key={group.title || g} role="group" aria-label={group.title || 'Matches'}>
                {group.title && <p className="menu-title" aria-hidden="true">{group.title}</p>}
                {group.options.map((option) => {
                  n += 1;
                  const index = n;
                  return (
                    <div
                      key={option.key} id={`${listId}-${index}`} role="option" aria-selected={index === active} aria-disabled={option === preview && complete || undefined} className="option"
                      onPointerDown={(e) => e.preventDefault()} onPointerMove={() => index !== active && setAt(index)} onClick={() => choose(option)}
                    >
                      {oneDish ? (
                        <><Icon name={complete ? 'check' : 'plus'} /><span>{dishLabel}</span></>
                      ) : (
                        <>
                          <span className="option-art" data-many={option.pictures.length > 1 || undefined}>
                            {option.pictures.slice(0, 3).map((p) => <img key={p} src={plantImage(p)} alt="" loading="lazy" />)}
                            {!option.pictures.length && <img src={plantImage('seedling')} alt="" />}
                          </span>
                          <span className="option-words"><span>{option === preview && partial ? dishLabel : option.title}</span><small>{option.note}</small></span>
                          {option.kind === 'plant' && group.title !== 'Not yet this week' && <small className={option.fresh ? 'new' : ''}>{option.fresh ? 'new this week' : 'eaten'}</small>}
                        </>
                      )}
                    </div>
                  );
                })}
              </div>
            ))}
          </div>
          {hint && <p className="menu-hint" role="status">{hint}</p>}
        </div>}
      </div>
      {inGarden && hint && <p className="menu-hint" role="status">{hint}</p>}
      <PickingGarden feedback={feedback} onView={onView} slot={target} around={target === slot ? around : { ...around, plate }}
        preview={preview} onRemove={(id) => onRemove(id, target)} onAdd={onAdd}
        matches={inGarden ? { options, selected: active, listId, onPoint: setAt, onPick: choose } : undefined}>
        {oneDish && !open && (complete
          ? <span role="status">{dishLabel}</span>
          : <button type="button" onClick={() => choose(preview)}><Icon name="plus" />{dishLabel}</button>)}
      </PickingGarden>
    </>
  );
}
