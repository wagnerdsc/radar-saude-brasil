import { fetchMunicipio, fetchRisco, fetchSerie, fetchPrevisao } from '@/lib/api';
import { RiskBadge } from '@/components/RiskBadge';
import { CasosChart } from '@/components/CasosChart';
import { TrendingUp, TrendingDown, Minus, AlertCircle } from 'lucide-react';
import { notFound } from 'next/navigation';

export const dynamic = 'force-dynamic';

const TENDENCIA_ICON: Record<string, typeof TrendingUp> = {
  crescente: TrendingUp,
  decrescente: TrendingDown,
  estavel: Minus,
};

export default async function MunicipioPage({ params }: { params: { ibge: string } }) {
  let municipio, risco, serie, previsao;
  try {
    [municipio, risco, serie, previsao] = await Promise.all([
      fetchMunicipio(params.ibge),
      fetchRisco(params.ibge, 'Dengue'),
      fetchSerie(params.ibge, 'Dengue'),
      fetchPrevisao(params.ibge, 'Dengue'),
    ]);
  } catch {
    notFound();
  }

  const TIcon = TENDENCIA_ICON[risco.tendencia] || Minus;

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <div className="mb-8">
        <p className="text-sm text-slate-500 mb-1">{municipio.uf} · IBGE {municipio.codigo_ibge}</p>
        <h1 className="font-display text-3xl font-bold">{municipio.nome_municipio}</h1>
        {municipio.populacao_estimada && (
          <p className="text-slate-600 mt-1">População estimada: {municipio.populacao_estimada.toLocaleString('pt-BR')}</p>
        )}
      </div>

      {/* Risco atual */}
      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-2xl p-6 shadow-sm border col-span-1">
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">Risco de Dengue</h2>
          <RiskBadge nivel={risco.nivel_risco} score={risco.score_risco} />
          <div className="mt-4 flex items-center gap-2 text-slate-600">
            <TIcon className="w-5 h-5" />
            <span className="capitalize">Tendência {risco.tendencia}</span>
            <span className="text-slate-400">({risco.variacao_4_semanas})</span>
          </div>
          {risco.taxa_por_100k && (
            <p className="text-sm text-slate-500 mt-2">Taxa: {risco.taxa_por_100k.toFixed(1)} / 100 mil hab.</p>
          )}
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border">
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">Previsão 4 semanas</h2>
          <p className="text-3xl font-bold text-radar-700">{previsao.previsao_4_semanas}</p>
          <p className="text-sm text-slate-500 mt-1">casos estimados</p>
          <p className="text-xs text-slate-400 mt-2">
            Confiança: {((previsao.confianca_modelo || 0.7) * 100).toFixed(0)}%
          </p>
        </div>

        <div className="bg-white rounded-2xl p-6 shadow-sm border">
          <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wide mb-3">Prob. de aumento</h2>
          <p className="text-3xl font-bold text-orange-600">
            {((previsao.probabilidade_aumento || 0.5) * 100).toFixed(0)}%
          </p>
          {previsao.anomalia_detectada && (
            <p className="text-sm text-red-600 mt-2 flex items-center gap-1">
              <AlertCircle className="w-4 h-4" /> Anomalia detectada
            </p>
          )}
        </div>
      </div>

      {/* Gráfico */}
      <CasosChart data={serie.series} title="Evolução de casos — Dengue" />

      {/* Fatores e recomendação */}
      <div className="grid md:grid-cols-2 gap-6 mt-8">
        <div className="bg-white rounded-2xl p-6 shadow-sm border">
          <h3 className="font-display font-semibold text-lg mb-4">Fatores relevantes</h3>
          <ul className="space-y-2">
            {risco.fatores_relevantes.map((f, i) => (
              <li key={i} className="flex items-start gap-2 text-sm">
                <span className="text-radar-500 mt-1">•</span>
                <span>{f}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="bg-radar-50 rounded-2xl p-6 border border-radar-100">
          <h3 className="font-display font-semibold text-lg mb-4 text-radar-800">Recomendações</h3>
          <p className="text-radar-900">{risco.recomendacao}</p>
        </div>
      </div>

      <p className="text-xs text-slate-400 mt-8">
        Fontes: DATASUS, IBGE, INMET. Dados agregados e públicos. Última atualização conforme pipeline de ingestão.
      </p>
    </div>
  );
}
