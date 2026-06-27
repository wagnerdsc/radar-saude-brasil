'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Search } from 'lucide-react';
import { fetchMunicipios, Municipio } from '@/lib/api';

export function MunicipioSearch({ placeholder = 'Buscar município em Goiás...' }: { placeholder?: string }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Municipio[]>([]);
  const [open, setOpen] = useState(false);
  const router = useRouter();

  useEffect(() => {
    if (query.length < 2) { setResults([]); return; }
    const t = setTimeout(() => {
      fetchMunicipios(query).then(setResults).catch(() => setResults([]));
    }, 300);
    return () => clearTimeout(t);
  }, [query]);

  const select = (m: Municipio) => {
    setOpen(false);
    setQuery('');
    router.push(`/municipio/${m.codigo_ibge}`);
  };

  return (
    <div className="relative w-full max-w-xl">
      <div className="relative">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
        <input
          type="text"
          value={query}
          onChange={e => { setQuery(e.target.value); setOpen(true); }}
          onFocus={() => setOpen(true)}
          placeholder={placeholder}
          className="w-full pl-12 pr-4 py-3 rounded-xl border border-slate-200 bg-white shadow-sm focus:outline-none focus:ring-2 focus:ring-radar-500 focus:border-transparent text-lg"
        />
      </div>
      {open && results.length > 0 && (
        <ul className="absolute z-50 w-full mt-2 bg-white rounded-xl shadow-xl border border-slate-100 overflow-hidden">
          {results.map(m => (
            <li key={m.codigo_ibge}>
              <button
                onClick={() => select(m)}
                className="w-full text-left px-4 py-3 hover:bg-radar-50 transition flex justify-between"
              >
                <span className="font-medium">{m.nome_municipio}</span>
                <span className="text-slate-400 text-sm">{m.uf}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
