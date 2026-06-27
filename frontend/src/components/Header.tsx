'use client';

import Link from 'next/link';
import { Activity } from 'lucide-react';

const NAV = [
  { href: '/', label: 'Início' },
  { href: '/alertas', label: 'Alertas' },
  { href: '/doenca/dengue', label: 'Doenças' },
  { href: '/dashboard', label: 'Dashboard' },
  { href: '/assistente', label: 'Assistente' },
];

export function Header() {
  return (
    <header className="bg-radar-900 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-3 group">
          <div className="bg-radar-500 p-2 rounded-lg group-hover:bg-radar-600 transition">
            <Activity className="w-6 h-6" />
          </div>
          <div>
            <h1 className="font-display font-bold text-lg leading-tight">Radar Saúde Brasil</h1>
            <p className="text-radar-100 text-xs">Inteligência pública para prevenção em saúde</p>
          </div>
        </Link>
        <nav className="hidden md:flex gap-6">
          {NAV.map(item => (
            <Link
              key={item.href}
              href={item.href}
              className="text-sm text-radar-100 hover:text-white transition font-medium"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
