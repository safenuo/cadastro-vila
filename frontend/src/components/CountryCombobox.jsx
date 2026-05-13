import { useEffect, useRef, useState } from 'react';
import { filterCountries, findCountryByLabel, getCountryLabel } from '../constants/countries';

export default function CountryCombobox({
  value,
  onChange,
  language = 'pt',
  placeholder = '',
  className = '',
  emptyMessage = 'No countries found',
}) {
  const [query, setQuery] = useState('');
  const [open, setOpen] = useState(false);
  const wrapperRef = useRef(null);
  const typingRef = useRef(false);
  const options = filterCountries(query, language).slice(0, 12);

  useEffect(() => {
    if (typingRef.current && !value) {
      typingRef.current = false;
      return;
    }
    typingRef.current = false;
    setQuery(value ? getCountryLabel(value, language) : '');
  }, [value, language]);

  useEffect(() => {
    const handleClick = (event) => {
      if (!wrapperRef.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const selectCountry = (country) => {
    onChange(country.value);
    setQuery(getCountryLabel(country.value, language));
    setOpen(false);
  };

  const handleInput = (event) => {
    const nextQuery = event.target.value;
    const exactCountry = findCountryByLabel(nextQuery, language);
    typingRef.current = true;
    setQuery(nextQuery);
    onChange(exactCountry?.value || '');
    setOpen(true);
  };

  return (
    <div ref={wrapperRef} className="relative">
      <input
        type="text"
        value={query}
        onChange={handleInput}
        onFocus={() => setOpen(true)}
        placeholder={placeholder}
        required
        className={className}
        autoComplete="off"
      />
      {open && (
        <div className="absolute left-0 right-0 z-30 mt-2 max-h-64 overflow-auto rounded-2xl border border-primary/15 bg-white shadow-xl">
          {options.length > 0 ? (
            options.map(country => (
              <button
                key={country.value}
                type="button"
                onClick={() => selectCountry(country)}
                className="block w-full px-4 py-3 text-left text-sm font-medium text-contrast hover:bg-secondary/10 focus:bg-secondary/10 focus:outline-none"
              >
                {getCountryLabel(country.value, language)}
                {language !== 'pt' && <span className="ml-2 text-xs text-contrast/45">{country.value}</span>}
              </button>
            ))
          ) : (
            <div className="px-4 py-3 text-sm text-contrast/50">{emptyMessage}</div>
          )}
        </div>
      )}
    </div>
  );
}
