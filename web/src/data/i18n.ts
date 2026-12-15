export type Locale = 'en' | 'ca';

export interface LocalizedText {
  en: string;
  ca: string;
}

export type PageSlug = '/' | '/datasets/' | '/benchmarks/' | '/fonts/';

export const LINKS = {
  githubProject: 'https://github.com/hugprat/julivert',
  githubProfile: 'https://github.com/hugprat',
  hfOrg: 'https://huggingface.co/Cyberdinu',
  hfModel: 'https://huggingface.co/Cyberdinu/julivert-35b-a3b',
  hfCurated: 'https://huggingface.co/datasets/Cyberdinu/julivert-curated-ca',
  hfEval: 'https://huggingface.co/datasets/Cyberdinu/julivert-eval-ca',
} as const;

export function t(text: LocalizedText, lang: Locale): string {
  return text[lang];
}

export function fmtInt(n: number, lang: Locale): string {
  return new Intl.NumberFormat(lang === 'ca' ? 'ca-ES' : 'en-US').format(n);
}

export function fmtDec(n: number, decimals: number, lang: Locale): string {
  return new Intl.NumberFormat(lang === 'ca' ? 'ca-ES' : 'en-US', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(n);
}

export function localizePath(slug: PageSlug, lang: Locale): string {
  if (lang === 'en') return slug;
  return slug === '/' ? '/ca/' : `/ca${slug}`;
}

export function normalizeBaseSlug(pathname: string): PageSlug {
  let clean = pathname.split('?')[0].split('#')[0];
  if (clean === '/ca' || clean === '/ca/') return '/';
  if (clean.startsWith('/ca/')) {
    clean = clean.slice(3);
  }
  if (!clean.startsWith('/')) clean = `/${clean}`;
  if (!clean.endsWith('/') && !clean.endsWith('.html')) clean = `${clean}/`;

  if (clean === '/datasets/') return '/datasets/';
  if (clean === '/benchmarks/') return '/benchmarks/';
  if (clean === '/fonts/') return '/fonts/';
  return '/';
}

export function switchLocalePath(pathname: string, targetLang: Locale): string {
  if (pathname.includes('404')) {
    return localizePath('/', targetLang);
  }
  return localizePath(normalizeBaseSlug(pathname), targetLang);
}

export const layoutCopy = {
  brandSub: {
    en: '· Open Catalan LLMs',
    ca: '· Models oberts en català',
  },
  navLabel: {
    en: 'Main navigation',
    ca: 'Navegació principal',
  },
  langSwitcherLabel: {
    en: 'Language selection',
    ca: 'Selecció d’idioma',
  },
  nav: {
    home: { en: 'Home', ca: 'Inici' },
    datasets: { en: 'Datasets', ca: 'Datasets' },
    benchmarks: { en: 'Benchmarks', ca: 'Benchmarks' },
    fonts: { en: 'Sources & Credits', ca: 'Fonts i crèdits' },
  },
  footerLeft: {
    en: 'Julivert — Open Catalan language models (Apache 2.0)',
    ca: 'Julivert — Models de llenguatge oberts en català (Apache 2.0)',
  },
  footerVersion: {
    en: 'Release v1 (text)',
    ca: 'Versió v1 (text)',
  },
  footerToolsLabel: {
    en: 'Local AI Tools (@hugprat)',
    ca: 'Eines IA locals (@hugprat)',
  },
  notFound: {
    title: { en: 'Page not found · Julivert', ca: 'Pàgina no trobada · Julivert' },
    description: {
      en: 'The requested page could not be found on Julivert.',
      ca: 'No hem trobat la pàgina sol·licitada a Julivert.',
    },
    heading: { en: 'Page not found', ca: 'Pàgina no trobada' },
    lead: {
      en: 'This address does not exist or has moved.',
      ca: 'Aquesta adreça no existeix o s’ha mogut.',
    },
    backHome: { en: 'Back to Home (EN)', ca: 'Tornar a l’inici' },
    catalanVersion: { en: 'Catalan version (/ca/)', ca: 'Versió en català (/ca/)' },
    sourcesBtn: { en: 'Sources & Credits', ca: 'Fonts i crèdits' },
  },
} as const;
