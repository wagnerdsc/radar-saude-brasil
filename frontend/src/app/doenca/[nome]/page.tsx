import { fetchRanking, fetchAlertas } from '@/lib/api';
import { RiskBadge } from '@/components/RiskBadge';
import Link from 'next/link';

export const dynamic = 'force-dynamic';

const DOENCA_INFO: Record<string, { titulo: string; desc: string; transmissao: string }> = {
  dengue: {
    titulo: 'Dengue',
    desc: 'Doença viral transmitida pelo mosquito Aedes aegypti. Os sintomas incluem febre alta, dor no corpo, dor de cabeça e manchas na pele.',
    transmissao: 'Vetorial (Aedes aegypti)',
  },
  chikungunya: {
    titulo: 'Chikungunya',
    desc: 'Doença viral transmitida pelo Aedes com febre alta e dores articulares intensas que podem persistir por meses.',
    transmissao: 'Vetorial (Aedes aegypti/albopictus)',
  },
  zika: {
    titulo: 'Zika',
    desc: 'Doença viral transmitida pelo Aedes. Gestantes infectadas têm risco de complicações fetais como microcefalia.',
    transmissao: 'Vetorial (Aedes aegypti)',
  },
  influenza: {
    titulo: 'Influenza',
    desc: 'Infecção respiratória sazonal com picos no inverno. A vacinação anual é a principal forma de prevenção.',
    transmissao: 'Respiratória (gotículas)',
  },
};

export default async function DoencaPage({ params }: { params: { nome: string } }) {
  const info = DOENCA_INFO[params.nome.toLowerCase()] || DOENCA_INFO.dengue;
  let ranking: Awaited<ReturnType<typeof fetchRanking>> = [];
  let alertas: Awaited<ReturnType<typeof fetchAlertas>> = [];
  try {
    [ranking, alertas] = await Promise.all([
      fetchRanking(15, info.titulo),
      fetchAlertas(),
    ]);
  } catch { /* offline */ }

  const alertasDoenca = alertas.filter(a => a.doenca.toLowerCase() === info.titulo.toLowerCase());

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="font-display text-3xl font-bold mb-2">{info.titulo}</h1>
      <p className="text-slate-600 max-w-2xl">{info.desc}</p>
      <p className="text-sm text-slate-500 mt-2">Transmissão: {info.transmissao}</p>

      <div className="grid lg:grid-cols-2 gap-8 mt-10">
        <section>
          <h2 className="font-display text-xl font-bold mb-4">Distribuição por município (Brasil)</h2>
          <div className="bg-white rounded-2xl shadow-sm border overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-4 py-3 text-left">Município</th>
                  <th className="px-4 py-3 text-left">Risco</th>
                  <th className="px-4 py-3 text-left">Tendência</th>
                </tr>
              </thead>
              <tbody>
                {ranking.map(r => (
                  <tr key={r.codigo_ibge} className="border-t hover:bg-radar-50/30">
                    <td className="px-4 py-3">
                      <Link href={`/municipio/${r.codigo_ibge}`} className="font-medium hover:text-radar-600">
                        {r.nome_municipio}
                      </Link>
                    </td>
                    <td className="px-4 py-3"><RiskBadge nivel={r.nivel_risco} score={r.score_risco} /></td>
                    <td className="px-4 py-3 capitalize">{r.tendencia}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section>
          <h2 className="font-display text-xl font-bold mb-4">Alertas — {info.titulo}</h2>
          <div className="space-y-3">
            {alertasDoenca.length > 0 ? alertasDoenca.map(a => (
              <div key={a.codigo_ibge} className="bg-white rounded-xl p-4 border">
                <div className="flex items-center gap-2">
                  <span className="font-semibold">{a.nome_municipio}</span>
                  <RiskBadge nivel={a.nivel_alerta} />
                </div>
                <p className="text-sm text-slate-600 mt-1">{a.explicacao}</p>
              </div>
            )) : (
              <p className="text-slate-500 bg-white rounded-xl p-6 border">Sem alertas ativos.</p>
            )}
          </div>

          <div className="bg-radar-50 rounded-2xl p-6 mt-6 border border-radar-100">
            <h3 className="font-semibold text-radar-800 mb-2">Sazonalidade</h3>
            <p className="text-sm text-radar-900">
              No Centro-Oeste, a dengue apresenta picos entre janeiro e abril, coincidindo com períodos
              de chuvas e temperaturas favoráveis à reprodução do Aedes aegypti (22°C–32°C).
            </p>
          </div>
        </section>
      </div>
    </div>
  );
}
