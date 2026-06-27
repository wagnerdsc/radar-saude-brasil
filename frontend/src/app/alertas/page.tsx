import { fetchAlertas } from '@/lib/api';
import { AlertCard } from '@/components/AlertCard';

export const dynamic = 'force-dynamic';

export default async function AlertasPage() {
  let alertas: Awaited<ReturnType<typeof fetchAlertas>> = [];
  try { alertas = await fetchAlertas(); } catch { /* offline */ }

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <h1 className="font-display text-3xl font-bold mb-2">Alertas Epidemiológicos</h1>
      <p className="text-slate-600 mb-8">
        Alertas detectados automaticamente com base em crescimento de casos, limites epidemiológicos e condições climáticas.
      </p>
      <div className="space-y-4">
        {alertas.length > 0 ? alertas.map(a => (
          <AlertCard key={`${a.codigo_ibge}-${a.data_alerta}`} alerta={a} />
        )) : (
          <div className="bg-white rounded-xl p-8 text-center text-slate-500 border">
            Nenhum alerta epidemiológico ativo no momento.
          </div>
        )}
      </div>
    </div>
  );
}
