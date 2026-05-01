interface Props {
  subtitle?: string;
}

export function AppHeader({
  subtitle = "Gerador de Plantas Arquitetônicas",
}: Props) {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-3">
      <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
        <span className="text-white font-bold text-sm">MB</span>
      </div>
      <div>
        <h1 className="font-bold text-gray-900 leading-tight">MakeBuild</h1>
        <p className="text-xs text-gray-400">{subtitle}</p>
      </div>
    </header>
  );
}
