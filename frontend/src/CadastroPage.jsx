import { useState, useEffect, useRef } from 'react';
import { CheckCircle2, ChevronRight } from 'lucide-react';
import CountryCombobox from './components/CountryCombobox';
import { isValidCountry } from './constants/countries';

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

const COPY = {
  pt: {
    languageLabel: 'Idioma',
    open: 'Cadastros Abertos',
    title: 'Cadastro Vila Café Internacional 2026',
    subtitle: 'Espaço dos Saberes e Espaço dos Sabores',
    date: '16 e 17 de maio de 2026 • Patos de Minas, MG',
    location: 'Praça Dom Eduardo',
    programTitle: 'Programação',
    saturday: 'Sábado, 16 de maio',
    saturdayTime: '9h00 às 18h00',
    saturdayLink: 'Ver sábado',
    sunday: 'Domingo, 17 de maio',
    sundayTime: '9h00 às 13h00',
    sundayLink: 'Ver domingo',
    formTitle: 'Dados do Participante',
    formSubtitle: 'Preencha seus dados para garantir sua presença no evento.',
    name: 'Nome Completo',
    namePlaceholder: 'Seu nome completo',
    institution: 'Instituição ou Empresa',
    institutionPlaceholder: 'Onde você trabalha ou estuda',
    acronym: 'Sigla da instituição / empresa',
    acronymPlaceholder: 'Ex.: UFU, USP, IFTM',
    email: 'E-mail',
    cpf: 'CPF',
    cpfPlaceholder: 'Opcional para participantes estrangeiros',
    gender: 'Gênero',
    select: 'Selecione',
    male: 'Masculino',
    female: 'Feminino',
    other: 'Outro',
    preferNot: 'Prefiro não dizer',
    city: 'Cidade',
    cityPlaceholder: 'Sua cidade',
    state: 'Estado/UF',
    country: 'País',
    countryPlaceholder: 'Digite para buscar e selecione da lista',
    noCountryResults: 'Nenhum país encontrado',
    coffee: 'Toma café especial?',
    no: 'Não',
    yes: 'Sim',
    cups: 'Quantas xícaras/dia?',
    cupsPlaceholder: 'Ex: 3',
    lgpdTitle: 'Aceite LGPD',
    lgpdText: 'Autorizo o uso dos meus dados para fins de cadastro, organização e comunicação sobre o Vila Café Internacional 2026. Estou ciente de que meus dados estão protegidos conforme a Lei Geral de Proteção de Dados (LGPD).',
    submit: 'Confirmar Cadastro',
    submitting: 'Enviando...',
    afterSubmit: 'Após o envio, sua credencial será impressa pela organização.',
    successTitle: 'Cadastro Concluído!',
    successText: 'Seus dados foram enviados com sucesso. Sua credencial será impressa pela organização do evento.',
    footer: '© 2026 Vila Café Internacional. Todos os direitos reservados.',
    missing: (field) => `Informe ${field} para continuar.`,
    requiredCheck: 'Você precisa autorizar o uso dos dados para continuar.',
    validCountry: 'Selecione um país válido da lista.',
    validState: 'Selecione um estado brasileiro válido para continuar.',
    duplicateEmail: 'Este e-mail já está cadastrado.',
    validEmail: 'Informe um e-mail válido.',
    requiredReview: 'Verifique os campos obrigatórios e tente novamente.',
    genericError: 'Não foi possível concluir o cadastro agora. Tente novamente em instantes.',
  },
  en: {
    languageLabel: 'Language',
    open: 'Registration Open',
    title: 'Vila Café International 2026 Registration',
    subtitle: 'Knowledge Space and Flavor Space',
    date: 'May 16-17, 2026 • Patos de Minas, Brazil',
    location: 'Praça Dom Eduardo',
    programTitle: 'Schedule',
    saturday: 'Saturday, May 16',
    saturdayTime: '9:00 AM to 6:00 PM',
    saturdayLink: 'View Saturday',
    sunday: 'Sunday, May 17',
    sundayTime: '9:00 AM to 1:00 PM',
    sundayLink: 'View Sunday',
    formTitle: 'Participant Information',
    formSubtitle: 'Fill in your information to confirm your attendance.',
    name: 'Full Name',
    namePlaceholder: 'Your full name',
    institution: 'Institution or Company',
    institutionPlaceholder: 'Where you work or study',
    acronym: 'Institution / company acronym',
    acronymPlaceholder: 'E.g.: UFU, USP, IFTM',
    email: 'Email',
    cpf: 'CPF',
    cpfPlaceholder: 'Optional for international participants',
    gender: 'Gender',
    select: 'Select',
    male: 'Male',
    female: 'Female',
    other: 'Other',
    preferNot: 'Prefer not to say',
    city: 'City',
    cityPlaceholder: 'Your city',
    state: 'State',
    country: 'Country',
    countryPlaceholder: 'Type to search and select from the list',
    noCountryResults: 'No countries found',
    coffee: 'Do you drink specialty coffee?',
    no: 'No',
    yes: 'Yes',
    cups: 'How many cups/day?',
    cupsPlaceholder: 'Ex: 3',
    lgpdTitle: 'Data consent',
    lgpdText: 'I authorize the use of my data for registration, organization and communication about Vila Café International 2026. I understand my data is protected under Brazilian data protection law (LGPD).',
    submit: 'Confirm Registration',
    submitting: 'Sending...',
    afterSubmit: 'After submission, your credential will be printed by the event staff.',
    successTitle: 'Registration Complete!',
    successText: 'Your information was sent successfully. Your credential will be printed by the event staff.',
    footer: '© 2026 Vila Café International. All rights reserved.',
    missing: (field) => `Please provide ${field}.`,
    requiredCheck: 'You must authorize data use to continue.',
    validCountry: 'Select a valid country from the list.',
    validState: 'Select a valid Brazilian state to continue.',
    duplicateEmail: 'This email is already registered.',
    validEmail: 'Enter a valid email address.',
    requiredReview: 'Review the required fields and try again.',
    genericError: 'Registration could not be completed now. Try again shortly.',
  },
};

export default function CadastroPage() {
  const [formData, setFormData] = useState({
    nome: '', instituicao: '', sigla: '', email: '', cpf: '', genero: '',
    cidade: '', estado: '', pais: 'Brasil',
    toma_cafe_especial: 'Não', quantas_xicaras: '',
    lgpd: false,
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitSuccess, setSubmitSuccess] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const [language, setLanguage] = useState('pt');
  const heroRef = useRef(null);
  const t = COPY[language];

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
      ['nome', t.name],
      ['instituicao', t.institution],
      ['email', t.email],
      ['genero', t.gender],
      ['cidade', t.city],
      ['pais', t.country],
      ['toma_cafe_especial', t.coffee],
    ];
    const missingField = requiredFields.find(([field]) => !String(formData[field] || '').trim());
    if (missingField) {
      setSubmitError(t.missing(missingField[1]));
      return;
    }
    if (!isValidCountry(formData.pais)) {
      setSubmitError(t.validCountry);
      return;
    }
    if (isBrasil(formData.pais) && !ESTADOS_BRASILEIROS.includes(formData.estado)) {
      setSubmitError(t.validState);
      return;
    }
    if (!formData.lgpd) {
      setSubmitError(t.requiredCheck);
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
          setSubmitError(t.duplicateEmail);
        } else if (response.status === 400 && typeof detail === 'string' && detail.toLowerCase().includes('autorizar')) {
          setSubmitError(t.requiredCheck);
        } else if (response.status === 422) {
          const invalidEmail = Array.isArray(detail) && detail.some(item => item.loc?.includes('email'));
          setSubmitError(invalidEmail ? t.validEmail : t.requiredReview);
        } else {
          setSubmitError(t.genericError);
        }
      }
    } catch (error) {
      console.error('Erro:', error);
      setSubmitError(t.genericError);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (submitSuccess) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 text-center font-sans">
        <CheckCircle2 className="w-24 h-24 text-secondary mb-6" />
        <h1 className="text-4xl font-serif text-primary font-bold mb-4">{t.successTitle}</h1>
        <p className="text-lg text-contrast/80 max-w-md">
          {t.successText}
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
        <div className="fixed right-4 top-4 z-50 md:right-8 md:top-6">
          <label className="flex items-center gap-3 rounded-full bg-white/90 px-4 py-2 text-sm font-semibold text-primary shadow-lg backdrop-blur-md border border-white/60">
            <span>{t.languageLabel}</span>
            <select value={language} onChange={e => setLanguage(e.target.value)} className="rounded-full bg-primary px-3 py-1 text-white focus:outline-none">
              <option value="pt">PT-BR</option>
              <option value="en">English</option>
            </select>
          </label>
        </div>

        <header className="w-full py-12 px-6 lg:px-12 flex justify-center">
          <img src="/logo.png" alt="Vila Café Logo" className="w-48 object-contain drop-shadow-2xl" />
        </header>

        <section ref={heroRef} className="px-6 lg:px-12 pt-12 pb-24 max-w-7xl mx-auto w-full">
          <div className="max-w-3xl">
            <div className="stagger-item inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/10 backdrop-blur-md border border-white/20 mb-8">
              <span className="w-2 h-2 rounded-full bg-secondary animate-pulse"></span>
              <span className="text-white/90 text-xs font-sans tracking-widest uppercase font-semibold">{t.open}</span>
            </div>
            <h1 className="stagger-item text-4xl md:text-6xl lg:text-7xl font-serif text-white font-bold leading-tight mb-4">
              {t.title}
            </h1>
            <p className="stagger-item text-2xl md:text-3xl text-white/85 font-serif font-semibold max-w-3xl leading-snug mb-5">
              {t.subtitle}
            </p>
            <p className="stagger-item text-lg md:text-xl text-white/75 font-sans max-w-2xl leading-relaxed">
              {t.date}
            </p>
            <div className="stagger-item mt-3 space-y-1 text-base md:text-lg text-white/70 font-sans leading-relaxed">
              <p>{t.location}</p>
            </div>
            <div className="stagger-item mt-6 max-w-2xl font-sans">
              <p className="mb-3 text-xs font-semibold uppercase tracking-[0.18em] text-white/65">{t.programTitle}</p>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <div className="rounded-2xl border border-white/18 bg-white/10 p-4 text-white/80 backdrop-blur-md">
                  <p className="text-sm font-bold text-white">{t.saturday}</p>
                  <p className="mt-1 text-sm text-white/70">{t.saturdayTime}</p>
                  <a
                    href="https://vilacafe.dasementeaxicara.cafe/internacional/programacao.html#sabado"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-3 inline-flex rounded-full border border-white/25 px-3 py-1 text-xs font-semibold text-white/90 transition-colors hover:bg-white/15"
                  >
                    {t.saturdayLink}
                  </a>
                </div>
                <div className="rounded-2xl border border-white/18 bg-white/10 p-4 text-white/80 backdrop-blur-md">
                  <p className="text-sm font-bold text-white">{t.sunday}</p>
                  <p className="mt-1 text-sm text-white/70">{t.sundayTime}</p>
                  <a
                    href="https://vilacafe.dasementeaxicara.cafe/internacional/programacao.html#domingo"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-3 inline-flex rounded-full border border-white/25 px-3 py-1 text-xs font-semibold text-white/90 transition-colors hover:bg-white/15"
                  >
                    {t.sundayLink}
                  </a>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="px-6 lg:px-12 pb-24 max-w-3xl mx-auto w-full">
          <form onSubmit={handleSubmit} className="space-y-6 bg-background/90 backdrop-blur-xl p-8 md:p-12 rounded-3xl border border-primary/10 shadow-2xl">
            <h2 className="text-3xl font-serif text-primary font-bold mb-2">{t.formTitle}</h2>
            <p className="text-contrast/60 font-sans mb-8">{t.formSubtitle}</p>
            
            <div>
              <label className={labelClasses}>{t.name} *</label>
              <input type="text" name="nome" value={formData.nome} onChange={handleChange} required className={inputClasses} placeholder={t.namePlaceholder} />
            </div>
            <div>
              <label className={labelClasses}>{t.institution} *</label>
              <input type="text" name="instituicao" value={formData.instituicao} onChange={handleChange} required className={inputClasses} placeholder={t.institutionPlaceholder} />
            </div>
            <div>
              <label className={labelClasses}>{t.acronym}</label>
              <input type="text" name="sigla" value={formData.sigla} onChange={handleChange} className={inputClasses} placeholder={t.acronymPlaceholder} />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className={labelClasses}>{t.email} *</label>
                <input type="email" name="email" value={formData.email} onChange={handleChange} required className={inputClasses} placeholder="seu@email.com" />
              </div>
              <div>
                <label className={labelClasses}>{t.cpf}</label>
                <input type="text" name="cpf" value={formData.cpf} onChange={handleChange} className={inputClasses} placeholder={t.cpfPlaceholder} />
              </div>
            </div>
            <div>
              <label className={labelClasses}>{t.gender} *</label>
              <select name="genero" value={formData.genero} onChange={handleChange} required className={inputClasses}>
                <option value="">{t.select}</option>
                <option value="Masculino">{t.male}</option>
                <option value="Feminino">{t.female}</option>
                <option value="Outro">{t.other}</option>
                <option value="Prefiro não dizer">{t.preferNot}</option>
              </select>
            </div>
            <div className={`grid grid-cols-1 ${isBrasil(formData.pais) ? 'md:grid-cols-3' : 'md:grid-cols-2'} gap-6`}>
              <div>
                <label className={labelClasses}>{t.city} *</label>
                <input type="text" name="cidade" value={formData.cidade} onChange={handleChange} required className={inputClasses} placeholder={t.cityPlaceholder} />
              </div>
              {isBrasil(formData.pais) && (
                <div>
                  <label className={labelClasses}>{t.state} *</label>
                  <select name="estado" value={formData.estado} onChange={handleChange} required className={inputClasses}>
                    <option value="">{t.select}</option>
                    {ESTADOS_BRASILEIROS.map(estado => (
                      <option key={estado} value={estado}>{estado}</option>
                    ))}
                  </select>
                </div>
              )}
              <div>
                <label className={labelClasses}>{t.country} *</label>
                <CountryCombobox
                  value={formData.pais}
                  onChange={pais => setFormData(prev => ({
                    ...prev,
                    pais,
                    ...(!isBrasil(pais) ? { estado: '' } : {}),
                  }))}
                  language={language}
                  placeholder={t.countryPlaceholder}
                  className={inputClasses}
                  emptyMessage={t.noCountryResults}
                />
              </div>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className={labelClasses}>{t.coffee} *</label>
                <select name="toma_cafe_especial" value={formData.toma_cafe_especial} onChange={handleChange} required className={inputClasses}>
                  <option value="Não">{t.no}</option>
                  <option value="Sim">{t.yes}</option>
                </select>
              </div>
              {formData.toma_cafe_especial === 'Sim' && (
                <div>
                  <label className={labelClasses}>{t.cups}</label>
                  <input type="text" name="quantas_xicaras" value={formData.quantas_xicaras} onChange={handleChange} className={inputClasses} placeholder={t.cupsPlaceholder} />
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
                  <strong>{t.lgpdTitle} *</strong> — {t.lgpdText}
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
              <span>{isSubmitting ? t.submitting : t.submit}</span>
              {!isSubmitting && <ChevronRight className="w-5 h-5" />}
            </button>
            <p className="text-center text-sm text-contrast/50 flex items-center justify-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-secondary" />
              {t.afterSubmit}
            </p>
          </form>
        </section>

        <footer className="py-8 text-center">
          <p className="text-contrast/40 text-sm font-sans">{t.footer}</p>
        </footer>
      </div>
    </div>
  );
}
