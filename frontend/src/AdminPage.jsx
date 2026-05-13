import { useState, useEffect } from 'react';
import { Printer, CheckCircle2, Clock, RefreshCw, Users, Search, Eye, BarChart3, Coffee, MapPin, Building2, Download, LogOut, RotateCcw, Lock, Upload, Pencil, Trash2, X } from 'lucide-react';
import CountryCombobox from './components/CountryCombobox';
import { isValidCountry } from './constants/countries';

const TOKEN_KEY = 'admin_access_token';
const ESTADOS_BRASILEIROS = [
  'Acre',
  'Alagoas',
  'Amapá',
  'Amazonas',
  'Bahia',
  'Ceará',
  'Distrito Federal',
  'Espírito Santo',
  'Goiás',
  'Maranhão',
  'Mato Grosso',
  'Mato Grosso do Sul',
  'Minas Gerais',
  'Pará',
  'Paraíba',
  'Paraná',
  'Pernambuco',
  'Piauí',
  'Rio de Janeiro',
  'Rio Grande do Norte',
  'Rio Grande do Sul',
  'Rondônia',
  'Roraima',
  'Santa Catarina',
  'São Paulo',
  'Sergipe',
  'Tocantins',
];
const ESTADOS_BRASILEIROS_POR_UF = {
  AC: 'Acre',
  AL: 'Alagoas',
  AP: 'Amapá',
  AM: 'Amazonas',
  BA: 'Bahia',
  CE: 'Ceará',
  DF: 'Distrito Federal',
  ES: 'Espírito Santo',
  GO: 'Goiás',
  MA: 'Maranhão',
  MT: 'Mato Grosso',
  MS: 'Mato Grosso do Sul',
  MG: 'Minas Gerais',
  PA: 'Pará',
  PB: 'Paraíba',
  PR: 'Paraná',
  PE: 'Pernambuco',
  PI: 'Piauí',
  RJ: 'Rio de Janeiro',
  RN: 'Rio Grande do Norte',
  RS: 'Rio Grande do Sul',
  RO: 'Rondônia',
  RR: 'Roraima',
  SC: 'Santa Catarina',
  SP: 'São Paulo',
  SE: 'Sergipe',
  TO: 'Tocantins',
};

const isBrasil = (pais) => String(pais || '').trim().toLowerCase() === 'brasil';
const normalizarEstadoBrasileiro = (estado) => {
  const raw = String(estado || '').trim();
  if (!raw) return '';
  const porUf = ESTADOS_BRASILEIROS_POR_UF[raw.toUpperCase()];
  if (porUf) return porUf;
  return ESTADOS_BRASILEIROS.find(item => item.toLowerCase() === raw.toLowerCase()) || raw;
};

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
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY) || '');
  const [loginData, setLoginData] = useState({ username: '', password: '' });
  const [loginError, setLoginError] = useState('');
  const [loginLoading, setLoginLoading] = useState(false);
  const [authChecked, setAuthChecked] = useState(!localStorage.getItem(TOKEN_KEY));
  const [cadastros, setCadastros] = useState([]);
  const [stats, setStats] = useState({ total: 0, impressas: 0, pendentes: 0 });
  const [dashboard, setDashboard] = useState(null);
  const [filtro, setFiltro] = useState('todos');
  const [busca, setBusca] = useState('');
  const [loading, setLoading] = useState(true);
  const [credencialModal, setCredencialModal] = useState(null);
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [csvFile, setCsvFile] = useState(null);
  const [csvPreview, setCsvPreview] = useState(null);
  const [selectedRows, setSelectedRows] = useState([]);
  const [importLoading, setImportLoading] = useState(false);
  const [importResult, setImportResult] = useState(null);
  const [editModal, setEditModal] = useState(null);
  const [editLoading, setEditLoading] = useState(false);
  const [editError, setEditError] = useState('');
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard' ou 'cadastros'

  const logout = () => {
    if (credencialModal?.url) URL.revokeObjectURL(credencialModal.url);
    localStorage.removeItem(TOKEN_KEY);
    setAuthChecked(true);
    setToken('');
    setCadastros([]);
    setStats({ total: 0, impressas: 0, pendentes: 0 });
    setDashboard(null);
    setCredencialModal(null);
  };

  const authFetch = async (url, options = {}) => {
    const response = await fetch(url, {
      ...options,
      headers: {
        ...(options.headers || {}),
        Authorization: `Bearer ${token}`,
      },
    });
    if (response.status === 401 || response.status === 403) {
      logout();
      throw new Error('Sessao expirada. Faca login novamente.');
    }
    return response;
  };

  const fetchData = async () => {
    if (!token) {
      setLoading(false);
      return;
    }
    setLoading(true);
    try {
      const [cadRes, statsRes, dashRes] = await Promise.all([
        authFetch('/api/admin/cadastros'),
        authFetch('/api/admin/stats'),
        authFetch('/api/admin/dashboard'),
      ]);
      if (!cadRes.ok || !statsRes.ok || !dashRes.ok) {
        throw new Error('Erro ao carregar dados administrativos.');
      }
      setCadastros(await cadRes.json());
      setStats(await statsRes.json());
      setDashboard(await dashRes.json());
    } catch (err) {
      console.error('Erro ao carregar dados:', err);
    } finally {
      setLoading(false);
      setAuthChecked(true);
    }
  };

  useEffect(() => {
    fetchData();
  }, [token]);

  useEffect(() => {
    if (!token) return undefined;
    const interval = setInterval(fetchData, 15000);
    return () => clearInterval(interval);
  }, [token]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    setLoginLoading(true);
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginData),
      });
      if (!response.ok) {
        throw new Error('Usuario ou senha invalidos.');
      }
      const data = await response.json();
      localStorage.setItem(TOKEN_KEY, data.access_token);
      setAuthChecked(false);
      setToken(data.access_token);
      setLoginData({ username: '', password: '' });
    } catch (err) {
      setLoginError(err.message || 'Erro ao fazer login.');
    } finally {
      setLoginLoading(false);
    }
  };

  const marcarImpressa = async (id) => {
    await authFetch(`/api/admin/credencial/${id}/imprimir`, { method: 'POST' });
    fetchData();
  };

  const desmarcarImpressa = async (id) => {
    await authFetch(`/api/admin/credencial/${id}/desmarcar`, { method: 'POST' });
    fetchData();
  };

  const resetImportModal = () => {
    setCsvFile(null);
    setCsvPreview(null);
    setSelectedRows([]);
    setImportResult(null);
    setImportLoading(false);
  };

  const closeImportModal = () => {
    setImportModalOpen(false);
    resetImportModal();
  };

  const previewCsv = async () => {
    if (!csvFile) return;
    setImportLoading(true);
    setImportResult(null);
    try {
      const formData = new FormData();
      formData.append('arquivo', csvFile);
      const response = await authFetch('/api/admin/importar-csv/preview', {
        method: 'POST',
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Erro ao validar CSV.');
      }
      setCsvPreview(data);
      setSelectedRows(data.rows.filter(row => row.status === 'valid').map(row => row.row_number));
    } catch (err) {
      alert(err.message || 'Erro ao validar CSV.');
    } finally {
      setImportLoading(false);
    }
  };

  const toggleImportRow = (rowNumber) => {
    setSelectedRows(prev => prev.includes(rowNumber)
      ? prev.filter(item => item !== rowNumber)
      : [...prev, rowNumber]
    );
  };

  const confirmImport = async () => {
    const rows = (csvPreview?.rows || []).filter(row => selectedRows.includes(row.row_number));
    if (!rows.length) return;
    if (!window.confirm(`Serão importados ${rows.length} cadastros. Deseja continuar?`)) return;

    setImportLoading(true);
    try {
      const response = await authFetch('/api/admin/importar-csv/confirm', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rows }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Erro ao importar CSV.');
      }
      setImportResult(data);
      fetchData();
    } catch (err) {
      alert(err.message || 'Erro ao importar CSV.');
    } finally {
      setImportLoading(false);
    }
  };

  const openEditModal = (cadastro) => {
    setEditError('');
    setEditModal({
      id: cadastro.id,
      nome: cadastro.nome || '',
      instituicao: cadastro.instituicao || '',
      sigla: cadastro.sigla || '',
      email: cadastro.email || '',
      cpf: cadastro.cpf || '',
      genero: cadastro.genero || '',
      cidade: cadastro.cidade || '',
      estado: isBrasil(cadastro.pais) ? normalizarEstadoBrasileiro(cadastro.estado) : '',
      pais: cadastro.pais || '',
      toma_cafe_especial: cadastro.toma_cafe_especial || '',
      quantas_xicaras: cadastro.quantas_xicaras || '',
    });
  };

  const saveCadastro = async (e) => {
    e.preventDefault();
    if (!editModal) return;
    const requiredFields = ['nome', 'instituicao', 'email', 'genero', 'cidade', 'pais', 'toma_cafe_especial'];
    const missingField = requiredFields.find(field => !String(editModal[field] || '').trim());
    if (missingField) {
      setEditError('Preencha todos os campos obrigatorios antes de salvar.');
      return;
    }
    if (!isValidCountry(editModal.pais)) {
      setEditError('Selecione um país válido da lista.');
      return;
    }
    const estadoNormalizado = normalizarEstadoBrasileiro(editModal.estado);
    if (isBrasil(editModal.pais) && !ESTADOS_BRASILEIROS.includes(estadoNormalizado)) {
      setEditError('Selecione um estado brasileiro válido antes de salvar.');
      return;
    }
    setEditLoading(true);
    setEditError('');
    try {
      const { id, ...payload } = editModal;
      if (!isBrasil(payload.pais)) {
        payload.estado = '';
      } else {
        payload.estado = estadoNormalizado;
      }
      const response = await authFetch(`/api/admin/cadastro/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Erro ao salvar cadastro.');
      }
      setEditModal(null);
      fetchData();
    } catch (err) {
      setEditError(err.message || 'Erro ao salvar cadastro.');
    } finally {
      setEditLoading(false);
    }
  };

  const excluirCadastro = async (cadastro) => {
    const ok = window.confirm(`Tem certeza que deseja excluir o cadastro de ${cadastro.nome}? Esta ação não poderá ser desfeita.`);
    if (!ok) return;

    try {
      const response = await authFetch(`/api/admin/cadastro/${cadastro.id}`, { method: 'DELETE' });
      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Erro ao excluir cadastro.');
      }
      fetchData();
    } catch (err) {
      alert(err.message || 'Erro ao excluir cadastro.');
    }
  };

  const abrirCredencial = async (id) => {
    const response = await authFetch(`/api/admin/credencial/${id}`);
    if (!response.ok) {
      throw new Error('Erro ao carregar credencial.');
    }
    const blob = await response.blob();
    return URL.createObjectURL(blob);
  };

  const visualizarCredencial = async (cadastro) => {
    try {
      const url = await abrirCredencial(cadastro.id);
      setCredencialModal({ id: cadastro.id, nome: cadastro.nome, url });
    } catch (err) {
      console.error('Erro ao carregar credencial:', err);
      alert('Erro ao carregar credencial.');
    }
  };

  const fecharCredencialModal = () => {
    if (credencialModal?.url) URL.revokeObjectURL(credencialModal.url);
    setCredencialModal(null);
  };

  const imprimirCredencial = async (id) => {
    try {
      const url = await abrirCredencial(id);
      const printWindow = window.open('', '_blank', 'width=520,height=320');
      if (!printWindow) {
        alert('O navegador bloqueou a janela de impressão. Permita pop-ups para este site e tente novamente.');
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        return;
      }

      printWindow.document.write(`
        <!doctype html>
        <html>
          <head>
            <title></title>
            <style>
              @page {
                size: 62mm 29mm;
                margin: 0;
              }

              html,
              body {
                width: 62mm;
                height: 29mm;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background: transparent;
              }

              img {
                width: 62mm;
                height: 29mm;
                display: block;
                margin: 0;
                padding: 0;
                object-fit: contain;
              }

              @media print {
                html,
                body {
                  width: 62mm;
                  height: 29mm;
                  margin: 0;
                  padding: 0;
                  overflow: hidden;
                }

                img {
                  width: 62mm;
                  height: 29mm;
                }
              }
            </style>
          </head>
          <body>
            <img src="${url}" alt="Etiqueta" />
            <script>
              const img = document.querySelector('img');
              img.onload = () => {
                setTimeout(() => {
                  window.focus();
                  window.print();
                }, 150);
              };
              img.onerror = () => {
                document.body.textContent = '';
                window.close();
              };
            </script>
          </body>
        </html>
      `);
      printWindow.document.close();
      setTimeout(() => URL.revokeObjectURL(url), 120000);
    } catch (err) {
      console.error('Erro ao abrir credencial:', err);
      alert('Erro ao abrir credencial.');
    }
  };

  const nomeArquivoPdf = (nome) => {
    const normalized = (nome || 'etiqueta')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-zA-Z0-9_-]+/g, '-')
      .replace(/^-+|-+$/g, '')
      .toLowerCase();
    return `etiqueta-${normalized || 'participante'}.pdf`;
  };

  const baixarPdfCredencial = async (cadastro) => {
    try {
      const response = await authFetch(`/api/admin/credencial/${cadastro.id}/pdf`);
      if (!response.ok) {
        throw new Error('Erro ao gerar PDF da etiqueta.');
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = nomeArquivoPdf(cadastro.nome);
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (err) {
      console.error('Erro ao baixar PDF:', err);
      alert(err.message || 'Erro ao baixar PDF da etiqueta.');
    }
  };

  const exportarCSV = () => {
    if (!cadastros.length) return;
    const headers = ['ID','Nome','Instituição','E-mail','CPF','Gênero','Cidade','Estado','País','Café Especial','Xícaras','Impressa','Data'];
    const csvCell = (value) => `"${String(value ?? '').replace(/"/g, '""')}"`;
    const rows = cadastros.map(c => [
      c.id, c.nome, c.instituicao, c.email, c.cpf, c.genero,
      c.cidade, c.estado, c.pais, c.toma_cafe_especial,
      c.quantas_xicaras, c.credencial_impressa ? 'Sim' : 'Não',
      new Date(c.criado_em).toLocaleDateString('pt-BR')
    ]);
    const csv = [headers, ...rows].map(r => r.map(csvCell).join(',')).join('\n');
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

  const importStatusClass = (status) => {
    if (status === 'valid') return 'bg-green-50 text-green-700';
    if (status === 'duplicate_database' || status === 'duplicate_file') return 'bg-amber-50 text-amber-700';
    return 'bg-red-50 text-red-700';
  };

  const importStatusLabel = (status) => {
    if (status === 'valid') return 'Válida';
    if (status === 'duplicate_database') return 'Duplicada no banco';
    if (status === 'duplicate_file') return 'Duplicada no arquivo';
    return 'Erro';
  };

  const pctImpressas = stats.total > 0 ? Math.round((stats.impressas / stats.total) * 100) : 0;

  if (token && !authChecked) {
    return (
      <div className="min-h-screen bg-gray-50 font-sans flex items-center justify-center px-6">
        <div className="flex items-center gap-3 text-gray-600 font-semibold">
          <RefreshCw className="w-5 h-5 animate-spin" />
          Validando acesso...
        </div>
      </div>
    );
  }

  if (!token) {
    return (
      <div className="min-h-screen bg-gray-50 font-sans flex items-center justify-center px-6">
        <form onSubmit={handleLogin} className="w-full max-w-md bg-white rounded-2xl border border-gray-200 shadow-sm p-8">
          <div className="flex items-center gap-4 mb-8">
            <div className="w-12 h-12 rounded-xl bg-secondary/10 flex items-center justify-center">
              <Lock className="w-6 h-6 text-secondary" />
            </div>
            <div>
              <h1 className="text-xl font-serif font-bold text-gray-900">Login Administrativo</h1>
              <p className="text-xs text-gray-500 uppercase tracking-wider">Vila Cafe Internacional 2026</p>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Usuario</label>
              <input
                type="text"
                value={loginData.username}
                onChange={e => setLoginData(prev => ({ ...prev, username: e.target.value }))}
                required
                autoComplete="username"
                className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">Senha</label>
              <input
                type="password"
                value={loginData.password}
                onChange={e => setLoginData(prev => ({ ...prev, password: e.target.value }))}
                required
                autoComplete="current-password"
                className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary"
              />
            </div>
          </div>

          {loginError && <p className="mt-4 text-sm font-semibold text-red-600">{loginError}</p>}

          <button
            type="submit"
            disabled={loginLoading}
            className="mt-6 w-full py-3 rounded-xl bg-secondary text-white text-sm font-semibold hover:bg-secondary/90 disabled:opacity-60 transition-all"
          >
            {loginLoading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>
      </div>
    );
  }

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
            <button onClick={() => setImportModalOpen(true)} className="flex items-center gap-2 px-4 py-2 bg-blue-50 hover:bg-blue-100 rounded-xl text-sm font-semibold text-blue-700 transition-all" title="Importar CSV">
              <Upload className="w-4 h-4" /> Importar CSV
            </button>
            <button onClick={exportarCSV} className="flex items-center gap-2 px-4 py-2 bg-green-50 hover:bg-green-100 rounded-xl text-sm font-semibold text-green-700 transition-all" title="Exportar CSV">
              <Download className="w-4 h-4" /> CSV
            </button>
            <button onClick={fetchData} className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-xl text-sm font-semibold text-gray-700 transition-all">
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} /> Atualizar
            </button>
            <button onClick={logout} className="flex items-center gap-2 px-4 py-2 bg-red-50 hover:bg-red-100 rounded-xl text-sm font-semibold text-red-700 transition-all">
              <LogOut className="w-4 h-4" /> Sair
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
                <table className="w-full min-w-[1180px]">
                  <thead>
                    <tr className="bg-gray-50 border-b border-gray-200">
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Participante</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Instituição</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Local</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Data</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Status</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Etiqueta</th>
                      <th className="px-6 py-4 text-left text-xs font-bold text-gray-500 uppercase tracking-wider">Cadastro</th>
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
                        <td className="px-6 py-4 min-w-[260px]">
                          <span className="block mb-2 text-[11px] font-bold uppercase tracking-wider text-gray-400">Impressão</span>
                          <div className="grid grid-cols-2 gap-2">
                            <button onClick={() => visualizarCredencial(c)} title="Visualizar etiqueta"
                              className="inline-flex items-center justify-center gap-2 px-3 py-2 rounded-full bg-blue-50 text-blue-700 text-xs font-bold hover:bg-blue-100 transition-all"><Eye className="w-4 h-4" /> Ver</button>
                            <button onClick={() => imprimirCredencial(c.id)} title="Imprimir etiqueta"
                              className="inline-flex items-center justify-center gap-2 px-3 py-2 rounded-full bg-orange-50 text-orange-700 text-xs font-bold hover:bg-orange-100 transition-all"><Printer className="w-4 h-4" /> Imprimir</button>
                            <button onClick={() => baixarPdfCredencial(c)} title="Baixar etiqueta em PDF"
                              className="inline-flex items-center justify-center gap-2 px-3 py-2 rounded-full bg-indigo-50 text-indigo-700 text-xs font-bold hover:bg-indigo-100 transition-all"><Download className="w-4 h-4" /> PDF</button>
                            {!c.credencial_impressa ? (
                              <button onClick={() => marcarImpressa(c.id)} title="Marcar etiqueta como impressa"
                                className="inline-flex items-center justify-center gap-2 px-3 py-2 rounded-full bg-green-50 text-green-700 text-xs font-bold hover:bg-green-100 transition-all"><CheckCircle2 className="w-4 h-4" /> Impresso</button>
                            ) : (
                              <button onClick={() => desmarcarImpressa(c.id)} title="Voltar etiqueta para pendente"
                                className="inline-flex items-center justify-center gap-2 px-3 py-2 rounded-full bg-amber-50 text-amber-700 text-xs font-bold hover:bg-amber-100 transition-all"><RotateCcw className="w-4 h-4" /> Pendente</button>
                            )}
                          </div>
                        </td>
                        <td className="px-6 py-4 min-w-[170px]">
                          <span className="block mb-2 text-[11px] font-bold uppercase tracking-wider text-gray-400">Dados</span>
                          <div className="flex flex-col items-start gap-2">
                            <button onClick={() => openEditModal(c)} title="Ver todos os dados e editar cadastro"
                              className="inline-flex items-center gap-2 px-3 py-2 rounded-full bg-violet-50 text-violet-700 text-xs font-bold hover:bg-violet-100 transition-all"><Pencil className="w-4 h-4" /> Ver / Editar</button>
                            <button onClick={() => excluirCadastro(c)} title="Excluir cadastro"
                              className="inline-flex items-center gap-2 px-3 py-2 rounded-full bg-red-50 text-red-700 text-xs font-bold hover:bg-red-100 transition-all"><Trash2 className="w-4 h-4" /> Excluir</button>
                          </div>
                        </td>
                      </tr>
                    ))}
                    {cadastrosFiltrados.length === 0 && (
                      <tr><td colSpan={7} className="px-6 py-16 text-center text-gray-400">{loading ? 'Carregando...' : 'Nenhum cadastro encontrado.'}</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </main>

      {/* Modal Importacao CSV */}
      {importModalOpen && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-6" onClick={closeImportModal}>
          <div className="bg-white rounded-2xl p-6 max-w-7xl w-full max-h-[92vh] overflow-hidden shadow-2xl flex flex-col" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-5">
              <div>
                <h3 className="text-lg font-bold text-gray-900">Importar CSV</h3>
                <p className="text-sm text-gray-500">Selecione, valide e confirme somente as linhas desejadas.</p>
              </div>
              <button onClick={closeImportModal} className="p-2 rounded-xl text-gray-400 hover:bg-gray-100 hover:text-gray-600"><X className="w-5 h-5" /></button>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-[320px_minmax(0,1fr)] gap-6 flex-1 min-h-0 overflow-hidden">
              <div className="space-y-4 min-h-0 overflow-y-auto pr-1">
                <div className="border border-dashed border-gray-300 rounded-2xl p-5 bg-gray-50">
                  <label className="block text-sm font-semibold text-gray-700 mb-2">Arquivo CSV</label>
                  <input type="file" accept=".csv,text/csv" onChange={e => { setCsvFile(e.target.files?.[0] || null); setCsvPreview(null); setImportResult(null); setSelectedRows([]); }}
                    className="block w-full text-sm text-gray-600 file:mr-3 file:py-2 file:px-3 file:rounded-xl file:border-0 file:bg-blue-50 file:text-blue-700 file:font-semibold" />
                  {csvFile && <p className="text-xs text-gray-500 mt-2 truncate">{csvFile.name}</p>}
                </div>

                <button onClick={previewCsv} disabled={!csvFile || importLoading}
                  className="w-full py-3 rounded-xl bg-blue-600 text-white text-sm font-semibold hover:bg-blue-700 disabled:opacity-50 transition-all">
                  {importLoading && !importResult ? 'Validando...' : 'Pré-validar CSV'}
                </button>

                {csvPreview && (
                  <div className="grid grid-cols-2 gap-3">
                    <div className="bg-gray-50 rounded-xl p-3"><p className="text-xs text-gray-500">Linhas</p><p className="text-2xl font-bold">{csvPreview.total_linhas}</p></div>
                    <div className="bg-green-50 rounded-xl p-3"><p className="text-xs text-green-700">Válidas</p><p className="text-2xl font-bold text-green-700">{csvPreview.validos}</p></div>
                    <div className="bg-amber-50 rounded-xl p-3"><p className="text-xs text-amber-700">Duplicadas</p><p className="text-2xl font-bold text-amber-700">{csvPreview.duplicados}</p></div>
                    <div className="bg-red-50 rounded-xl p-3"><p className="text-xs text-red-700">Erros</p><p className="text-2xl font-bold text-red-700">{csvPreview.com_erros}</p></div>
                  </div>
                )}

                {csvPreview && (
                  <button onClick={confirmImport} disabled={selectedRows.length === 0 || importLoading}
                    className="w-full py-3 rounded-xl bg-secondary text-white text-sm font-semibold hover:bg-secondary/90 disabled:opacity-50 transition-all">
                    {importLoading && importResult ? 'Importando...' : `Confirmar ${selectedRows.length} selecionados`}
                  </button>
                )}

                {importResult && (
                  <div className="rounded-2xl border border-gray-200 p-4">
                    <h4 className="font-bold text-gray-900 mb-3">Resultado</h4>
                    <div className="grid grid-cols-3 gap-2 text-center">
                      <div><p className="text-xl font-bold text-green-700">{importResult.criados}</p><p className="text-xs text-gray-500">Criados</p></div>
                      <div><p className="text-xl font-bold text-amber-700">{importResult.ignorados}</p><p className="text-xs text-gray-500">Ignorados</p></div>
                      <div><p className="text-xl font-bold text-red-700">{importResult.erros}</p><p className="text-xs text-gray-500">Erros</p></div>
                    </div>
                    {importResult.detalhes?.length > 0 && (
                      <div className="mt-4 max-h-40 overflow-auto space-y-2">
                        {importResult.detalhes.map((item, i) => (
                          <div key={`${item.row_number}-${i}`} className="text-xs rounded-lg bg-gray-50 p-2 text-gray-600">
                            Linha {item.row_number}: {item.mensagem}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>

              <div className="min-h-[320px] overflow-auto border border-gray-200 rounded-2xl">
                {!csvPreview ? (
                  <div className="h-full min-h-[320px] flex items-center justify-center text-gray-400 text-sm">A prévia aparecerá aqui após a validação.</div>
                ) : (
                  <table className="min-w-[1100px] w-full text-sm">
                    <thead className="bg-gray-50 sticky top-0 z-10">
                      <tr>
                        <th className="px-4 py-3 text-left">Sel.</th>
                        <th className="px-4 py-3 text-left">Linha</th>
                        <th className="px-4 py-3 text-left">Nome</th>
                        <th className="px-4 py-3 text-left">Instituição</th>
                        <th className="px-4 py-3 text-left">Sigla</th>
                        <th className="px-4 py-3 text-left">E-mail</th>
                        <th className="px-4 py-3 text-left">Local</th>
                        <th className="px-4 py-3 text-left">Status</th>
                        <th className="px-4 py-3 text-left">Erros/Avisos</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                      {csvPreview.rows.map(row => {
                        const selectable = row.status === 'valid';
                        return (
                          <tr key={row.row_number} className={`hover:bg-gray-50 ${row.status === 'error' ? 'bg-red-50/40' : row.status !== 'valid' ? 'bg-amber-50/40' : ''}`}>
                            <td className="px-4 py-3">
                              <input type="checkbox" disabled={!selectable} checked={selectedRows.includes(row.row_number)}
                                onChange={() => toggleImportRow(row.row_number)} className="w-4 h-4 accent-secondary disabled:opacity-40" />
                            </td>
                            <td className="px-4 py-3 text-gray-500">{row.row_number}</td>
                            <td className="px-4 py-3 font-semibold text-gray-900">{row.nome || '-'}</td>
                            <td className="px-4 py-3 text-gray-600">{row.instituicao || '-'}</td>
                            <td className="px-4 py-3 text-gray-600">{row.sigla || '-'}</td>
                            <td className="px-4 py-3 text-gray-600">{row.email || '-'}</td>
                            <td className="px-4 py-3 text-gray-600">{row.cidade || '-'}, {row.pais || '-'}</td>
                            <td className="px-4 py-3"><span className={`px-2 py-1 rounded-full text-xs font-semibold ${importStatusClass(row.status)}`}>{importStatusLabel(row.status)}</span></td>
                            <td className="px-4 py-3 text-xs text-gray-600 min-w-[260px]">
                              {[...(row.errors || []), ...(row.warnings || [])].length > 0 ? (
                                <div className="space-y-1.5">
                                  {(row.errors || []).map((error, index) => (
                                    <div key={`error-${index}`} className="rounded-lg bg-red-100 px-2 py-1 font-medium text-red-700">
                                      {error}
                                    </div>
                                  ))}
                                  {(row.warnings || []).map((warning, index) => (
                                    <div key={`warning-${index}`} className="rounded-lg bg-amber-100 px-2 py-1 font-medium text-amber-800">
                                      {warning}
                                    </div>
                                  ))}
                                </div>
                              ) : '-'}
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Modal Edicao */}
      {editModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-6" onClick={() => setEditModal(null)}>
          <form onSubmit={saveCadastro} className="bg-white rounded-2xl p-6 max-w-3xl w-full max-h-[90vh] overflow-auto shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-5">
              <div>
                <h3 className="text-lg font-bold text-gray-900">Editar Cadastro</h3>
                <p className="text-sm text-gray-500">A credencial será regenerada após salvar.</p>
              </div>
              <button type="button" onClick={() => setEditModal(null)} className="p-2 rounded-xl text-gray-400 hover:bg-gray-100 hover:text-gray-600"><X className="w-5 h-5" /></button>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                ['nome', 'Nome'],
                ['instituicao', 'Instituição'],
                ['sigla', 'Sigla'],
                ['email', 'E-mail'],
                ['cpf', 'CPF'],
                ['genero', 'Gênero'],
                ['cidade', 'Cidade'],
                ['estado', 'Estado'],
                ['pais', 'País'],
                ['toma_cafe_especial', 'Toma café especial?'],
                ['quantas_xicaras', 'Quantas xícaras?'],
              ].map(([field, label]) => (
                <div key={field}>
                  <label className="block text-sm font-semibold text-gray-700 mb-2">
                    {label}{['nome', 'instituicao', 'email', 'genero', 'cidade', 'pais', 'toma_cafe_especial'].includes(field) || (field === 'estado' && isBrasil(editModal.pais)) ? ' *' : ''}
                  </label>
                  {field === 'estado' && isBrasil(editModal.pais) ? (
                    <select
                      value={editModal.estado}
                      onChange={e => setEditModal(prev => ({ ...prev, estado: e.target.value }))}
                      required
                      className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary"
                    >
                      <option value="">Selecione</option>
                      {ESTADOS_BRASILEIROS.map(estado => (
                        <option key={estado} value={estado}>{estado}</option>
                      ))}
                    </select>
                  ) : field === 'estado' ? (
                    <input
                      value=""
                      disabled
                      placeholder="Não obrigatório para exterior"
                      className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-gray-50 text-sm text-gray-400"
                    />
                  ) : field === 'pais' ? (
                    <CountryCombobox
                      value={editModal.pais}
                      onChange={pais => setEditModal(prev => ({
                        ...prev,
                        pais,
                        ...(!isBrasil(pais) ? { estado: '' } : {}),
                      }))}
                      language="pt"
                      placeholder="Digite para buscar"
                      className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary"
                    />
                  ) : (
                    <input
                      value={editModal[field]}
                      onChange={e => setEditModal(prev => ({
                        ...prev,
                        [field]: e.target.value,
                        ...(field === 'pais' && !isBrasil(e.target.value) ? { estado: '' } : {}),
                      }))}
                      required={['nome', 'instituicao', 'email', 'genero', 'cidade', 'pais', 'toma_cafe_especial'].includes(field)}
                      className="w-full px-4 py-3 rounded-xl border border-gray-200 bg-white text-sm focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary"
                    />
                  )}
                </div>
              ))}
            </div>

            {editError && <p className="mt-4 text-sm font-semibold text-red-600">{editError}</p>}

            <div className="flex justify-end gap-3 mt-6">
              <button type="button" onClick={() => setEditModal(null)} className="px-5 py-2.5 rounded-xl bg-gray-100 text-gray-700 font-semibold hover:bg-gray-200 transition-all">Cancelar</button>
              <button type="submit" disabled={editLoading} className="px-5 py-2.5 rounded-xl bg-secondary text-white font-semibold hover:bg-secondary/90 disabled:opacity-50 transition-all">
                {editLoading ? 'Salvando...' : 'Salvar'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Modal Etiqueta */}
      {credencialModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-6" onClick={fecharCredencialModal}>
          <div className="bg-white rounded-2xl p-6 max-w-3xl w-full shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-900">Etiqueta — {credencialModal.nome}</h3>
              <button onClick={fecharCredencialModal} className="text-gray-400 hover:text-gray-600 text-xl">✕</button>
            </div>
            <img src={credencialModal.url} alt="Etiqueta" className="w-full max-w-[62mm] mx-auto rounded-xl border border-gray-200 bg-white" />
            <p className="mt-4 rounded-xl bg-amber-50 px-4 py-3 text-sm font-medium text-amber-800">
              Para impressão direta, use escala 100%, sem ajustar à página. Se o Chrome não reconhecer o tamanho 62 mm × 29 mm, baixe o PDF da etiqueta e imprima em tamanho real.
            </p>
            <div className="flex justify-end gap-3 mt-4">
              <button onClick={fecharCredencialModal} className="px-5 py-2.5 rounded-xl bg-gray-100 text-gray-700 font-semibold hover:bg-gray-200 transition-all">Fechar</button>
              <button onClick={() => baixarPdfCredencial(credencialModal)} className="px-5 py-2.5 rounded-xl bg-blue-50 text-blue-700 font-semibold hover:bg-blue-100 transition-all flex items-center gap-2">
                <Download className="w-4 h-4" /> Baixar PDF
              </button>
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
