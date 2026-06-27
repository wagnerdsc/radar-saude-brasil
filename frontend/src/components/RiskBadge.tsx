import clsx from 'clsx';

const STYLES: Record<string, string> = {
  baixo: 'risk-badge-baixo',
  moderado: 'risk-badge-moderado',
  alto: 'risk-badge-alto',
  critico: 'risk-badge-critico',
};

export function RiskBadge({ nivel, score }: { nivel: string; score?: number }) {
  const key = nivel.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  return (
    <span className={clsx('inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-semibold border', STYLES[key] || STYLES.moderado)}>
      {nivel.charAt(0).toUpperCase() + nivel.slice(1)}
      {score !== undefined && <span className="opacity-75">({score.toFixed(0)})</span>}
    </span>
  );
}
