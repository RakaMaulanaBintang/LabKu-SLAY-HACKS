// LabKu frontend: vanilla JS single-page app (hash routes). Design: Ringkasan / Parameter Lab / Tanya Dokter.
import { icon } from './icons.js';

/* ---------------------------------------------------------------- helpers */
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = (v) => (v == null || Number.isNaN(v) ? '?' : String(Math.round(Number(v) * 100) / 100));
const MAX_BYTES = 10 * 1024 * 1024;
const OK_EXT = ['pdf', 'png', 'jpg', 'jpeg', 'webp'];

const S = {
  cfg: null, t: {}, lang: 'id', style: 'standard', big: false, page: 'ringkasan',
  reports: [], analysis: null, chat: [], done: {}, filter: 'all', busy: null,
  trendKey: null, menuOpen: false, langOpen: false, styleOpen: false, draft: '', chatBusy: false,
};
let token = 0;

const t = (k, v = {}) => {
  let s = S.t[k] ?? k;
  for (const [a, b] of Object.entries(v)) s = s.replaceAll(`{${a}}`, b);
  return s;
};

function save() {
  try { sessionStorage.setItem('labku', JSON.stringify({ lang: S.lang, style: S.style, big: S.big, reports: S.reports, chat: S.chat, done: S.done })); } catch (_) { /* storage may be blocked */ }
}
function restore() {
  try { Object.assign(S, JSON.parse(sessionStorage.getItem('labku') || '{}')); } catch (_) { /* ignore */ }
}

async function api(path, opts) {
  const r = await fetch(path, opts);
  if (!r.ok) {
    let code = '';
    try { code = (await r.json()).detail; } catch (_) { /* no body */ }
    throw Object.assign(new Error(String(code || r.statusText)), { status: r.status, code });
  }
  return r.json();
}
const post = (body) => ({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

let toastTimer;
function toast(msg) {
  const el = $('#toast');
  el.textContent = msg; el.classList.remove('hidden');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.add('hidden'), 3800);
}
function errMsg(e) {
  return ({ no_key: t('err_nokey'), bad_type: t('err_type'), too_large: t('err_big') })[e.code] || t('err_generic');
}

/* ---------------------------------------------------------------- derived data */
const results = () => S.analysis?.results || [];
const explOf = (name) => S.analysis?.explanation.parameters.find((p) => p.name === name) || {};
const questions = () => S.analysis?.explanation.questions_for_doctor || [];
const latestIdx = () => S.reports.reduce((best, r, i) => ((r.report_date || '') >= (S.reports[best].report_date || '') ? i : best), 0);
const isAbn = (r) => r.status === 'attention' || r.status === 'urgent';
const groupOf = (r) => (r.status === 'normal' ? 'normal' : 'attention');
const valueText = (r) => (r.value == null ? '?' : `${num(r.value)}${r.unit ? ' ' + r.unit : ''}`);
const confPct = (r) => Math.round((r.confidence ?? 1) * 100);
const dirWord = (r) => (r.direction === 'low' ? t('dir_low') : t('dir_high'));

function rangeText(r) {
  const u = r.unit ? ' ' + r.unit : '';
  const lo = r.ref_low, hi = r.ref_high;
  if (lo != null && hi != null) return `${num(lo)}–${num(hi)}${u}`;
  if (hi != null) return `< ${num(hi)}${u}`;
  if (lo != null) return `> ${num(lo)}${u}`;
  return '–';
}

/* ---------------------------------------------------------------- shared UI pieces */
function badge(r) {
  const base = 'inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full font-label text-label-sm';
  if (r.status === 'urgent') return `<span class="${base} bg-light-primary text-light-on-primary">${icon('circle-alert', 14)}<span>${esc(t('urgent'))}</span></span>`;
  if (r.status === 'attention') return `<span class="${base} bg-light-surface-container-highest text-light-on-surface">${icon('clock', 14)}<span>${esc(t('attention'))}</span></span>`;
  if (r.status === 'unknown') return `<span class="${base} border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant">${icon('circle-help', 14)}<span>${esc(t('unknown'))}</span></span>`;
  return `<span class="${base} border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant"><span class="w-1.5 h-1.5 rounded-full bg-light-primary"></span><span>${esc(t('normal'))}</span></span>`;
}
const btnDark = 'inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg transition-colors duration-state-change hover:bg-light-primary-container';
const btnLight = 'inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2 rounded bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant font-label text-label-lg transition-colors duration-state-change hover:bg-light-surface-container-low';
const card = 'bg-light-surface-container-lowest border border-light-outline-variant rounded-md';

function emptyCard() {
  return `<div class="${card} p-gutter-xl flex flex-col items-center text-center gap-gutter-md fade-in">
    <div class="w-11 h-11 rounded-md bg-light-surface-container-low border border-light-outline-variant flex items-center justify-center">${icon('file-up', 22)}</div>
    <p class="font-body text-body-md text-light-on-surface-variant max-w-prose">${esc(t('empty'))}</p>
    ${S.page !== 'ringkasan' ? `<a href="#/ringkasan" class="${btnDark}">${esc(t('empty_cta'))}</a>` : ''}</div>`;
}
const skeleton = () => `<div class="flex flex-col gap-gutter-md">${'<div class="skeleton h-28"></div>'.repeat(3)}</div>`;

function metaLine() {
  const a = S.analysis;
  if (!a) return t('no_report');
  const src = t({ pdf: 'src_pdf', photo: 'src_photo' }[a.report.source] || 'src_sample');
  return [a.report.report_date, a.report.lab_name, t('meta_extracted', { n: a.stats.total, src })].filter(Boolean).join(' · ');
}

/* ---------------------------------------------------------------- sidebar */
function combo(id, labelKey, ic, current, options, open) {
  return `<div class="flex flex-col gap-gutter-xs relative">
    <span class="font-label text-label-sm text-light-on-surface-variant">${esc(t(labelKey))}</span>
    <button id="${id}-btn" data-act="toggle-${id}" type="button" aria-haspopup="listbox" aria-expanded="${open}" class="w-full flex items-center justify-between gap-gutter-sm px-3 py-2.5 rounded border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface font-label text-label-sm hover:bg-light-surface-container-low transition-colors duration-state-change">
      <span class="flex items-center gap-gutter-sm">${icon(ic, 18, 'text-light-on-surface-variant')}<span>${esc(current)}</span></span>
      ${icon('chevron-down', 18, 'text-light-on-surface-variant transition-transform duration-state-change ' + (open ? 'rotate-180' : ''))}
    </button>
    <ul role="listbox" class="${open ? 'flex' : 'hidden'} flex-col absolute left-0 right-0 top-full mt-1 z-20 p-1 rounded-md border border-light-outline-variant bg-light-surface-container-lowest shadow-sm max-h-64 overflow-y-auto">
      ${options.map((o) => `<li role="option" aria-selected="${o.on}"><button type="button" data-act="${o.act}" data-v="${esc(o.v)}" class="w-full flex items-center justify-between px-3 py-2 rounded font-label text-label-sm text-left transition-colors duration-state-change ${o.on ? 'bg-light-primary text-light-on-primary' : 'text-light-on-surface hover:bg-light-surface-container-low'}"><span>${esc(o.label)}</span>${o.on ? icon('check', 16) : ''}</button></li>`).join('')}
    </ul></div>`;
}

function navItem(href, ic, label, active, badgeHtml = '') {
  return `<a href="${href}" ${active ? 'aria-current="page"' : ''} class="flex items-center justify-between gap-gutter-sm px-3 py-2.5 rounded font-label text-label-lg transition-colors duration-state-change ${active ? 'bg-light-primary text-light-on-primary' : 'text-light-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface'}">
    <span class="flex items-center gap-gutter-sm">${icon(ic, 18)}<span>${esc(label)}</span></span>${badgeHtml}</a>`;
}

function renderSidebar() {
  const langs = S.cfg.languages;
  const curLang = langs.find((l) => l.code === S.lang)?.native || S.lang;
  const styles = [['standard', t('st_standard')], ['simple', t('st_simple')], ['family', t('st_family')]];
  const nq = questions().length;
  const qBadge = nq ? `<span class="inline-flex items-center justify-center min-w-6 h-6 px-1.5 rounded-full font-mono text-mono-sm tabular ${S.page === 'tanya' ? 'bg-light-on-primary text-light-primary' : 'bg-light-surface-container-highest text-light-on-surface'}">${nq}</span>` : '';
  $('#sidebar').className = `${S.menuOpen ? 'flex' : 'hidden'} lg:flex lg:w-[264px] shrink-0 lg:sticky lg:top-0 lg:h-screen lg:overflow-y-auto bg-light-surface-container-lowest border-r border-light-outline-variant flex-col justify-between p-gutter-lg`;
  $('#sidebar').innerHTML = `
    <div class="flex flex-col gap-gutter-lg">
      <a href="#/ringkasan" class="flex items-center gap-gutter-sm">
        <div class="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center shrink-0">${icon('flask-conical', 20)}</div>
        <div class="flex flex-col"><span class="font-headline text-headline-md text-light-on-surface leading-tight">LabKu</span><span class="font-body text-body-sm text-light-on-surface-variant">${esc(t('brand_sub'))}</span></div>
      </a>
      <label class="w-full inline-flex items-center justify-center gap-gutter-sm px-gutter-md py-2.5 rounded bg-light-primary text-light-on-primary font-label text-label-lg cursor-pointer transition-colors duration-state-change hover:bg-light-primary-container">
        ${icon('file-up', 18)}<span>${esc(t('btn_upload'))}</span>
        <input type="file" data-file accept=".pdf,.png,.jpg,.jpeg,.webp,image/*" multiple class="hidden">
      </label>
      ${combo('lang', 'lang_label', 'languages', curLang, langs.map((l) => ({ act: 'set-lang', v: l.code, label: l.native, on: l.code === S.lang })), S.langOpen)}
      ${combo('style', 'style_label', 'sliders', styles.find((s) => s[0] === S.style)[1], styles.map((s) => ({ act: 'set-style', v: s[0], label: s[1], on: s[0] === S.style })), S.styleOpen)}
      <nav class="flex flex-col gap-gutter-xs" aria-label="Navigasi">
        ${navItem('#/ringkasan', 'layout-dashboard', t('nav_summary'), S.page === 'ringkasan')}
        ${navItem('#/parameter', 'list', t('nav_params'), S.page === 'parameter')}
        ${navItem('#/tanya', 'message-square', t('nav_ask'), S.page === 'tanya', qBadge)}
      </nav>
    </div>
    <div class="flex flex-col gap-gutter-md pt-gutter-lg border-t border-light-outline-variant mt-gutter-lg">
      <label class="flex items-center justify-between gap-gutter-sm p-3 rounded-md border border-light-outline-variant bg-light-surface-container-lowest cursor-pointer hover:bg-light-surface-container-low">
        <div class="flex flex-col"><span class="font-label text-label-lg text-light-on-surface">${esc(t('family_title'))}</span><span class="font-body text-body-sm text-light-on-surface-variant">${esc(t('family_sub'))}</span></div>
        <span class="relative inline-flex w-11 h-6 shrink-0">
          <input type="checkbox" data-act="toggle-big" class="peer sr-only" ${S.big ? 'checked' : ''}>
          <span class="absolute inset-0 rounded-full bg-light-surface-container-highest peer-checked:bg-light-primary transition-colors duration-state-change"></span>
          <span class="absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white shadow transition-transform duration-state-change peer-checked:translate-x-5 rtl:left-auto rtl:right-0.5 rtl:peer-checked:-translate-x-5"></span>
        </span>
      </label>
      <div class="p-3 rounded-md border border-light-outline-variant bg-light-surface-container">
        <div class="flex items-center gap-1.5 mb-1">${icon('shield-check', 16)}<span class="font-label text-label-sm text-light-on-surface">${esc(t('nd_title'))}</span></div>
        <p class="font-body text-body-sm text-light-on-surface-variant">${esc(t('nd_body'))}</p>
      </div>
    </div>`;
}

/* ---------------------------------------------------------------- page: Ringkasan */
function paramCard(r) {
  const ex = explOf(r.name);
  const verify = r.needs_verification;
  return `<article class="param-card ${card.replace('border-light-outline-variant', r.status === 'urgent' ? 'border-light-primary' : 'border-light-outline-variant')} p-gutter-lg flex flex-col gap-gutter-sm fade-in">
    <header class="flex items-start justify-between gap-gutter-md flex-wrap">
      <div class="flex flex-col gap-1">
        <div class="flex items-center gap-gutter-sm flex-wrap"><h3 class="font-title text-title-md text-light-on-surface">${esc(r.name)}</h3>${badge(r)}</div>
        <p class="font-mono text-mono-sm text-light-on-surface-variant tabular">${esc(t('range_label'))}: ${esc(rangeText(r))}${r.range_source === 'default' ? ' (' + esc(t('generic_range')) + ')' : ''} · ${esc(t('ai_conf'))}: ${confPct(r)}%${verify ? ' (' + esc(t('check_again')) + ')' : ''}</p>
      </div>
      <div class="text-right"><span class="font-mono text-headline-md text-light-on-surface tabular">${esc(valueText(r))}</span></div>
    </header>
    <p class="reading font-body text-body-md text-light-on-surface-variant text-pretty max-w-prose">${esc(ex.explanation)}</p>
    ${verify ? `<div class="flex items-center justify-between gap-gutter-sm pt-gutter-sm border-t border-light-outline-variant"><span class="font-body text-body-sm text-light-on-surface-variant">${esc(t('verify_note'))}</span><a href="#/parameter/verify" class="inline-flex items-center gap-1 font-label text-label-sm text-light-on-surface underline underline-offset-2 shrink-0">${icon('eye', 14)}${esc(t('verify_btn'))}</a></div>` : ''}
  </article>`;
}

function questionList(compact) {
  return questions().map((q, i) => `<button type="button" data-act="toggle-done" data-v="${i}" aria-pressed="${!!S.done[i]}" class="w-full text-left flex items-start gap-gutter-sm p-3 rounded ${compact ? 'bg-light-surface-container-low' : 'bg-light-surface-container-low border border-light-outline-variant'} hover:bg-light-surface-container transition-colors duration-state-change">
    <span class="mt-0.5 w-5 h-5 shrink-0 rounded-full border ${S.done[i] ? 'bg-light-primary border-light-primary text-light-on-primary' : 'border-light-outline bg-light-surface-container-lowest'} flex items-center justify-center">${S.done[i] ? icon('check', 12) : ''}</span>
    <span class="flex flex-col gap-0.5 min-w-0">${compact ? '' : `<span class="font-mono text-mono-sm text-light-on-surface-variant">${esc(q.topic || t('general'))}</span>`}<span class="reading-sm font-body text-body-sm ${S.done[i] ? 'line-through text-light-outline' : 'text-light-on-surface'}">${esc(q.question)}</span></span>
  </button>`).join('');
}

function pageSummary() {
  const a = S.analysis, rs = results();
  const cnt = { normal: 0, attention: 0, urgent: 0 };
  rs.forEach((r) => { if (cnt[r.status] != null) cnt[r.status]++; });
  const shown = rs.filter((r) => S.filter === 'all' || groupOf(r) === S.filter)
    .sort((x, y) => ({ urgent: 0, attention: 1, unknown: 2, normal: 3 }[x.status] - { urgent: 0, attention: 1, unknown: 2, normal: 3 }[y.status]));
  const nAtt = rs.filter((r) => groupOf(r) === 'attention').length;
  const tab = (key, label) => `<button type="button" data-act="filter" data-v="${key}" class="shrink-0 px-3.5 py-1.5 rounded-full font-label text-label-sm transition-colors duration-state-change ${S.filter === key ? 'bg-light-primary text-light-on-primary' : 'border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant hover:bg-light-surface-container'}">${esc(label)}</button>`;
  const tile = (label, n, sub, dark) => `<article class="${dark ? 'bg-light-primary text-light-on-primary rounded-md' : card} p-gutter-md flex flex-col justify-between gap-gutter-sm h-full"><span class="font-label text-label-sm ${dark ? 'text-light-on-primary-container' : 'text-light-on-surface-variant'}">${esc(label)}</span><div class="flex items-center justify-between gap-gutter-sm"><span class="font-headline text-display-lg-mobile lg:text-display-lg tabular">${n}</span><span class="${sub.mono ? 'font-mono text-mono-sm' : 'font-body text-body-sm'} ${dark ? 'text-light-on-primary-container' : 'text-light-on-surface-variant'} text-right">${esc(sub.text)}</span></div></article>`;
  const readPct = a ? Math.round((rs.filter((r) => r.value != null).length / Math.max(rs.length, 1)) * 100) : 0;
  const preset = (key, label, on) => `<button type="button" data-act="preset" data-v="${key}" class="px-3 py-1.5 rounded font-label text-label-sm transition-colors duration-state-change ${on ? 'bg-light-primary text-light-on-primary' : 'border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant hover:bg-light-surface-container-low'}">${esc(label)}</button>`;
  const presetOn = S.reports.length > 1 ? 'trend' : S.reports.length === 1 ? 'latest' : '';

  return `
  <header class="flex flex-col md:flex-row md:items-center md:justify-between gap-gutter-md pb-gutter-md border-b border-light-outline-variant">
    <div class="flex flex-col gap-1 min-w-0">
      <div class="flex items-center gap-gutter-sm flex-wrap"><h1 class="font-headline text-headline-lg text-light-on-surface text-balance">${esc(t('summary_title'))}</h1>
        ${a ? `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant font-label text-label-sm"><span class="w-1.5 h-1.5 rounded-full bg-light-primary"></span><span>${esc(t('chip_validated'))}</span></span>` : ''}</div>
      <p class="font-body text-body-md text-light-on-surface-variant">${esc(metaLine())}</p>
    </div>
    <div class="flex items-center gap-gutter-sm no-print"><button type="button" data-act="share" ${a ? '' : 'disabled'} class="${btnLight} disabled:opacity-40 disabled:cursor-not-allowed">${icon('share-2', 18)}<span>${esc(t('share'))}</span></button></div>
  </header>

  <section class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-md items-stretch no-print">
    <div id="dropzone" class="lg:col-span-7 ${card.replace('border ', 'border border-dashed ').replace('border-light-outline-variant', 'border-light-outline')} p-gutter-md flex flex-col sm:flex-row sm:items-center justify-between gap-gutter-md">
      <div class="flex items-center gap-gutter-md">
        <div class="w-11 h-11 rounded-md bg-light-surface-container-low border border-light-outline-variant flex items-center justify-center shrink-0">${icon('cloud-upload', 22)}</div>
        <div class="flex flex-col gap-0.5"><h2 class="font-title text-title-md text-light-on-surface">${esc(t('up_title'))}</h2><p class="font-body text-body-sm text-light-on-surface-variant">${esc(t('up_sub'))}</p></div>
      </div>
      <label class="shrink-0 inline-flex items-center justify-center gap-gutter-xs px-gutter-md py-2 rounded bg-light-primary text-light-on-primary font-label text-label-sm cursor-pointer hover:bg-light-primary-container transition-colors duration-state-change">${icon('paperclip', 16)}<span>${esc(t('up_pick'))}</span><input type="file" data-file accept=".pdf,.png,.jpg,.jpeg,.webp,image/*" multiple class="hidden"></label>
    </div>
    <div class="lg:col-span-5 ${card} p-gutter-md flex flex-col justify-between gap-gutter-sm">
      <div class="flex items-center justify-between gap-gutter-sm"><div class="flex items-center gap-1.5">${icon('flask-conical', 18)}<span class="font-title text-title-md text-light-on-surface">${esc(t('demo'))}</span></div><span class="px-2 py-0.5 rounded-full bg-light-surface-container-highest text-light-on-surface font-label text-label-sm">${esc(t('synthetic'))}</span></div>
      <div class="flex items-center gap-gutter-xs flex-wrap">${preset('latest', t('preset_latest'), presetOn === 'latest')}${preset('trend', t('preset_trend'), presetOn === 'trend')}</div>
    </div>
  </section>

  ${S.busy ? skeleton() : !a ? emptyCard() : `
  <section class="grid grid-cols-2 lg:grid-cols-4 gap-gutter-md items-stretch">
    ${tile(t('stat_total'), rs.length, { text: t('stat_read', { pct: readPct }), mono: true })}
    ${tile(t('normal'), cnt.normal, { text: t('stat_in_range') })}
    ${tile(t('attention'), cnt.attention, { text: t('stat_slightly') })}
    ${tile(t('urgent'), cnt.urgent, { text: t('stat_priority') }, true)}
  </section>
  <div class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">
    <section class="lg:col-span-8 flex flex-col gap-gutter-md">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-sm"><h2 class="font-headline text-headline-md text-light-on-surface">${esc(t('params_title'))}</h2>
        <div class="flex items-center gap-gutter-xs flex-wrap">${tab('all', `${t('f_all')} (${rs.length})`)}${tab('attention', `${t('f_attention')} (${nAtt})`)}${tab('normal', `${t('f_normal')} (${cnt.normal})`)}</div></div>
      <div class="flex flex-col gap-gutter-md">${shown.map(paramCard).join('')}</div>
    </section>
    <aside class="lg:col-span-4 lg:sticky lg:top-gutter-lg ${card} p-gutter-lg flex flex-col gap-gutter-md">
      <div><h2 class="font-headline text-headline-md text-light-on-surface">${esc(t('ask_title'))}</h2><p class="font-body text-body-sm text-light-on-surface-variant mt-1">${esc(t('ask_sub', { names: rs.filter(isAbn).slice(0, 3).map((r) => r.name).join(', ') || t('nav_params') }))}</p></div>
      <div class="flex flex-col gap-gutter-sm">${questionList(true)}</div>
      <button type="button" data-act="copy-q" class="${btnLight} w-full border-t-0 pt-0 !py-2.5">${icon('copy', 16)}<span>${esc(t('copy_all'))}</span></button>
    </aside>
  </div>`}`;
}

/* ---------------------------------------------------------------- page: Parameter Lab */
function barHtml(r) {
  if (!r.bar) return '';
  const segs = r.bar.segments;
  const label = (s) => {
    const name = t('z_' + s.kind);
    if (s.lo == null) return `${name} (< ${num(s.hi)})`;
    if (s.hi == null) return `${name} (≥ ${num(s.lo)})`;
    return `${name} (${num(s.lo)}–${num(s.hi)})`;
  };
  const align = ['text-left', 'text-center', 'text-right'];
  return `<div class="flex flex-col gap-gutter-xs" role="img" aria-label="${esc(label(segs[r.bar.active]))}">
    <div class="grid grid-cols-3 gap-2 font-mono text-mono-sm text-light-on-surface-variant">${segs.map((s, i) => `<span class="${align[i]} ${i === r.bar.active ? 'text-light-on-surface font-semibold' : ''}">${esc(label(s))}</span>`).join('')}</div>
    <div class="grid grid-cols-3 gap-1">${segs.map((_, i) => `<span class="h-2 rounded-full ${i === r.bar.active ? 'bg-light-primary' : 'bg-light-surface-container-high'}"></span>`).join('')}</div></div>`;
}

function detailCard(r) {
  const ex = explOf(r.name);
  const causesTitle = r.direction === 'high' ? t('causes_high') : r.direction === 'low' ? t('causes_low') : t('causes_gen');
  return `<article class="${card} p-gutter-lg flex flex-col gap-gutter-md fade-in">
    <header class="flex items-start justify-between gap-gutter-md flex-wrap"><div class="flex flex-col gap-1">
      <div class="flex items-center gap-gutter-sm flex-wrap"><h3 class="font-headline text-headline-md text-light-on-surface">${esc(r.name)}</h3>${badge(r)}</div>
      <p class="font-mono text-mono-sm text-light-on-surface-variant tabular">${esc(t('normal_range'))}: ${esc(rangeText(r))} · ${esc(t('ai_conf'))}: ${confPct(r)}%</p></div>
      <span class="font-mono text-headline-lg text-light-on-surface tabular">${esc(valueText(r))}</span></header>
    ${barHtml(r)}
    <div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg pt-gutter-md border-t border-light-outline-variant">
      <div class="flex flex-col gap-1"><h4 class="font-label text-label-lg text-light-on-surface">${esc(t('means'))}</h4><p class="reading font-body text-body-lg text-light-on-surface-variant">${esc(ex.explanation)}</p></div>
      <div class="flex flex-col gap-1"><h4 class="font-label text-label-lg text-light-on-surface">${esc(causesTitle)}</h4><p class="reading font-body text-body-lg text-light-on-surface-variant">${esc(ex.causes)}</p></div>
    </div></article>`;
}

function verifyCard(r, i) {
  return `<section id="verify-${i}" class="bg-light-surface-container-lowest border-2 border-light-primary rounded-md p-gutter-lg flex flex-col gap-gutter-md fade-in">
    <div class="flex items-start gap-gutter-sm">${icon('triangle-alert', 22, 'mt-0.5')}<div class="flex flex-col gap-0.5"><h3 class="font-title text-title-md text-light-on-surface">${esc(t('vf_title', { name: r.name, pct: confPct(r) }))}</h3><p class="font-body text-body-sm text-light-on-surface-variant">${esc(t('vf_body'))}</p></div></div>
    <div class="flex items-center gap-gutter-sm flex-wrap pt-gutter-md border-t border-light-outline-variant">
      <label class="font-label text-label-lg text-light-on-surface" for="vf-${i}">${esc(t('vf_label', { name: r.name, unit: r.unit || '' }))}</label>
      <input id="vf-${i}" data-vf="${i}" type="number" step="any" inputmode="decimal" value="${r.value ?? ''}" placeholder="${esc(t('vf_missing'))}" class="w-32 px-3 py-2 rounded border border-light-outline-variant bg-light-surface-container-low font-mono text-mono-md text-light-on-surface">
      <button type="button" data-act="confirm-vf" data-v="${i}" class="${btnDark}">${icon('check', 16)}<span>${esc(t('vf_confirm'))}</span></button></div></section>`;
}

function trendCard() {
  const tr = S.analysis?.trend || {};
  const keys = Object.keys(tr);
  if (!keys.length) return '';
  const key = keys.includes(S.trendKey) ? S.trendKey : keys[0];
  const pts = tr[key], vals = pts.map((p) => p[1]);
  const lo = Math.min(...vals), hi = Math.max(...vals), W = 280, H = 120, pad = 14, top = 26;
  const x = (i) => pad + (i * (W - 2 * pad)) / Math.max(pts.length - 1, 1);
  const y = (v) => H - pad - ((v - lo) / Math.max(hi - lo, 1e-9)) * (H - pad - top);
  const nameOf = (k) => results().find((r) => r.canonical === k)?.name || k;
  return `<section class="${card} p-gutter-lg flex flex-col gap-gutter-sm"><div class="flex items-center gap-2">${icon('scan-text', 18)}<h3 class="font-title text-title-md text-light-on-surface">${esc(t('trend'))}</h3></div>
    <div class="flex flex-wrap gap-gutter-xs">${keys.map((k) => `<button type="button" data-act="trend-key" data-v="${esc(k)}" class="px-2.5 py-1 rounded-full font-label text-label-sm ${k === key ? 'bg-light-primary text-light-on-primary' : 'border border-light-outline-variant text-light-on-surface-variant hover:bg-light-surface-container-low'}">${esc(nameOf(k))}</button>`).join('')}</div>
    <svg viewBox="0 0 ${W} ${H}" class="w-full" role="img" aria-label="${esc(nameOf(key))}">
      <polyline fill="none" stroke="#000" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" points="${pts.map((p, i) => `${x(i)},${y(p[1])}`).join(' ')}"/>
      ${pts.map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="4" fill="#000"/><text x="${x(i)}" y="${y(p[1]) - 9}" text-anchor="middle" font-size="10" font-family="Spline Sans Mono, monospace" fill="#444748">${num(p[1])}</text>`).join('')}</svg>
    <div class="flex justify-between font-mono text-mono-sm text-light-on-surface-variant"><span>${esc(pts[0][0])}</span><span>${esc(pts[pts.length - 1][0])}</span></div></section>`;
}

function pageParams() {
  const a = S.analysis;
  const head = `<a href="#/ringkasan" class="inline-flex items-center gap-1.5 font-label text-label-sm text-light-on-surface-variant hover:text-light-on-surface w-fit">${icon('arrow-left', 14)}${esc(t('back'))}</a>`;
  if (!a) return `<div class="flex flex-col gap-gutter-md">${head}${S.busy ? skeleton() : emptyCard()}</div>`;
  const rs = results(), st = a.stats, nv = st.needs_verification;
  const order = { urgent: 0, attention: 1, unknown: 2, normal: 3 };
  const step = (n, title, desc, ic, dark) => `<article class="${dark ? 'bg-light-primary text-light-on-primary rounded-md' : card} p-gutter-md flex flex-col gap-gutter-xs"><div class="flex items-center justify-between"><span class="font-mono text-mono-sm ${dark ? 'text-light-on-primary-container' : 'text-light-on-surface-variant'}">${esc(t('step', { n }))}</span>${icon(ic, 18)}</div><h3 class="font-title text-title-md">${esc(title)}</h3><p class="font-body text-body-sm ${dark ? 'text-light-on-primary-container' : 'text-light-on-surface-variant'}">${esc(desc)}</p></article>`;
  const langName = S.cfg.languages.find((l) => l.code === S.lang)?.native || S.lang;
  return `
  <div class="flex flex-col gap-gutter-sm">${head}
    <header class="flex flex-col md:flex-row md:items-start md:justify-between gap-gutter-md pb-gutter-md border-b border-light-outline-variant">
      <div class="flex flex-col gap-1"><h1 class="font-headline text-headline-lg text-light-on-surface text-balance">${esc(t('pl_title'))}</h1><p class="font-body text-body-md text-light-on-surface-variant">${esc(metaLine())} · ${esc(t('pl_sub'))}</p></div>
      <button type="button" data-act="doctor-summary" class="${btnLight} no-print shrink-0">${icon('file-text', 18)}<span>${esc(t('doctor_summary'))}</span></button></header></div>
  <section class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md">
    ${step(1, t('s1_t'), t('s1_d', { n: st.total, pct: Math.round(st.avg_confidence * 100) }), 'scan-text')}
    ${step(2, t('s2_t'), t('s2_d'), 'shield-check')}
    ${step(3, t('s3_t'), a.mode === 'ai' ? t('s3_d', { lang: langName }) : t('s3_rules'), 'sparkles')}
    ${step(4, t('s4_t'), nv ? t('s4_d', { n: nv }) : t('s4_ok'), nv ? 'triangle-alert' : 'check', true)}
  </section>
  <div class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">
    <div class="lg:col-span-8 flex flex-col gap-gutter-lg">
      ${rs.map((r, i) => (r.needs_verification ? verifyCard(r, i) : '')).join('')}
      ${[...rs].sort((x, y) => order[x.status] - order[y.status]).map(detailCard).join('')}
    </div>
    <div class="lg:col-span-4 flex flex-col gap-gutter-lg lg:sticky lg:top-gutter-lg">
      <section class="${card} p-gutter-lg flex flex-col gap-gutter-sm"><div><h3 class="font-headline text-headline-md text-light-on-surface">${esc(t('vt_title'))}</h3><p class="font-body text-body-sm text-light-on-surface-variant mt-1">${esc(t('vt_sub'))}</p></div>
        <dl class="flex flex-col">${rs.map((r) => `<div class="flex items-center justify-between gap-gutter-sm py-2.5 border-b border-light-outline-variant last:border-0"><dt class="font-body text-body-sm text-light-on-surface-variant">${esc(r.name)}</dt><dd class="font-mono text-mono-sm text-light-on-surface tabular text-right">${esc(valueText(r))} · ${esc(r.status === 'normal' ? t('normal') : r.status === 'unknown' ? t('unknown') : r.direction === 'low' ? t('low') : t('high'))}</dd></div>`).join('')}</dl></section>
      ${trendCard()}
      <section class="${card} p-gutter-lg flex flex-col gap-gutter-sm"><div class="flex items-center gap-2">${icon('lock', 18)}<h3 class="font-title text-title-md text-light-on-surface">${esc(t('lim_title'))}</h3></div>
        <ul class="flex flex-col gap-gutter-xs font-body text-body-sm text-light-on-surface-variant list-disc ps-4"><li>${esc(t('lim1'))}</li><li>${esc(t('lim2'))}</li><li>${esc(t('lim3'))}</li></ul></section>
    </div>
  </div>`;
}

/* ---------------------------------------------------------------- page: Tanya Dokter */
function bubble(m) {
  if (m.role === 'user') return `<div class="flex justify-end"><div class="reading max-w-[85%] bg-light-primary text-light-on-primary rounded-md px-4 py-3 font-body text-body-md text-pretty">${esc(m.content)}</div></div>`;
  const chips = m.thinking ? [] : results().filter((r) => m.content.toLowerCase().includes(r.name.toLowerCase())).slice(0, 3);
  return `<div class="flex"><div class="max-w-[85%] bg-light-surface-container-low border border-light-outline-variant rounded-md px-4 py-3 flex flex-col gap-gutter-sm">
    <p class="reading font-body text-body-md text-light-on-surface text-pretty ${m.thinking ? 'opacity-60' : ''}">${esc(m.thinking ? t('thinking') : m.content)}</p>
    ${chips.length ? `<div class="flex flex-wrap gap-gutter-xs">${chips.map((r) => `<span class="px-2 py-0.5 rounded border border-light-outline-variant bg-light-surface-container-lowest font-mono text-mono-sm text-light-on-surface-variant">${esc(r.name)}: ${esc(valueText(r))}</span>`).join('')}</div>` : ''}</div></div>`;
}

function pageAsk() {
  const head = `<a href="#/ringkasan" class="inline-flex items-center gap-1.5 font-label text-label-sm text-light-on-surface-variant hover:text-light-on-surface w-fit">${icon('arrow-left', 14)}${esc(t('back'))}</a>`;
  if (!S.analysis) return `<div class="flex flex-col gap-gutter-md">${head}${S.busy ? skeleton() : emptyCard()}</div>`;
  const rs = results(), qs = questions();
  const doneN = qs.filter((_, i) => S.done[i]).length;
  const abn = rs.find(isAbn);
  const chips = [{ label: t('chip_recheck'), msg: t('chat_recheck_q') }];
  if (abn) chips.push({ label: t('chip_causes', { name: abn.name, dir: dirWord(abn) }), msg: t('chip_causes', { name: abn.name, dir: dirWord(abn) }) });
  const msgs = [{ role: 'assistant', content: t('chat_hello'), greeting: true }, ...S.chat];
  return `
  <div class="flex flex-col gap-gutter-sm">${head}
    <header class="flex flex-col md:flex-row md:items-start md:justify-between gap-gutter-md pb-gutter-md border-b border-light-outline-variant">
      <div class="flex flex-col gap-1"><h1 class="font-headline text-headline-lg text-light-on-surface text-balance">${esc(t('ask_page_title'))}</h1><p class="font-body text-body-md text-light-on-surface-variant">${esc(metaLine())} · ${esc(t('ask_page_sub'))}</p></div>
      <button type="button" data-act="copy-notes" class="${btnLight} no-print shrink-0">${icon('copy', 18)}<span>${esc(t('copy_note'))}</span></button></header></div>
  <div class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">
    <section class="lg:col-span-7 ${card} flex flex-col h-[640px] overflow-hidden">
      <header class="flex items-center justify-between gap-gutter-sm p-gutter-md border-b border-light-outline-variant">
        <div class="flex items-center gap-gutter-sm min-w-0"><div class="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center shrink-0">${icon('sparkles', 18)}</div>
          <div class="flex flex-col min-w-0"><span class="font-title text-title-md text-light-on-surface">${esc(t('chat_name'))}</span><span class="font-body text-body-sm text-light-on-surface-variant truncate">${esc(t('chat_sub'))}</span></div></div>
        <span class="shrink-0 px-2.5 py-1 rounded-full bg-light-surface-container-highest text-light-on-surface font-label text-label-sm">${esc(t('badge_nodiag'))}</span></header>
      <div id="chat-scroll" class="flex-1 overflow-y-auto p-gutter-md flex flex-col gap-gutter-md bg-light-surface-container-lowest">${msgs.map(bubble).join('')}</div>
      <footer class="p-gutter-md border-t border-light-outline-variant flex flex-col gap-gutter-sm no-print">
        <div class="flex flex-wrap gap-gutter-xs">${chips.map((c) => `<button type="button" data-act="chip" data-v="${esc(c.msg)}" class="px-3 py-1.5 rounded-full border border-light-outline-variant bg-light-surface-container-lowest font-label text-label-sm text-light-on-surface hover:bg-light-surface-container-low transition-colors duration-state-change">${esc(c.label)}</button>`).join('')}</div>
        <div class="flex items-center gap-gutter-sm"><input id="chat-input" type="text" maxlength="800" autocomplete="off" value="${esc(S.draft)}" placeholder="${esc(t('chat_ph'))}" class="flex-1 min-w-0 px-3 py-2.5 rounded border border-light-outline-variant bg-light-surface-container-lowest font-body text-body-md text-light-on-surface placeholder:text-light-outline">
          <button type="button" data-act="send" ${S.chatBusy ? 'disabled' : ''} class="${btnDark} !py-2.5 disabled:opacity-50"><span>${esc(t('send'))}</span>${icon('send', 16)}</button></div></footer>
    </section>
    <aside class="lg:col-span-5 lg:sticky lg:top-gutter-lg ${card} p-gutter-lg flex flex-col gap-gutter-md">
      <div class="flex items-start justify-between gap-gutter-sm"><h2 class="font-headline text-headline-md text-light-on-surface">${esc(t('q_panel_title'))}</h2><span class="px-2.5 py-0.5 rounded-full bg-light-surface-container-highest font-mono text-mono-sm text-light-on-surface tabular">${doneN}/${qs.length}</span></div>
      <p class="font-body text-body-sm text-light-on-surface-variant -mt-2">${esc(t('q_panel_sub'))}</p>
      <div class="flex flex-col gap-gutter-sm">${questionList(false)}</div>
      <button type="button" data-act="copy-q" class="${btnDark} w-full !py-2.5 no-print">${icon('copy', 16)}<span>${esc(t('copy_five'))}</span></button>
    </aside>
  </div>`;
}

/* ---------------------------------------------------------------- shell + rendering */
function renderMain() {
  const html = { ringkasan: pageSummary, parameter: pageParams, tanya: pageAsk }[S.page]();
  const m = $('#main-inner');
  const keep = document.activeElement?.id === 'chat-input';
  m.innerHTML = html;
  if (S.page === 'tanya') {
    const sc = $('#chat-scroll'); if (sc) sc.scrollTop = sc.scrollHeight;
    if (keep) { const i = $('#chat-input'); i.focus(); i.setSelectionRange(i.value.length, i.value.length); }
  }
}
function render() {
  document.documentElement.classList.toggle('big-text', S.big);
  renderSidebar(); renderMain();
}

function shell() {
  $('#app').innerHTML = `<div class="min-h-screen flex flex-col lg:flex-row">
    <div id="mobilebar" class="lg:hidden flex items-center justify-between px-gutter-md py-3 bg-light-surface-container-lowest border-b border-light-outline-variant sticky top-0 z-30">
      <div class="flex items-center gap-gutter-sm"><span class="inline-flex items-center justify-center w-8 h-8 rounded bg-light-primary text-light-on-primary">${icon('flask-conical', 18)}</span><span class="font-headline text-title-md">LabKu</span></div>
      <button id="menu-btn" data-act="menu" type="button" class="inline-flex items-center justify-center w-9 h-9 rounded border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface">${icon('menu', 20)}</button></div>
    <aside id="sidebar"></aside>
    <main class="flex-1 min-w-0 p-gutter-lg lg:p-gutter-xl"><div id="main-inner" class="max-w-[1160px] mx-auto flex flex-col gap-gutter-lg"></div></main></div>`;
}

function route() {
  const h = location.hash.replace(/^#\/?/, '');
  const [page, sub] = h.split('/');
  S.page = ['ringkasan', 'parameter', 'tanya'].includes(page) ? page : 'ringkasan';
  S.menuOpen = false; S.langOpen = S.styleOpen = false;
  render();
  if (sub === 'verify') requestAnimationFrame(() => document.querySelector('[id^="verify-"]')?.scrollIntoView({ behavior: 'smooth', block: 'center' }));
  else window.scrollTo(0, 0);
}

/* ---------------------------------------------------------------- actions */
function setBusy(key) { S.busy = key; renderMain(); }

async function analyze() {
  const my = ++token;
  if (!S.reports.length) { S.analysis = null; render(); return; }
  setBusy(true);
  try {
    const a = await api('/api/analyze', post({ reports: S.reports, language: S.lang, style: S.style }));
    if (my !== token) return;
    S.analysis = a;
    if (a.warning) toast(t('mode_rules'));
  } catch (e) { if (my === token) toast(errMsg(e)); }
  if (my === token) { S.busy = null; render(); }
}

async function loadSample(kind) {
  const list = [...S.cfg.samples].sort((a, b) => (a.date || '').localeCompare(b.date || ''));
  const pick = kind === 'trend' ? list : list.slice(-1);
  try {
    S.reports = await Promise.all(pick.map((s) => api('/api/samples/' + s.id)));
  } catch (e) { toast(errMsg(e)); return; }
  S.chat = []; S.done = {}; S.filter = 'all'; S.trendKey = null; save(); await analyze();
}

async function handleFiles(files) {
  files = [...files];
  if (!files.length) return;
  if (!S.cfg.ai) { toast(t('err_nokey')); return; }
  for (const f of files) {
    const ext = f.name.split('.').pop().toLowerCase();
    if (!OK_EXT.includes(ext)) { toast(t('err_type')); return; }
    if (f.size > MAX_BYTES) { toast(t('err_big')); return; }
  }
  S.busy = true; renderMain();
  try {
    const out = [];
    for (const f of files) { const fd = new FormData(); fd.append('file', f); out.push(await api('/api/extract', { method: 'POST', body: fd })); }
    S.reports = out; S.chat = []; S.done = {}; S.filter = 'all'; save();
  } catch (e) { S.busy = null; renderMain(); toast(errMsg(e)); return; }
  await analyze();
}

async function setLang(code) {
  S.lang = code; S.langOpen = false; save();
  S.t = await api('/api/locale/' + code);
  const meta = S.cfg.languages.find((l) => l.code === code);
  document.documentElement.lang = code; document.documentElement.dir = meta?.rtl ? 'rtl' : 'ltr';
  render();
  if (S.reports.length) await analyze();
}

async function sendChat(text) {
  text = (text || '').trim();
  if (!text || S.chatBusy || !S.analysis) return;
  const history = S.chat.filter((m) => !m.thinking).map(({ role, content }) => ({ role, content }));
  S.chat.push({ role: 'user', content: text }, { role: 'assistant', content: '', thinking: true });
  S.draft = ''; S.chatBusy = true; renderMain();
  try {
    const r = await api('/api/chat', post({ message: text, results: results(), history, language: S.lang, style: S.style }));
    S.chat[S.chat.length - 1] = { role: 'assistant', content: r.reply };
  } catch (e) { S.chat.pop(); toast(errMsg(e)); }
  S.chatBusy = false; save(); renderMain();
}

function confirmValue(i) {
  const input = $(`#vf-${i}`), v = parseFloat(String(input.value).replace(',', '.'));
  if (Number.isNaN(v)) { input.focus(); return; }
  const rep = S.reports[latestIdx()];
  rep.parameters[i].value = v; rep.parameters[i].confidence = 1;
  save(); analyze();
}

/* ---------------------------------------------------------------- text export */
function questionsText() { return questions().map((q, i) => `${i + 1}. ${q.question}`).join('\n'); }
function summaryText() {
  const a = S.analysis; if (!a) return '';
  const abn = results().filter(isAbn).map((r) => `- ${r.name}: ${valueText(r)} (${t('range_label')}: ${rangeText(r)}) - ${r.status === 'urgent' ? t('urgent') : t('attention')}`);
  return [`LabKu - ${metaLine()}`, '', a.explanation.summary, '', ...(abn.length ? [t('attention') + ' / ' + t('urgent') + ':', ...abn, ''] : []),
    t('ask_title') + ':', questionsText(), '', t('disclaimer')].join('\n');
}
async function copyText(text, okMsg) {
  try { await navigator.clipboard.writeText(text); }
  catch (_) { const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); }
  toast(okMsg || t('copied'));
}
function download(name, text) {
  const url = URL.createObjectURL(new Blob([text], { type: 'text/plain;charset=utf-8' }));
  const a = document.createElement('a'); a.href = url; a.download = name; a.click(); URL.revokeObjectURL(url);
}

/* ---------------------------------------------------------------- events */
document.addEventListener('click', (e) => {
  const el = e.target.closest('[data-act]');
  if (!el) {
    if (S.langOpen || S.styleOpen) { S.langOpen = S.styleOpen = false; renderSidebar(); }
    return;
  }
  const act = el.dataset.act, v = el.dataset.v;
  if (el.tagName === 'INPUT') return;           // checkbox handled on 'change'
  const closeCombos = !act.startsWith('toggle-lang') && !act.startsWith('toggle-style');
  if (closeCombos && (S.langOpen || S.styleOpen)) { S.langOpen = S.styleOpen = false; }
  switch (act) {
    case 'menu': S.menuOpen = !S.menuOpen; renderSidebar(); break;
    case 'toggle-lang': S.langOpen = !S.langOpen; S.styleOpen = false; renderSidebar(); break;
    case 'toggle-style': S.styleOpen = !S.styleOpen; S.langOpen = false; renderSidebar(); break;
    case 'set-lang': setLang(v); break;
    case 'set-style': S.style = v; S.styleOpen = false; save(); renderSidebar(); if (S.reports.length) analyze(); break;
    case 'filter': S.filter = v; renderMain(); break;
    case 'preset': loadSample(v); break;
    case 'toggle-done': S.done[v] = !S.done[v]; save(); renderMain(); break;
    case 'copy-q': copyText(questionsText()); break;
    case 'copy-notes': copyText(summaryText()); break;
    case 'share':
      if (navigator.share) navigator.share({ title: 'LabKu', text: summaryText() }).catch(() => {});
      else copyText(summaryText());
      break;
    case 'doctor-summary': download('labku-ringkasan-dokter.txt', summaryText()); break;
    case 'confirm-vf': confirmValue(Number(v)); break;
    case 'trend-key': S.trendKey = v; renderMain(); break;
    case 'chip': sendChat(v); break;
    case 'send': sendChat($('#chat-input')?.value); break;
    default: break;
  }
  if (closeCombos && act !== 'menu') renderSidebar();
});
document.addEventListener('change', (e) => {
  if (e.target.matches('[data-act="toggle-big"]')) { S.big = e.target.checked; save(); render(); }
  if (e.target.matches('[data-file]')) { handleFiles(e.target.files); e.target.value = ''; }
});
document.addEventListener('input', (e) => { if (e.target.id === 'chat-input') S.draft = e.target.value; });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && e.target.id === 'chat-input') { e.preventDefault(); sendChat(e.target.value); }
  if (e.key === 'Escape' && (S.langOpen || S.styleOpen)) { S.langOpen = S.styleOpen = false; renderSidebar(); }
});
['dragover', 'drop'].forEach((ev) => document.addEventListener(ev, (e) => {
  const dz = e.target.closest?.('#dropzone'); if (!dz) return;
  e.preventDefault();
  if (ev === 'dragover') dz.classList.add('bg-light-surface-container-low');
  else { dz.classList.remove('bg-light-surface-container-low'); handleFiles(e.dataTransfer.files); }
}));
document.addEventListener('dragleave', (e) => e.target.closest?.('#dropzone')?.classList.remove('bg-light-surface-container-low'));
window.addEventListener('hashchange', route);

/* ---------------------------------------------------------------- boot */
(async function boot() {
  restore();
  shell();
  try {
    S.cfg = await api('/api/config');
    if (!S.cfg.languages.some((l) => l.code === S.lang)) S.lang = 'id';
    S.t = await api('/api/locale/' + S.lang);
    document.documentElement.lang = S.lang;
    document.documentElement.dir = S.cfg.languages.find((l) => l.code === S.lang)?.rtl ? 'rtl' : 'ltr';
  } catch (e) { $('#main-inner').textContent = 'LabKu server unavailable.'; return; }
  route();
  if (S.reports.length) analyze();
})();
