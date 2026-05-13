import { useState, useEffect, useRef } from 'react';
import { CheckCircle2, ChevronRight } from 'lucide-react';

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

const isBrasil = (pais) => String(pais || '').trim().toLowerCase() === 'brasil';

export default function CadastroPage() {
  const [formData, setFormData] = useState({
    nome: '', instituicao: '', email: '', cpf: '', genero: '',
    cidade: '', estado: '', pais: 'Brasil',
    toma_cafe_especial: 'Não', quantas_xicaras: '',
    lgpd: false,
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitSuccess, setSubmitSuccess] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const heroRef = useRef(null);

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.querySelectorAll('.stagger-item').forEach((el, i) => {
            el.style.animationDelay = `${i * 0.15}s`;
            el.classList.add('animate-fade-in-up');
          });
        }
      });
    }, { threshold: 0.1 });
    if (heroRef.current) observer.observe(heroRef.current);
    return () => observer.disconnect();
  }, []);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
      ...(name === 'pais' && !isBrasil(value) ? { estado: '' } : {}),
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitError('');
    const requiredFields = [
      ['nome', 'nome completo'],
      ['instituicao', 'instituicao ou empresa'],
      ['email', 'e-mail'],
      ['cpf', 'CPF'],
      ['genero', 'genero'],
      ['cidade', 'cidade'],
      ['pais', 'pais'],
      ['toma_cafe_especial', 'resposta sobre cafe especial'],
    ];
    const missingField = requiredFields.find(([field]) => !String(formData[field] || '').trim());
    if (missingField) {
      setSubmitError(`Informe ${missingField[1]} para continuar.`);
      return;
    }
    if (isBrasil(formData.pais) && !ESTADOS_BRASILEIROS.includes(formData.estado)) {
      setSubmitError('Selecione um estado brasileiro válido para continuar.');
      return;
    }
    if (!formData.lgpd) {
      setSubmitError('Você precisa autorizar o uso dos dados para continuar.');
      return;
    }
    setIsSubmitting(true);
    try {
      const response = await fetch('/api/cadastro', {
        method: 'POST',
        body: JSON.stringify(formData),
        headers: { 'Content-Type': 'application/json' }
      });
      if (response.ok) {
        setSubmitSuccess(true);
      } else {
        const err = await response.json().catch(() => ({}));
        const detail = err.detail;
        if (response.status === 409) {
          setSubmitError('Este e-mail já está cadastrado.');
        } else if (response.status === 400 && typeof detail === 'string' && detail.toLowerCase().includes('autorizar')) {
          setSubmitError('Você precisa autorizar o uso dos dados para continuar.');
        } else if (response.status === 422) {
          const invalidEmail = Array.isArray(detail) && detail.some(item => item.loc?.includes('email'));
          setSubmitError(invalidEmail ? 'Informe um e-mail válido.' : 'Verifique os campos obrigatórios e tente novamente.');
        } else {
          setSubmitError('Não foi possível concluir o cadastro agora. Tente novamente em instantes.');
        }
      }
    } catch (error) {
      console.error('Erro:', error);
      setSubmitError('Nao foi possivel concluir o cadastro agora. Tente novamente em instantes.');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (submitSuccess) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 text-center font-sans">
        <CheckCircle2 className="w-24 h-24 text-secondary mb-6" />
        <h1 className="text-4xl font-serif text-primary font-bold mb-4">Cadastro Concluído!</h1>
        <p className="text-lg text-contrast/80 max-w-md">
          Seus dados foram enviados com sucesso. Sua credencial será impressa pela organização do evento.
        </p>
      </div>
    );
  }

  const inputClasses = "w-full px-5 py-4 rounded-2xl bg-white/80 border border-primary/20 text-contrast font-sans placeholder:text-contrast/40 focus:outline-none focus:ring-2 focus:ring-secondary/50 focus:border-secondary transition-all duration-300";
  const labelClasses = "block text-sm font-sans font-semibold text-primary/80 mb-2 tracking-wide uppercase";

  return (
    <div className="relative min-h-screen bg-background">
      <div className="fixed inset-0 z-0">
        <img src="/layout.png" alt="Textura Orgânica" className="w-full h-full object-cover" />
        <div className="absolute inset-0 bg-primary/70 mix-blend-multiply"></div>
        <div className="absolute inset-0 bg-gradient-to-b from-black/40 via-transparent to-background"></div>
      </div>

      <div className="relative z-10 flex flex-col min-h-screen">
        <header className="w-full py-12 px-6 lg:px-12 flex justify-center">
          <img src="/logo.png" alt="Vila Café Logo" className="w-48 object-contain drop-shadow-2xl" />
        </header>

        <section ref={heroRef} className="px-6 lg:px-12 pt-12 pb-24 max-w-7xl mx-auto w-full">
          <div className="max-w-3xl">
            <div className="stagger-item inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/10 backdrop-blur-md border border-white/20 mb-8">
              <span className="w-2 h-2 rounded-full bg-secondary animate-pulse"></span>
              <span className="text-white/90 text-xs font-sans tracking-widest uppercase font-semibold">Cadastros Abertos</span>
            </div>
            <h1 className="stagger-item text-5xl md:text-7xl font-serif text-white font-bold leading-tight mb-6">
              Cadastro Vila Café <br className="hidden md:block"/> Internacional 2026
            </h1>
            <p className="stagger-item text-xl text-white/70 font-sans max-w-xl leading-relaxed">
              14 a 17 de maio de 2026 • Patos de Minas, MG
            </p>
          </div>
        </section>

        <section className="px-6 lg:px-12 pb-24 max-w-3xl mx-auto w-full">
          <form onSubmit={handleSubmit} className="space-y-6 bg-background/90 backdrop-blur-xl p-8 md:p-12 rounded-3xl border border-primary/10 shadow-2xl">
            <h2 className="text-3xl font-serif text-primary font-bold mb-2">Dados do Participante</h2>
            <p className="text-contrast/60 font-sans mb-8">Preencha seus dados para garantir sua presença no evento.</p>
            
            <div>
              <label className={labelClasses}>Nome Completo *</label>
              <input type="text" name="nome" value={formData.nome} onChange={handleChange} required className={inputClasses} placeholder="Seu nome completo" />
            </div>
            <div>
              <label className={labelClasses}>Instituição ou Empresa *</label>
              <input type="text" name="instituicao" value={formData.instituicao} onChange={handleChange} required className={inputClasses} placeholder="Onde você trabalha ou estuda" />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className={labelClasses}>E-mail *</label>
                <input type="email" name="email" value={formData.email} onChange={handleChange} required className={inputClasses} placeholder="seu@email.com" />
              </div>
              <div>
                <label className={labelClasses}>CPF *</label>
                <input type="text" name="cpf" value={formData.cpf} onChange={handleChange} required className={inputClasses} placeholder="000.000.000-00" />
              </div>
            </div>
            <div>
              <label className={labelClasses}>Gênero *</label>
              <select name="genero" value={formData.genero} onChange={handleChange} required className={inputClasses}>
                <option value="">Selecione</option>
                <option value="Masculino">Masculino</option>
                <option value="Feminino">Feminino</option>
                <option value="Outro">Outro</option>
                <option value="Prefiro não dizer">Prefiro não dizer</option>
              </select>
            </div>
            <div className={`grid grid-cols-1 ${isBrasil(formData.pais) ? 'md:grid-cols-3' : 'md:grid-cols-2'} gap-6`}>
              <div>
                <label className={labelClasses}>Cidade *</label>
                <input type="text" name="cidade" value={formData.cidade} onChange={handleChange} required className={inputClasses} placeholder="Sua cidade" />
              </div>
              {isBrasil(formData.pais) && (
                <div>
                  <label className={labelClasses}>Estado/UF *</label>
                  <select name="estado" value={formData.estado} onChange={handleChange} required className={inputClasses}>
                    <option value="">Selecione</option>
                    {ESTADOS_BRASILEIROS.map(estado => (
                      <option key={estado} value={estado}>{estado}</option>
                    ))}
                  </select>
                </div>
              )}
              <div>
                <label className={labelClasses}>País *</label>
                <input type="text" name="pais" value={formData.pais} onChange={handleChange} required className={inputClasses} />
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className={labelClasses}>Toma café especial? *</label>
                <select name="toma_cafe_especial" value={formData.toma_cafe_especial} onChange={handleChange} required className={inputClasses}>
                  <option value="Não">Não</option>
                  <option value="Sim">Sim</option>
                </select>
              </div>
              {formData.toma_cafe_especial === 'Sim' && (
                <div>
                  <label className={labelClasses}>Quantas xícaras/dia?</label>
                  <input type="text" name="quantas_xicaras" value={formData.quantas_xicaras} onChange={handleChange} className={inputClasses} placeholder="Ex: 3" />
                </div>
              )}
            </div>

            {/* Consentimento LGPD */}
            <div className="pt-2">
              <label className="flex items-start gap-4 cursor-pointer group" id="lgpd-consent">
                <div className="mt-1 flex-shrink-0">
                  <input type="checkbox" name="lgpd" checked={formData.lgpd} onChange={handleChange} required
                    className="w-5 h-5 accent-secondary rounded border-primary/30" />
                </div>
                <span className="text-sm text-contrast/70 leading-relaxed group-hover:text-contrast transition-colors">
                  <strong>Aceite LGPD *</strong> — Autorizo o uso dos meus dados para fins de cadastro, organização e comunicação sobre o Vila Café Internacional 2026. Estou ciente de que meus dados estão protegidos conforme a <strong>Lei Geral de Proteção de Dados (LGPD)</strong>.
                </span>
              </label>
            </div>

            {submitError && (
              <div className="rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm font-semibold text-red-700">
                {submitError}
              </div>
            )}

            <button type="submit" disabled={isSubmitting}
              className="w-full py-5 rounded-2xl bg-secondary text-white text-lg font-sans font-semibold tracking-wide hover:bg-secondary/90 active:scale-[0.98] transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl flex items-center justify-center gap-3">
              <span>{isSubmitting ? 'Enviando...' : 'Confirmar Cadastro'}</span>
              {!isSubmitting && <ChevronRight className="w-5 h-5" />}
            </button>
            <p className="text-center text-sm text-contrast/50 flex items-center justify-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-secondary" />
              Após o envio, sua credencial será impressa pela organização.
            </p>
          </form>
        </section>

        <footer className="py-8 text-center">
          <p className="text-contrast/40 text-sm font-sans">© 2026 Vila Café Internacional. Todos os direitos reservados.</p>
        </footer>
      </div>
    </div>
  );
}
