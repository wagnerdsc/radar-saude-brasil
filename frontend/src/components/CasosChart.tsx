'use client';

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart } from 'recharts';
import { SerieTemporal } from '@/lib/api';

export function CasosChart({ data, title }: { data: SerieTemporal[]; title?: string }) {
  const formatted = data.map(d => ({
    ...d,
    label: new Date(d.data).toLocaleDateString('pt-BR', { month: 'short', day: 'numeric' }),
  }));

  return (
    <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
      {title && <h3 className="font-display font-semibold text-lg mb-4">{title}</h3>}
      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={formatted}>
          <defs>
            <linearGradient id="colorCasos" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#22c55e" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="label" tick={{ fontSize: 11 }} interval="preserveStartEnd" />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip
            contentStyle={{ borderRadius: '8px', border: '1px solid #e2e8f0' }}
            formatter={(value: number) => [value, 'Casos']}
          />
          <Area type="monotone" dataKey="quantidade_casos" stroke="#16a34a" fill="url(#colorCasos)" strokeWidth={2} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
