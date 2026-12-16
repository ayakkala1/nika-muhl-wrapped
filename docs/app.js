'use strict';
const $ = s => document.querySelector(s);
const escapeHTML = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const number = n => Number(n).toFixed(2);
const COLORS = ['green','purple','pink','orange','yellow','blue','paper'];
const colorClass = c => `c-${COLORS.includes(c) ? c : 'paper'}`;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
// Deterministic wobble so the layout is identical on every load.
const jitter = (i, spread) => (((Math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1 + 1) % 1 * 2 - 1) * spread;
let stories = [], teams = [], metric = 'luck', opener = null;

/* Hand-scrawled lettering: split [data-letters] text into individually tilted letters.
   Words stay unbreakable; screen readers get the original text once. */
function letterize(el, seed) {
  const original = el.textContent;
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
  let i = seed;
  const decor = document.createElement('span'); decor.setAttribute('aria-hidden', 'true');
  nodes.forEach(node => {
    const frag = document.createDocumentFragment();
    node.textContent.split(/(\s+)/).forEach(part => {
      if (!part) return;
      if (/^\s+$/.test(part)) { frag.append(' '); return; }
      const word = document.createElement('span'); word.className = 'wd';
      for (const ch of part) {
        const l = document.createElement('span'); l.className = 'ltr'; l.textContent = ch; i++;
        l.style.setProperty('--r', `${jitter(i, 5).toFixed(1)}deg`);
        l.style.setProperty('--y', `${jitter(i + 31, 3).toFixed(1)}px`);
        word.append(l);
      }
      frag.append(word);
    });
    node.replaceWith(frag);
  });
  if (el.closest('[aria-hidden="true"]')) return;
  // move the decorated letters into a hidden wrapper and expose the plain text instead
  while (el.firstChild) decor.append(el.firstChild);
  const sr = document.createElement('span'); sr.className = 'sr-only'; sr.textContent = original;
  el.append(sr, decor);
}
document.querySelectorAll('[data-letters]').forEach((el, n) => letterize(el, n * 17));

function renderStories(category = 'All stories') {
  const selected = stories.filter(s => category === 'All stories' || s.category === category);
  $('#story-count').textContent = `${selected.length} ${selected.length === 1 ? 'story' : 'stories'} shown`;
  $('#story-grid').innerHTML = selected.map((s, i) => {
    const pending = s.status === 'pending';
    const tilt = `--tilt:${jitter(i + 3, 1.8).toFixed(2)}deg;--tape-x:${(30 + jitter(i + 9, 18)).toFixed(0)}%;--tape-r:${jitter(i + 5, 7).toFixed(1)}deg`;
    return `<article class="story-card ${colorClass(s.color)}${pending ? ' is-pending' : ''}" style="${tilt}">`
      + `<div class="card-top"><span>${escapeHTML(s.category)}</span><span class="stamp">${escapeHTML(s.stamp)}</span></div>`
      + `<h3>${escapeHTML(s.title)}</h3>`
      + `<p class="card-team">${escapeHTML(s.team)}</p>`
      + `<p class="card-value">${escapeHTML(s.value)}</p>`
      + `<p class="card-unit">${escapeHTML(s.unit)}</p>`
      + `<p class="card-summary">${escapeHTML(s.summary)}</p>`
      + (pending ? '<span class="lock" aria-hidden="true">LOCKED</span>' : '')
      + `<button class="card-button" data-story="${escapeHTML(s.id)}" aria-label="${pending ? 'Locked story, see what’s missing' : 'Read the full story'}: ${escapeHTML(s.title)}">${pending ? 'What’s missing?' : 'Read the whole story'}<span aria-hidden="true">✳</span></button>`
      + `</article>`;
  }).join('') || '<p class="loading">No stories in this pile yet.</p>';
}

const textList = v => Array.isArray(v) ? v.filter(p => typeof p === 'string' && p.trim()) : [];
function openStory(id) {
  const s = stories.find(s => s.id === id); if (!s) return;
  const pending = s.status === 'pending';
  const issue = String(stories.indexOf(s) + 1).padStart(2, '0');
  const narrative = textList(s.narrative);
  const evidence = Array.isArray(s.evidence) ? s.evidence.filter(e => e && typeof e.label === 'string' && e.label.trim() && e.value != null && String(e.value).trim()) : [];
  const runnerUp = typeof s.runner_up === 'string' && s.runner_up.trim() ? s.runner_up : '';
  $('#dialog-content').innerHTML = `<article class="zine ${colorClass(s.color)}${pending ? ' is-pending' : ''}">`
    + `<header class="zine-mast"><span>Issue #${issue}</span><span>${escapeHTML(s.category)}</span><span>${pending ? 'Research pending' : 'Weeks 1–14'}</span><span>${escapeHTML(s.stamp)}</span></header>`
    + `<h2 id="dialog-title" class="zine-title">${escapeHTML(s.title)}</h2>`
    + `<div class="zine-hit"><div class="zine-value">${escapeHTML(s.value)}</div><div><p class="zine-team">${escapeHTML(s.team)}</p><p class="zine-unit">${escapeHTML(s.unit)}</p></div></div>`
    + `<p class="zine-lede">${escapeHTML(s.summary)}</p>`
    + (narrative.length ? `<div class="zine-body">${narrative.map(p => `<p>${escapeHTML(p)}</p>`).join('')}</div>` : '')
    + (pending && !narrative.length ? '<p class="zine-pending">This chapter is still locked. It stays unwritten until the evidence exists.</p>' : '')
    + (evidence.length ? `<section class="zine-evidence" aria-labelledby="evidence-title"><h3 id="evidence-title">The receipts</h3><dl>${evidence.map(e => `<div><dt>${escapeHTML(e.label)}</dt><dd>${escapeHTML(e.value)}</dd></div>`).join('')}</dl></section>` : '')
    + (runnerUp ? `<p class="runner-up"><b>Runner-up</b>${escapeHTML(runnerUp)}</p>` : '')
    + `<section class="zine-fine" aria-labelledby="fine-title"><h3 id="fine-title">The fine print</h3><p>${escapeHTML(s.method)}</p><p class="source">Research query: ${escapeHTML(s.source)}</p></section>`
    + `</article>`;
  const dialog = $('#story-dialog');
  opener = document.activeElement;
  dialog.showModal(); dialog.scrollTop = 0;
}

function renderTable() {
  const search = $('#team-search').value.trim().toLowerCase();
  const sorted = [...teams].sort((a,b) => metric === 'luck' ? b.schedule_luck_wins-a.schedule_luck_wins : metric === 'faab' ? (b.paid_points_per_100_faab ?? -1)-(a.paid_points_per_100_faab ?? -1) : a.h2h_rank-b.h2h_rank);
  const headers = metric === 'luck' ? ['#','Team','H2H wins','Expected wins','Schedule luck'] : metric === 'faab' ? ['#','Team','FAAB spent','Starter points','Points / 100 FAAB'] : ['Rank','Team','H2H record','Points for','With median rank','Playoff change'];
  $('#table-head').innerHTML = `<tr>${headers.map(h=>`<th scope="col">${h}</th>`).join('')}</tr>`;
  const rows = sorted.map((t,i)=>({t,i})).filter(({t})=>t.team_name.toLowerCase().includes(search));
  $('#table-body').innerHTML = rows.map(({t,i}) => {
    let cells;
    if(metric === 'luck') cells = [t.h2h_W,number(t.expected_h2h_wins),`<span class="${t.schedule_luck_wins>=0?'positive':'negative'}">${t.schedule_luck_wins>=0?'+':''}${number(t.schedule_luck_wins)}</span>`];
    else if(metric === 'faab') cells = [t.successful_bid_spend,number(t.paid_waiver_points),t.paid_points_per_100_faab === null ? 'N/A' : number(t.paid_points_per_100_faab)];
    else cells = [`${t.h2h_W}–${t.h2h_L}${t.h2h_T?`–${t.h2h_T}`:''}`,number(t.points_for),t.median_rank,t.qualified_without_median&&!t.qualified_with_median?'<strong class="positive">Enters</strong>':!t.qualified_without_median&&t.qualified_with_median?'<strong class="negative">Exits</strong>':t.qualified_without_median?'Stays in':'Stays out'];
    return `<tr><td>${i+1}</td><td>${escapeHTML(t.team_name)}</td>${cells.map(v=>`<td>${v}</td>`).join('')}</tr>`;
  }).join('') || `<tr><td colspan="${headers.length}">No teams match “${escapeHTML(search)}”. Try another name.</td></tr>`;
  $('#metric-description').textContent = metric === 'luck' ? 'Actual head-to-head wins minus expected wins against random weekly opponents. Positive = a kinder schedule.' : metric === 'faab' ? 'Conservatively attributed starter points per 100 FAAB spent on successful paid waiver claims. Free pickups and trades are separate.' : 'Same scores. Same opponents. Remove the median game, then rank by head-to-head win percentage and points for.';
  $('#table-note').textContent = metric === 'luck' ? 'Opponent draw only. This is not a measure of injury luck.' : metric === 'faab' ? 'Acquisition and removal weeks excluded. Realized points are not bid optimality. N/A = no paid claims.' : 'Six playoff spots. This is a standings recalculation, not a simulation of different manager decisions.';
}

/* Googly eyes: pupils follow the pointer. With reduced motion they stay put, slightly cross-eyed. */
function setupEyes() {
  const eyes = [...document.querySelectorAll('.eye')].map((g, i) => {
    const white = g.querySelector('circle'), pupil = g.querySelector('.pupil');
    const room = Number(white.getAttribute('r')) - Number(pupil.getAttribute('r')) - 3;
    return {g, pupil, room, i};
  });
  const rest = () => eyes.forEach(({pupil, room, i}) => { pupil.setAttribute('cx', (jitter(i + 2, 1) * room * .7).toFixed(1)); pupil.setAttribute('cy', (room * .45).toFixed(1)); });
  rest();
  let frame = 0, px = 0, py = 0;
  const look = () => {
    frame = 0;
    eyes.forEach(({g, pupil, room}) => {
      const r = g.getBoundingClientRect(); if (!r.width) return;
      const dx = px - (r.left + r.width / 2), dy = py - (r.top + r.height / 2), d = Math.hypot(dx, dy) || 1;
      const k = Math.min(1, d / 120) * room;
      pupil.setAttribute('cx', (dx / d * k).toFixed(1)); pupil.setAttribute('cy', (dy / d * k).toFixed(1));
    });
  };
  window.addEventListener('pointermove', e => {
    if (reduceMotion.matches) return;
    px = e.clientX; py = e.clientY; if (!frame) frame = requestAnimationFrame(look);
  }, {passive: true});
  reduceMotion.addEventListener?.('change', rest);
}

async function init() {
  try {
    const responses = await Promise.all(['./data/stories.json','./data/league.json'].map(p=>fetch(p)));
    if(responses.some(r=>!r.ok)) throw new Error('Content could not load');
    const [content,league] = await Promise.all(responses.map(r=>r.json())); stories=content;teams=league.teams;
    const categories = ['All stories',...new Set(stories.map(s=>s.category))];
    $('#filters').innerHTML = categories.map((c,i)=>`<button aria-pressed="${i===0}" data-category="${escapeHTML(c)}">${escapeHTML(c)}</button>`).join('');
    renderStories(); renderTable();
  } catch (error) {
    $('#story-grid').innerHTML = '<p>Couldn’t open the evidence. Reload this page to try again. For local previews, serve this folder over HTTP as described in README.md.</p>';
    $('#table-body').innerHTML = '<tr><td>League data is unavailable.</td></tr>';
    console.error(error);
  }
}
$('#filters').addEventListener('click',e=>{const b=e.target.closest('[data-category]');if(!b)return;$('#filters').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));renderStories(b.dataset.category);});
$('#story-grid').addEventListener('click',e=>{const b=e.target.closest('[data-story]');if(b)openStory(b.dataset.story);});
$('.tabs').addEventListener('click',e=>{const b=e.target.closest('[data-metric]');if(!b)return;metric=b.dataset.metric;$('.tabs').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));renderTable();});
$('#team-search').addEventListener('input',renderTable);
$('.close').addEventListener('click',()=>$('#story-dialog').close());
$('#story-dialog').addEventListener('close',()=>{if(opener&&opener.isConnected&&opener!==document.body)opener.focus();opener=null;});
$('#story-dialog').addEventListener('click',e=>{if(e.target===$('#story-dialog')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.target.close();}});
setupEyes();
init();
