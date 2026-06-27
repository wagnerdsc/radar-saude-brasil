import { fetchRanking, fetchAlertas } from '@/lib/api';
import { RiskBadge } from '@/components/RiskBadge';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

export const dynamic = 'force-dynamic';

const RISK_COLORS: Record<string, string> = {
  baixo: '#22c55e',
  moderado: '#eab308',
  alto: '#f97316',
  critico: '#ef4444',
};

export default async function DashboardPage() {
  let ranking: Awaited<ReturnType<typeof fetchRanking>> = [];
  let alertas: Awaited<ReturnType<typeof fetchAlertas>> = [];
  try {
    [ranking, alertas] = await Promise.all([fetchRanking(20), fetchAlertas()]);
  } catch { /* offline */ }

  const chartData = ranking.map(r => ({
    nome: r.nome_municipio.length > 12 ? r.nome_municipio.slice(0, 12) + '…' : r.nome_municipio,
    score: r.score_risco,
    nivel: r.nivel_risco,
  }));

  const porNivel = ranking.reduce((acc, r) => {
    const k = r.nivel_risco.toLowerCase();
    acc[k] = (acc[k] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="font-display text-3xl font-bold mb-2">Dashboard Analítico</h1>
      <p className="text-slate-600 mb-8">Visão consolidada para gestores e pesquisadores — Goiás, Dengue.</p>

      {/* KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-white rounded-2xl p-5 border shadow-sm">
          <p className="text-sm text-slate-500">Municípios monitorados</p>
          <p className="text-3xl font-bold">{ranking.length || '—'}</p>
        </div>
        <div className="bg-white rounded-2xl p-5 border shadow-sm">
          <p className="text-sm text-slate-500">Alertas ativos</p>
          <p className="text-3xl font-bold text-red-600">{alertas.length}</p>
        </div>
        <div className="bg-white rounded-2xl p-5 border shadow-sm">
          <p className="text-sm text-slate-500">Risco alto/crítico</p>
          <p className="text-3xl font-bold text-orange-600">
            {(porNivel.alto || 0) + (porNivel.critico || 0)}
          </p>
        </div>
        <div className="bg-white rounded-2xl p-5 border shadow-sm">
          <p className="text-sm text-slate-500">Score médio</p>
          <p className="text-3xl font-bold text-radar-700">
            {ranking.length ? (ranking.reduce((s, r) => s + r.score_risco, 0) / ranking.length).toFixed(0) : '—'}
          </p>
        </div>
      </div>

      {/* Gráfico de barras */}
      <div className="bg-white rounded-2xl p-6 border shadow-sm mb-8">
        <h2 className="font-display font-semibold text-lg mb-4">Ranking de Score de Risco</h2>
        <ResponsiveContainer width="100%" height={350}>
          <BarChart data={chartData} layout="vertical" margin={{ left: 80 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" domain={[0, 100]} />
            <YAxis type="category" dataKey="nome" tick={{ fontSize: 11 }} width={80} />
            <Tooltip />
            <Bar dataKey="score" radius={[0, 4, 4, 0]}>
              {chartData.map((entry, i) => (
                <Cell key={i} fill={RISK_COLORS[entry.nivel] || '#94a3b8'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Tabela completa */}
      <div className="bg-white rounded-2xl shadow-sm border overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50">
            <tr>
              <th className="px-4 py-3 text-left">#</th>
              <th className="px-4 py-3 text-left">Município</th>
              <th className="px-4 py-3 text-left">Score</th>
              <th className="px-4 py-3 text-left">Nível</th>
              <th className="px-4 py-3 text-left">Tendência</th>
            </tr>
          </thead>
          <tbody>
            {ranking.map(r => (
              <tr key={r.codigo_ibge} className="border-t hover:bg-slate-50">
                <td className="px-4 py-3 font-bold text-slate-400">{r.posicao}</td>
                <td className="px-4 py-3 font-medium">{r.nome_municipio}</td>
                <td className="px-4 py-3">{r.score_risco.toFixed(1)}</td>
                <td className="px-4 py-3"><RiskBadge nivel={r.nivel_risco} /></td>
                <td className="px-4 py-3 capitalize">{r.tendencia}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
