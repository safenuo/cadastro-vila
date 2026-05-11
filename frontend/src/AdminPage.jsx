import { useState, useEffect } from 'react';
import { Printer, CheckCircle2, Clock, RefreshCw, Users, Search, Eye, BarChart3, Coffee, MapPin, Building2, Download, ArrowLeft } from 'lucide-react';

// Componente de barra horizontal simples para gráficos
function HorizontalBar({ data, color = 'bg-secondary' }) {
  const max = Math.max(...data.map(d => d.valor), 1);
  return (
    <div className="space-y-3">
      {data.map((item, i) => (
        <div key={i} className="flex items-center gap-3">
          <span className="text-sm text-gray-600 w-28 truncate text-right font-medium" title={item.label}>{item.label}</span>
          <div className="flex-1 bg-gray-100 rounded-full h-7 overflow-hidden">
            <div className={`${color} h-full rounded-full flex items-center justify-end pr-3 transition-all duration-700`}
              style={{ width: `${Math.max((item.valor / max) * 100, 12)}%` }}>
              <span className="text-xs font-bold text-white">{item.valor}</span>
            </div>
          </div>
        </div>
      ))}
      {data.length === 0 && <p className="text-sm text-gray-400 text-center py-4">Sem dados ainda</p>}
    </div>
  );
}

export default function AdminPage() {
  const [cadastros, setCadastros] = useState([]);
  const [stats, setStats] = useState({ total: 0, impressas: 0, pendentes: 0 });
  const [dashboard, setDashboard] = useState(null);
  const [filtro, setFiltro] = useState('todos');
  const [busca, setBusca] = useState('');
  const [loading, setLoading] = useState(true);
  const [credencialModal, setCredencialModal] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard' ou 'cadastros'

  const fetchData = async () => {
    setLoading(true);
    try {
      const [cadRes, statsRes, dashRes] = await Promise.all([
        fetch('/api/admin/cadastros'),
        fetch('/api/admin/stats'),
        fetch('/api/admin/dashboard'),
      ]);
      setCadastros(await cadRes.json());
      setStats(await statsRes.json());
      setDashboard(await dashRes.json());
    } catch (err) {
      console.error('Erro ao carregar dados:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(); }, []);
  useEffect(() => {
    const interval = setInterval(fetchData, 15000);
    return () => clearInterval(interval);
  }, []);

  const marcarImpressa = async (id) => {
    await fetch(`/api/admin/credencial/${id}/imprimir`, { method: 'POST' });
    fetchData();
  };

  const imprimirCredencial = (id) => {
    window.open(`/api/admin/credencial/${id}`, '_blank');
  };

  const exportarCSV = () => {
    if (!cadastros.length) return;
    const headers = ['ID','Nome','Instituição','E-mail','CPF','Gênero','Cidade','Estado','País','Café Especial','Xícaras','Impressa','Data'];
    const rows = cadastros.map(c => [
      c.id, c.nome, c.instituicao, c.email, c.cpf, c.genero,
      c.cidade, c.estado, c.pais, c.toma_cafe_especial,
      c.quantas_xicaras, c.credencial_impressa ? 'Sim' : 'Não',
      new Date(c.criado_em).toLocaleDateString('pt-BR')
    ]);
    const csv = [headers, ...rows].map(r => r.map(v => `"${v}"`).join(',')).join('\n');
    const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `cadastros_vilacafe_${new Date().toISOString().slice(0,10)}.csv`;
    a.click(); URL.revokeObjectURL(url);
  };

  const cadastrosFiltrados = cadastros
    .filter(c => {
      if (filtro === 'pendentes') return !c.credencial_impressa;
      if (filtro === 'impressas') return c.credencial_impressa;
      return true;
    })
    .filter(c => {
      if (!busca) return true;
      const termo = busca.toLowerCase();
      return c.nome.toLowerCase().includes(termo) || c.email.toLowerCase().includes(termo) || c.cidade.toLowerCase().includes(termo);
    });

  const pctImpressas = stats.total > 0 ? Math.round((stats.impressas / stats.total) * 100) : 0;

  return (
    <div className="min-h-screen bg-gray-50 font-sans">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <img src="/logo.png" alt="Vila Café" className="w-12 h-12 object-contain" />
            <div>
              <h1 className="text-xl font-serif font-bold text-gray-900">Painel Administrativo</h1>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Vila Café Internacional 2026</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button onClick={exportarCSV} className="flex items-center gap-2 px-4 py-2 bg-green-50 hover:bg-green-100 rounded-xl text-sm font-semibold text-green-700 transition-all" title="Exportar CSV">
              <Download className="w-4 h-4" /> CSV
            </button>
            <button onClick={fetchData} className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-xl text-sm font-semibold text-gray-700 transition-all">
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Atualizar
            </button>
          </div>
        </div>
        {/* Tabs */}
        <div className="max-w-7xl mx-auto px-6 flex gap-1">
          <button onClick={() => setActiveTab('dashboard')}
            className={`px-5 py-3 text-sm font-semibold border-b-2 transition-all ${activeTab === 'dashboard' ? 'border-secondary text-secondary' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            <BarChart3 className="w-4 h-4 inline mr-2" />Dashboard
          </button>
          <button onClick={() => setActiveTab('cadastros')}
            className={`px-5 py-3 text-sm font-semibold border-b-2 transition-all ${activeTab === 'cadastros' ? 'border-secondary text-secondary' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            <Users className="w-4 h-4 inline mr-2" />Cadastros ({stats.total})
          </button>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Stats Cards (sempre visíveis) */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5 mb-8">
          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center"><Users className="w-5 h-5 text-blue-600" /></div>
              <span className="text-sm text-gray-500 font-semibold uppercase tracking-wider">Total</span>
            </div>
            <p className="text-4xl font-bold text-gray-900">{stats.total}</p>
          </div>
          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 bg-amber-50 rounded-xl flex items-center justify-center"><Clock className="w-5 h-5 text-amber-600" /></div>
              <span className="text-sm text-gray-500 font-semibold uppercase tracking-wider">Pendentes</span>
            </div>
            <p className="text-4xl font-bold text-amber-600">{stats.pendentes}</p>
          </div>
          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 bg-green-50 rounded-xl flex items-center justify-center"><CheckCircle2 className="w-5 h-5 text-green-600" /></div>
              <span className="text-sm text-gray-500 font-semibold uppercase tracking-wider">Impressas</span>
            </div>
            <p className="text-4xl font-bold text-green-600">{stats.impressas}</p>
          </div>
          <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
            <div className="flex items-center gap-3 mb-2">
              <div className="w-10 h-10 bg-purple-50 rounded-xl flex items-center justify-center"><Printer className="w-5 h-5 text-purple-600" /></div>
              <span className="text-sm text-gray-500 font-semibold uppercase tracking-wider">% Impressas</span>
            </div>
            <p className="text-4xl font-bold text-purple-600">{pctImpressas}%</p>
            <div className="mt-2 w-full bg-gray-100 rounded-full h-2">
              <div className="bg-purple-500 h-2 rounded-full transition-all duration-500" style={{ width: `${pctImpressas}%` }}></div>
            </div>
          </div>
        </div>

        {/* ====== ABA DASHBOARD ====== */}
        {activeTab === 'dashboard' && dashboard && (
          <div className="space-y-6">
            {/* Timeline de Cadastros */}
            {dashboard.cadastros_por_dia.length > 0 && (
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><BarChart3 className="w-5 h-5 text-secondary" /> Cadastros por Dia</h3>
                <div className="flex items-end gap-2 h-40 overflow-x-auto pb-2">
                  {dashboard.cadastros_por_dia.map((d, i) => {
                    const max = Math.max(...dashboard.cadastros_por_dia.map(x => x.total), 1);
                    const h = Math.max((d.total / max) * 100, 8);
                    return (
                      <div key={i} className="flex flex-col items-center gap-1 min-w-[48px]">
                        <span className="text-xs font-bold text-gray-700">{d.total}</span>
                        <div className="w-10 bg-secondary/80 rounded-t-lg transition-all duration-500 hover:bg-secondary" style={{ height: `${h}%` }}></div>
                        <span className="text-[10px] text-gray-400 whitespace-nowrap">{d.data.slice(5)}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Gênero */}
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><Users className="w-5 h-5 text-blue-500" /> Distribuição por Gênero</h3>
                <HorizontalBar data={dashboard.genero} color="bg-blue-500" />
              </div>

              {/* Café Especial */}
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><Coffee className="w-5 h-5 text-amber-700" /> Toma Café Especial?</h3>
                <div className="flex items-center gap-6 mt-4">
                  <div className="flex-1 text-center">
                    <div className="w-24 h-24 mx-auto rounded-full bg-green-50 border-4 border-green-400 flex items-center justify-center">
                      <span className="text-2xl font-bold text-green-700">{dashboard.cafe_especial.sim}</span>
                    </div>
                    <p className="mt-2 text-sm font-semibold text-green-700">Sim</p>
                  </div>
                  <div className="flex-1 text-center">
                    <div className="w-24 h-24 mx-auto rounded-full bg-gray-50 border-4 border-gray-300 flex items-center justify-center">
                      <span className="text-2xl font-bold text-gray-600">{dashboard.cafe_especial.nao}</span>
                    </div>
                    <p className="mt-2 text-sm font-semibold text-gray-500">Não</p>
                  </div>
                </div>
                {dashboard.total > 0 && (
                  <p className="text-center text-xs text-gray-400 mt-4">
                    {Math.round((dashboard.cafe_especial.sim / dashboard.total) * 100)}% dos participantes tomam café especial
                  </p>
                )}
              </div>

              {/* Top Cidades */}
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><MapPin className="w-5 h-5 text-red-500" /> Top Cidades</h3>
                <HorizontalBar data={dashboard.cidades} color="bg-red-400" />
              </div>

              {/* Top Países */}
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><MapPin className="w-5 h-5 text-emerald-500" /> Países</h3>
                <HorizontalBar data={dashboard.paises} color="bg-emerald-500" />
              </div>

              {/* Top Instituições */}
              <div className="bg-white rounded-2xl p-6 border border-gray-200 shadow-sm md:col-span-2">
                <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2"><Building2 className="w-5 h-5 text-violet-500" /> Top Instituições / Empresas</h3>
                <HorizontalBar data={dashboard.instituicoes} color="bg-violet-500" />
              </div>
            </div>
          </div>
        )}

        {/* ====== ABA CADASTROS ====== */}
        {activeTab === 'cadastros' && (
          <>
            {/* Filtros e Busca */}
            <div className="flex flex-col md:flex-row gap-4 mb-6">
              <div className="flex gap-2">
                {[
                  { key: 'todos', label: 'Todos' },
                  { key: 'pendentes', label: 'Pendentes' },
                  { key: 'impressas', label: 'Impressas' }
                ].map(f => (
                  <button key={f.key} onClick={() => setFiltro(f.key)}
                    className={`px-4 py-2 rounded-xl text-sm font-semibold transition-all ${filtro === f.key ? 'bg-primary text-white shadow-md' : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-50'}`}>
                    {f.label}
                  </button>
                ))}
              </div>
              <div className="flex-1 relative">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input type="text" placeholder="Buscar por nome, e-mail ou cidade..." value={busca} onChange={e => setBusca(e.target.value)}
                  className="w-full pl-11 pr-4 py-2.5 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary" />
              </div>
            </div>

            {/* Tabela */}
            <div className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="bg-gray-50 border-b border-gray-200">
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Participante</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Instituição</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Local</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Data</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
                      <th className="px-6 py-4 text-center text-xs font-bold text-gray-500 uppercase tracking-wider">Ações</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {cadastrosFiltrados.map(c => (
                      <tr key={c.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-6 py-4">
                          <p className="font-semibold text-gray-900">{c.nome}</p>
                          <p className="text-sm text-gray-500">{c.email}</p>
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-600">{c.instituicao || '—'}</td>
                        <td className="px-6 py-4 text-sm text-gray-600">{c.cidade}, {c.pais}</td>
                        <td className="px-6 py-4 text-sm text-gray-500">{new Date(c.criado_em).toLocaleDateString('pt-BR')}</td>
                        <td className="px-6 py-4">
                          {c.credencial_impressa ? (
                            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-green-50 text-green-700 text-xs font-semibold">
                              <CheckCircle2 className="w-3.5 h-3.5" /> Impressa
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-50 text-amber-700 text-xs font-semibold">
                              <Clock className="w-3.5 h-3.5" /> Pendente
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4">
                          <div className="flex items-center justify-center gap-2">
                            <button onClick={() => setCredencialModal({ id: c.id, nome: c.nome })} title="Visualizar"
                              className="p-2 rounded-xl bg-blue-50 text-blue-600 hover:bg-blue-100 transition-all"><Eye className="w-4 h-4" /></button>
                            <button onClick={() => imprimirCredencial(c.id)} title="Imprimir"
                              className="p-2 rounded-xl bg-secondary/10 text-secondary hover:bg-secondary/20 transition-all"><Printer className="w-4 h-4" /></button>
                            {!c.credencial_impressa && (
                              <button onClick={() => marcarImpressa(c.id)} title="Marcar Impressa"
                                className="p-2 rounded-xl bg-green-50 text-green-600 hover:bg-green-100 transition-all"><CheckCircle2 className="w-4 h-4" /></button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                    {cadastrosFiltrados.length === 0 && (
                      <tr><td colSpan={6} className="px-6 py-16 text-center text-gray-400">{loading ? 'Carregando...' : 'Nenhum cadastro encontrado.'}</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </main>

      {/* Modal Credencial */}
      {credencialModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-6" onClick={() => setCredencialModal(null)}>
          <div className="bg-white rounded-2xl p-6 max-w-3xl w-full shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-900">Credencial — {credencialModal.nome}</h3>
              <button onClick={() => setCredencialModal(null)} className="text-gray-400 hover:text-gray-600 text-xl">✕</button>
            </div>
            <img src={`/api/admin/credencial/${credencialModal.id}`} alt="Credencial" className="w-full rounded-xl border border-gray-200" />
            <div className="flex justify-end gap-3 mt-4">
              <button onClick={() => setCredencialModal(null)} className="px-5 py-2.5 rounded-xl bg-gray-100 text-gray-700 font-semibold hover:bg-gray-200 transition-all">Fechar</button>
              <button onClick={() => imprimirCredencial(credencialModal.id)} className="px-5 py-2.5 rounded-xl bg-secondary text-white font-semibold hover:bg-secondary/90 transition-all flex items-center gap-2">
                <Printer className="w-4 h-4" /> Imprimir
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
