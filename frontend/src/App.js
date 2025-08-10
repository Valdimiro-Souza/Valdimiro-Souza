import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [currentView, setCurrentView] = useState('dashboard');
  const [colaboradores, setColaboradores] = useState([]);
  const [selectedColaborador, setSelectedColaborador] = useState(null);
  const [dashboardData, setDashboardData] = useState(null);
  const [racs, setRacs] = useState([]);

  // Caregar dados iniciais
  useEffect(() => {
    carregarDashboard();
    carregarColaboradores();
  }, []);

  const carregarDashboard = async () => {
    try {
      const response = await axios.get(`${API}/dashboard`);
      setDashboardData(response.data);
    } catch (error) {
      console.error('Erro ao carregar dashboard:', error);
    }
  };

  const carregarColaboradores = async () => {
    try {
      const response = await axios.get(`${API}/colaboradores`);
      setColaboradores(response.data);
    } catch (error) {
      console.error('Erro ao carregar colaboradores:', error);
    }
  };

  const carregarRacsColaborador = async (colaboradorId) => {
    try {
      const response = await axios.get(`${API}/racs/colaborador/${colaboradorId}`);
      setRacs(response.data);
    } catch (error) {
      console.error('Erro ao carregar RACs:', error);
    }
  };

  const formatarData = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR');
  };

  const obterCorStatus = (status) => {
    switch (status) {
      case 'valido': return 'bg-green-100 text-green-800';
      case 'vencendo': return 'bg-yellow-100 text-yellow-800';
      case 'vencido': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const obterTextoStatus = (status) => {
    switch (status) {
      case 'valido': return 'Válido';
      case 'vencendo': return 'Vencendo';
      case 'vencido': return 'Vencido';
      default: return 'Desconhecido';
    }
  };

  const adicionarColaborador = async (nome, cargo, setor) => {
    try {
      await axios.post(`${API}/colaboradores`, { nome, cargo, setor });
      carregarColaboradores();
      carregarDashboard();
    } catch (error) {
      console.error('Erro ao adicionar colaborador:', error);
    }
  };

  const adicionarRAC = async (colaboradorId, categoria, tipo, codigo, dataVencimento, observacoes) => {
    try {
      await axios.post(`${API}/racs`, {
        colaborador_id: colaboradorId,
        categoria,
        tipo,
        codigo,
        data_vencimento: new Date(dataVencimento).toISOString(),
        observacoes
      });
      carregarRacsColaborador(colaboradorId);
      carregarDashboard();
    } catch (error) {
      console.error('Erro ao adicionar RAC:', error);
    }
  };

  const DashboardView = () => (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h1 className="text-4xl font-bold text-gray-800 mb-2">Sistema de Gestão RACs</h1>
        <p className="text-gray-600">Requisitos de Atividades Críticas</p>
      </div>

      {dashboardData && (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
            <div className="stats-card stats-card-total">
              <div className="flex items-center">
                <div className="p-3 rounded-full bg-white bg-opacity-30 mr-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm opacity-90">Total de Colaboradores</p>
                  <p className="text-white text-2xl font-bold">{dashboardData.total_colaboradores}</p>
                </div>
              </div>
            </div>

            <div className="stats-card stats-card-completed">
              <div className="flex items-center">
                <div className="p-3 rounded-full bg-white bg-opacity-30 mr-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm opacity-90">RACs Válidos</p>
                  <p className="text-white text-2xl font-bold">{dashboardData.racs_validos}</p>
                </div>
              </div>
            </div>

            <div className="stats-card stats-card-warning">
              <div className="flex items-center">
                <div className="p-3 rounded-full bg-white bg-opacity-30 mr-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm opacity-90">RACs Vencendo</p>
                  <p className="text-white text-2xl font-bold">{dashboardData.racs_vencendo}</p>
                </div>
              </div>
            </div>

            <div className="stats-card stats-card-urgent">
              <div className="flex items-center">
                <div className="p-3 rounded-full bg-white bg-opacity-30 mr-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm opacity-90">RACs Vencidos</p>
                  <p className="text-white text-2xl font-bold">{dashboardData.racs_vencidos}</p>
                </div>
              </div>
            </div>

            <div className="stats-card stats-card-info">
              <div className="flex items-center">
                <div className="p-3 rounded-full bg-white bg-opacity-30 mr-4">
                  <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd"/>
                  </svg>
                </div>
                <div>
                  <p className="text-white text-sm opacity-90">Total de RACs</p>
                  <p className="text-white text-2xl font-bold">{dashboardData.total_racs}</p>
                </div>
              </div>
            </div>
          </div>

          {dashboardData.racs_proximos_7_dias.length > 0 && (
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-xl font-semibold text-gray-800 mb-4">⚠️ RACs Vencendo nos Próximos 7 Dias</h3>
              <div className="space-y-3">
                {dashboardData.racs_proximos_7_dias.map((rac, index) => (
                  <div key={index} className="flex justify-between items-center p-4 bg-yellow-50 border border-yellow-200 rounded-xl">
                    <div>
                      <p className="font-semibold text-gray-800">{rac.colaborador_nome}</p>
                      <p className="text-sm text-gray-600">{rac.categoria} - {rac.tipo}</p>
                      <p className="text-xs text-gray-500">{rac.codigo}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-medium text-yellow-800">Vence em:</p>
                      <p className="text-lg font-bold text-yellow-900">{formatarData(rac.data_vencimento)}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );

  const ColaboradoresView = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">Colaboradores</h2>
        <button
          onClick={() => setCurrentView('novo-colaborador')}
          className="bg-purple-500 hover:bg-purple-600 text-white px-6 py-2 rounded-xl font-medium transition-colors"
        >
          + Novo Colaborador
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {colaboradores.map((colaborador) => (
          <div
            key={colaborador.id}
            className="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-all cursor-pointer hover:transform hover:scale-[1.02]"
            onClick={() => {
              setSelectedColaborador(colaborador);
              carregarRacsColaborador(colaborador.id);
              setCurrentView('detalhes-colaborador');
            }}
          >
            <div className="flex items-center mb-4">
              <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mr-4">
                <svg className="w-6 h-6 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd"/>
                </svg>
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-800">{colaborador.nome}</h3>
                {colaborador.cargo && (
                  <p className="text-sm text-gray-600">{colaborador.cargo}</p>
                )}
                {colaborador.setor && (
                  <p className="text-xs text-gray-500">{colaborador.setor}</p>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );

  const DetalhesColaboradorView = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <button
            onClick={() => setCurrentView('colaboradores')}
            className="mr-4 p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <svg className="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7"/>
            </svg>
          </button>
          <div>
            <h2 className="text-2xl font-bold text-gray-800">{selectedColaborador?.nome}</h2>
            <p className="text-gray-600">{selectedColaborador?.cargo} - {selectedColaborador?.setor}</p>
          </div>
        </div>
        <button
          onClick={() => setCurrentView('novo-rac')}
          className="bg-purple-500 hover:bg-purple-600 text-white px-6 py-2 rounded-xl font-medium transition-colors"
        >
          + Novo RAC
        </button>
      </div>

      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">RACs do Colaborador</h3>
        {racs.length === 0 ? (
          <p className="text-gray-500 text-center py-8">Nenhum RAC cadastrado para este colaborador.</p>
        ) : (
          <div className="space-y-4">
            {racs.map((rac) => (
              <div key={rac.id} className="p-4 border border-gray-200 rounded-xl hover:bg-gray-50 transition-colors">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center mb-2">
                      <h4 className="text-lg font-semibold text-gray-800 mr-3">{rac.categoria}</h4>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${obterCorStatus(rac.status)}`}>
                        {obterTextoStatus(rac.status)}
                      </span>
                    </div>
                    <p className="text-gray-700 mb-1">{rac.tipo}</p>
                    <p className="text-sm text-gray-600 mb-2">Código: {rac.codigo}</p>
                    {rac.observacoes && (
                      <p className="text-sm text-gray-500">{rac.observacoes}</p>
                    )}
                  </div>
                  <div className="text-right ml-4">
                    <p className="text-sm text-gray-600">Vencimento:</p>
                    <p className="text-lg font-semibold text-gray-800">{formatarData(rac.data_vencimento)}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );

  const NovoColaboradorView = () => {
    const [nome, setNome] = useState('');
    const [cargo, setCargo] = useState('');
    const [setor, setSetor] = useState('');

    const handleSubmit = async (e) => {
      e.preventDefault();
      if (nome.trim()) {
        await adicionarColaborador(nome, cargo, setor);
        setNome('');
        setCargo('');
        setSetor('');
        setCurrentView('colaboradores');
      }
    };

    return (
      <div className="max-w-2xl mx-auto">
        <div className="flex items-center mb-6">
          <button
            onClick={() => setCurrentView('colaboradores')}
            className="mr-4 p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <svg className="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7"/>
            </svg>
          </button>
          <h2 className="text-2xl font-bold text-gray-800">Novo Colaborador</h2>
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Nome *</label>
              <input
                type="text"
                value={nome}
                onChange={(e) => setNome(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Cargo</label>
              <input
                type="text"
                value={cargo}
                onChange={(e) => setCargo(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Setor</label>
              <input
                type="text"
                value={setor}
                onChange={(e) => setSetor(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>
            <div className="flex gap-4 pt-4">
              <button
                type="button"
                onClick={() => setCurrentView('colaboradores')}
                className="flex-1 px-6 py-3 border border-gray-300 rounded-xl font-medium text-gray-700 hover:bg-gray-50 transition-colors"
              >
                Cancelar
              </button>
              <button
                type="submit"
                className="flex-1 px-6 py-3 bg-purple-500 hover:bg-purple-600 text-white rounded-xl font-medium transition-colors"
              >
                Salvar
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  };

  const NovoRACView = () => {
    const [categoria, setCategoria] = useState('');
    const [tipo, setTipo] = useState('');
    const [codigo, setCodigo] = useState('');
    const [dataVencimento, setDataVencimento] = useState('');
    const [observacoes, setObservacoes] = useState('');

    const categoriasRAC = [
      'RAC 01 - Trabalho em Altura',
      'RAC 02 - Veículos Automotores',
      'RAC 03 - Operação de Equipamentos Móveis',
      'RAC 04 - Bloqueio/Identificação/Zero Energia',
      'RAC 05 - Içamento de Cargas',
      'RAC 06 - Espaço Confinado',
      'RAC 07 - Proteção de Máquinas',
      'RAC 11 - Metal Líquido',
      'Outros'
    ];

    const handleSubmit = async (e) => {
      e.preventDefault();
      if (categoria && tipo && codigo && dataVencimento && selectedColaborador) {
        await adicionarRAC(selectedColaborador.id, categoria, tipo, codigo, dataVencimento, observacoes);
        setCategoria('');
        setTipo('');
        setCodigo('');
        setDataVencimento('');
        setObservacoes('');
        setCurrentView('detalhes-colaborador');
      }
    };

    return (
      <div className="max-w-2xl mx-auto">
        <div className="flex items-center mb-6">
          <button
            onClick={() => setCurrentView('detalhes-colaborador')}
            className="mr-4 p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <svg className="w-6 h-6 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7"/>
            </svg>
          </button>
          <h2 className="text-2xl font-bold text-gray-800">Novo RAC - {selectedColaborador?.nome}</h2>
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6">
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Categoria *</label>
              <select
                value={categoria}
                onChange={(e) => setCategoria(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                required
              >
                <option value="">Selecione uma categoria</option>
                {categoriasRAC.map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Tipo/Nome do Treinamento *</label>
              <input
                type="text"
                value={tipo}
                onChange={(e) => setTipo(e.target.value)}
                placeholder="Ex: NR-35 - Trabalho em Altura"
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Código *</label>
              <input
                type="text"
                value={codigo}
                onChange={(e) => setCodigo(e.target.value)}
                placeholder="Ex: PRO-26780, NR-35"
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Data de Vencimento *</label>
              <input
                type="date"
                value={dataVencimento}
                onChange={(e) => setDataVencimento(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Observações</label>
              <textarea
                value={observacoes}
                onChange={(e) => setObservacoes(e.target.value)}
                rows="3"
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-purple-500 focus:border-transparent"
              />
            </div>
            <div className="flex gap-4 pt-4">
              <button
                type="button"
                onClick={() => setCurrentView('detalhes-colaborador')}
                className="flex-1 px-6 py-3 border border-gray-300 rounded-xl font-medium text-gray-700 hover:bg-gray-50 transition-colors"
              >
                Cancelar
              </button>
              <button
                type="submit"
                className="flex-1 px-6 py-3 bg-purple-500 hover:bg-purple-600 text-white rounded-xl font-medium transition-colors"
              >
                Salvar RAC
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  };

  const renderView = () => {
    switch (currentView) {
      case 'dashboard': return <DashboardView />;
      case 'colaboradores': return <ColaboradoresView />;
      case 'detalhes-colaborador': return <DetalhesColaboradorView />;
      case 'novo-colaborador': return <NovoColaboradorView />;
      case 'novo-rac': return <NovoRACView />;
      default: return <DashboardView />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-indigo-100">
      <nav className="bg-white shadow-lg border-b border-purple-100">
        <div className="container mx-auto px-6 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-purple-600">RAC Manager</h1>
            </div>
            <div className="flex space-x-2">
              <button
                onClick={() => setCurrentView('dashboard')}
                className={`nav-item ${currentView === 'dashboard' ? 'nav-item-active' : 'nav-item-inactive'}`}
              >
                Dashboard
              </button>
              <button
                onClick={() => setCurrentView('colaboradores')}
                className={`nav-item ${currentView === 'colaboradores' || currentView === 'detalhes-colaborador' || currentView === 'novo-colaborador' || currentView === 'novo-rac' ? 'nav-item-active' : 'nav-item-inactive'}`}
              >
                Colaboradores
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="container mx-auto px-6 py-8">
        {renderView()}
      </main>
    </div>
  );
}

export default App;