import { AlertTriangle } from 'lucide-react';
import { Alerta } from '@/lib/api';
import { RiskBadge } from './RiskBadge';
import Link from 'next/link';

export function AlertCard({ alerta }: { alerta: Alerta }) {
  return (
    <div className="bg-white rounded-xl p-5 shadow-sm border border-slate-100 hover:shadow-md transition">
      <div className="flex items-start gap-3">
        <div className="bg-red-50 p-2 rounded-lg">
          <AlertTriangle className="w-5 h-5 text-red-500" />
        </div>
        <div className="flex-1">
          <div className="flex items-center gap-2 flex-wrap">
            <Link href={`/municipio/${alerta.codigo_ibge}`} className="font-semibold hover:text-radar-600">
              {alerta.nome_municipio}
            </Link>
            <RiskBadge nivel={alerta.nivel_alerta} />
          </div>
          <p className="text-sm text-slate-600 mt-1">{alerta.doenca}</p>
          <p className="text-sm mt-2">{alerta.explicacao}</p>
          <p className="text-xs text-slate-400 mt-2">{new Date(alerta.data_alerta).toLocaleDateString('pt-BR')}</p>
        </div>
      </div>
    </div>
  );
}
