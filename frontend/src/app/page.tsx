import { MunicipioSearch } from '@/components/MunicipioSearch';
import { AlertCard } from '@/components/AlertCard';
import { RiskBadge } from '@/components/RiskBadge';
import { fetchAlertas, fetchRanking } from '@/lib/api';
import { MapPin, TrendingUp, Shield, BarChart3 } from 'lucide-react';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

export default async function HomePage() {
  let alertas: Awaited<ReturnType<typeof fetchAlertas>> = [];
  let ranking: Awaited<ReturnType<typeof fetchRanking>> = [];
  try {
    [alertas, ranking] = await Promise.all([fetchAlertas(), fetchRanking(8)]);
  } catch { /* API offline */ }

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-radar-900 via-radar-800 to-radar-700 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h2 className="font-display text-4xl md:text-5xl font-bold mb-4">
            Radar Saúde Brasil
          </h2>
          <p className="text-radar-100 text-lg md:text-xl max-w-2xl mx-auto mb-8">
            Plataforma aberta que transforma dados públicos de saúde, clima e território em
            alertas, indicadores e explicações simples para o cidadão.
          </p>
          <div className="flex justify-center">
            <MunicipioSearch />
          </div>
          <p className="text-radar-200 text-sm mt-4">Brasil · Dengue, Chikungunya, Zika, Influenza · APIs públicas</p>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-7xl mx-auto px-4 py-16 grid md:grid-cols-4 gap-6">
        {[
          { icon: MapPin, title: 'Por município', desc: 'Consulte o risco na sua cidade' },
          { icon: TrendingUp, title: 'Tendências', desc: 'Acompanhe se o risco sobe ou desce' },
          { icon: Shield, title: 'Prevenção', desc: 'Recomendações baseadas em dados' },
          { icon: BarChart3, title: 'Transparência', desc: 'Fontes públicas e metodologia aberta' },
        ].map(({ icon: Icon, title, desc }) => (
          <div key={title} className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100 text-center">
            <div className="bg-radar-50 w-12 h-12 rounded-xl flex items-center justify-center mx-auto mb-4">
              <Icon className="w-6 h-6 text-radar-600" />
            </div>
            <h3 className="font-display font-semibold mb-2">{title}</h3>
            <p className="text-sm text-slate-600">{desc}</p>
          </div>
        ))}
      </section>

      <div className="max-w-7xl mx-auto px-4 pb-16 grid lg:grid-cols-2 gap-8">
        {/* Alertas */}
        <section>
          <div className="flex items-center justify-between mb-6">
            <h2 className="font-display text-2xl font-bold">Alertas Ativos</h2>
            <Link href="/alertas" className="text-radar-600 text-sm font-medium hover:underline">Ver todos</Link>
          </div>
          <div className="space-y-4">
            {alertas.length > 0 ? alertas.slice(0, 4).map(a => (
              <AlertCard key={`${a.codigo_ibge}-${a.data_alerta}`} alerta={a} />
            )) : (
              <p className="text-slate-500 bg-white rounded-xl p-6 border">Nenhum alerta ativo no momento.</p>
            )}
          </div>
        </section>

        {/* Ranking */}
        <section>
          <h2 className="font-display text-2xl font-bold mb-6">Ranking de Risco — Dengue</h2>
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <table className="w-full">
              <thead className="bg-slate-50">
                <tr>
                  <th className="text-left px-4 py-3 text-sm font-semibold text-slate-600">#</th>
                  <th className="text-left px-4 py-3 text-sm font-semibold text-slate-600">Município</th>
                  <th className="text-left px-4 py-3 text-sm font-semibold text-slate-600">Risco</th>
                  <th className="text-left px-4 py-3 text-sm font-semibold text-slate-600">Tendência</th>
                </tr>
              </thead>
              <tbody>
                {ranking.map(r => (
                  <tr key={r.codigo_ibge} className="border-t border-slate-50 hover:bg-radar-50/50">
                    <td className="px-4 py-3 text-sm font-bold text-slate-400">{r.posicao}</td>
                    <td className="px-4 py-3">
                      <Link href={`/municipio/${r.codigo_ibge}`} className="font-medium hover:text-radar-600">
                        {r.nome_municipio}
                      </Link>
                    </td>
                    <td className="px-4 py-3"><RiskBadge nivel={r.nivel_risco} score={r.score_risco} /></td>
                    <td className="px-4 py-3 text-sm capitalize text-slate-600">{r.tendencia}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
