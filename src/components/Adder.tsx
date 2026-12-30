import { useId, useMemo, useRef, useState, type KeyboardEvent, type RefObject } from 'react';
import { plantImage } from '../art/art';
import { offer, type Option } from '../lib/options';
import { Icon } from './Icon';

interface Props {
  label: string;
  around: Parameters<typeof offer>[1];
  onAdd: (option: Option) => void;
  inputRef: RefObject<HTMLInputElement | null>;
}

/** Search, dishes and whole lists in one field. A listbox combobox, so it works by keyboard and by screen reader. */
export function Adder({ label, around, onAdd, inputRef }: Props) {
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

  const type = (value: string) => {
    setText(value);
    setAt(undefined);
    setOpen(true);
  };
  const choose = (option: Option) => {
    onAdd(option);
    type('');
    setOpen(false);
    inputRef.current?.focus();
  };
  const move = (to: number) => {
    const next = (to + options.length) % options.length;
    setAt(next);
    list.current?.querySelector(`#${CSS.escape(`${id}-${next}`)}`)?.scrollIntoView({ block: 'nearest' });
  };
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      if (!open) setOpen(true);
      else if (options.length) move(e.key === 'ArrowDown' ? active + 1 : active < 0 ? options.length - 1 : active - 1);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const pick = options[active];
      if (open && pick) choose(pick);
      else setOpen(true);
    } else if (e.key === 'Escape' && open) {
      e.preventDefault();
      setOpen(false);
    }
  };

  let n = -1;
  return (
    <div className="adder" onBlur={(e) => !e.currentTarget.contains(e.relatedTarget) && setOpen(false)}>
      <label htmlFor={`${id}-in`}>{label}</label>
      <div className="adder-field">
        <Icon name="search" />
        <input
          id={`${id}-in`} ref={inputRef} type="text" role="combobox" autoComplete="off" autoCapitalize="off" spellCheck={false} enterKeyHint="done"
          placeholder="Add a plant, a dish or a list"
          aria-expanded={open} aria-controls={`${id}-list`} aria-autocomplete="list" aria-activedescendant={open && active >= 0 ? `${id}-${active}` : undefined}
          value={text} onChange={(e) => type(e.target.value)} onClick={() => setOpen(true)} onKeyDown={onKey}
        />
        {text && <button type="button" className="icon-button" aria-label="Clear" onClick={() => { type(''); inputRef.current?.focus(); }}><Icon name="close" /></button>}
      </div>
      <div className="adder-menu" hidden={!open || (!options.length && !hint)}>
        <div id={`${id}-list`} ref={list} role="listbox" aria-label="Plants and dishes">
          {groups.map((group, g) => (
            <div key={group.title || g} role="group" aria-label={group.title || 'Matches'}>
              {group.title && <p className="menu-title" aria-hidden="true">{group.title}</p>}
              {group.options.map((option) => {
                n += 1;
                const index = n;
                return (
                  <div
                    key={option.key} id={`${id}-${index}`} role="option" aria-selected={index === active} className="option"
                    onPointerDown={(e) => e.preventDefault()} onPointerMove={() => index !== active && setAt(index)} onClick={() => choose(option)}
                  >
                    <span className="option-art" data-many={option.pictures.length > 1 || undefined}>
                      {option.pictures.slice(0, 3).map((p) => <img key={p} src={plantImage(p)} alt="" loading="lazy" />)}
                      {!option.pictures.length && <img src={plantImage('seedling')} alt="" />}
                    </span>
                    <span className="option-words"><span>{option.title}</span><small>{option.note}</small></span>
                    {option.kind === 'plant' && group.title !== 'Not yet this week' && <small className={option.fresh ? 'new' : ''}>{option.fresh ? 'new this week' : 'eaten'}</small>}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
        {hint && <p className="menu-hint" role="status">{hint}</p>}
      </div>
    </div>
  );
}
