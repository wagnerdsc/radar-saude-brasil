export function Footer() {
  return (
    <footer className="bg-slate-800 text-slate-300 py-8 mt-auto">
      <div className="max-w-7xl mx-auto px-4">
        <p className="text-sm leading-relaxed max-w-3xl">
          O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos.
          As informações não substituem avaliação médica, diagnóstico ou orientação de profissionais de saúde.
        </p>
        <p className="text-xs mt-4 text-slate-500">
          Fontes: DATASUS · IBGE · INMET · Ministério da Saúde · Licença MIT
        </p>
      </div>
    </footer>
  );
}
