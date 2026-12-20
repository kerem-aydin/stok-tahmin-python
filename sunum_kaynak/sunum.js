const $ = id => document.getElementById(id);
const rows = data.urunler, suppliers = Object.entries(data.gruplar);
const weeks = data.haftalik.length, nextWeek = weeks + 1;
const orderRows = rows.filter(s => s.siparis > 0);
const fmt = (v, n = 1) => v.toLocaleString("tr-TR", {
  minimumFractionDigits: n, maximumFractionDigits: n
});
const cap = s => s[0].toLocaleUpperCase("tr") + s.slice(1).toLocaleLowerCase("tr");
const paths = {
  grid:"M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  chart:"M4 20v-6m5 6V9m5 11V5m5 15V2",
  bag:"M4 8h16l1 13H3z M8 10V7a4 4 0 018 0v3",
  full:"M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6",
  exit:"M9 3v6H3m18 0h-6V3m0 18v-6h6M3 15h6v6",
  info:"M22 12a10 10 0 11-20 0 10 10 0 0120 0M12 11v5m0-9v.3",
  play:"M6 4a1 1 0 011.5-.8l13 8a1 1 0 010 1.6l-13 8A1 1 0 016 20Z",
  pause:"M8 5v14M16 5v14",
  download:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  box:"M3 7l9-5 9 5v10l-9 5-9-5Zm0 0 9 5 9-5m-9 5v10M7.5 4.5l9 5",
  down:"M6 9l6 6 6-6", right:"M9 6l6 6-6 6", back:"M15 6l-6 6 6 6",
  arrow:"M4 12h16m-6-6 6 6-6 6", falling:"M6 6l12 12M7 18h11V7",
  search:"M17 10a7 7 0 11-14 0 7 7 0 0114 0m-2 5 6 6",
  filter:"M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 11-4 0 2 2 0 014 0m6 10a2 2 0 11-4 0 2 2 0 014 0",
  calendar:"M4 5h16v16H4zM8 3v4m8-4v4M4 10h16",
  close:"M6 6l12 12M6 18 18 6", check:"M4 12l5 5L20 6",
  truck:"M2 17V5h13v12H8m7-9h4l3 5v4h-2m-12 0a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0m12 0a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0",
  copy:"M8 8h12v13H8zM15 5V3H4v13h1",
  file:"M5 2h10l5 5v15H5zM14 2v6h6M9 12l6 6m0-6-6 6",
  compare:"M3 17h18M6 13V7m6 6V3m6 10v-3M3 21h18",
  print:"M6 8V3h12v5M6 17H3V8h18v9h-3M6 14h12v7H6zm11-3h1",
};
function icon(name) {
  return `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
}
document.querySelectorAll("[data-icon]").forEach(el => el.innerHTML = icon(el.dataset.icon));
const art = s => `<span class="art"><svg aria-hidden="true" viewBox="0 0 64 64"><use href="#${s.kod}"/></svg></span>`;
const states = { "TÜKENDİ":"red", "KRİTİK":"orange", "AZALIYOR":"gold", "YETERLİ":"green" };
const badge = s => `<span class="badge ${states[s.durum]}"><b></b>${cap(s.durum)}</span>`;
const total = list => list.reduce((t, s) => t + s.siparis, 0);
const groupText = `${orderRows.length} ürün · ${suppliers.length} tedarikçi`;
$("week").innerHTML = icon("calendar") + nextWeek + ". hafta";
$("count").textContent = orderRows.length;
$("download").href = "data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64," + data.excel;
const change = (data.toplam_tahmin / data.haftalik.at(-1) - 1) * 100;
$("metric").innerHTML = `<strong>${fmt(data.toplam_tahmin)}</strong> adet
  <span class="change">${icon("falling")}%${fmt(Math.abs(change))}</span><span class="compare">geçen haftaya göre</span>`;
$("summary").innerHTML = `<span class="boxicon">${icon("bag")}</span><div><strong>${data.toplam_siparis} adet sipariş</strong><small>${groupText}</small></div>${icon("arrow")}`;

// Eğriler yalnızca verilen haftalık noktaları birleştirir.
function curve(points) {
  let path = "M" + points[0].join(" ");
  for (let i = 1; i < points.length; i++) {
    const [x, y] = points[i-1], [a, b] = points[i], d = (a-x) * .38;
    path += ` C${x+d} ${y} ${a-d} ${b} ${a} ${b}`;
  }
  return path;
}
function spark(list) {
  const lo = Math.min(...list), span = Math.max(...list) - lo || 1;
  const points = list.map((v, i) => [1 + i * 8, 23 - (v-lo) / span * 20]);
  return `<svg class="spark" viewBox="0 0 90 26" aria-hidden="true"><path d="${curve(points)}" stroke="currentColor" stroke-width="1.8" fill="none"/></svg>`;
}
function chart(el, history, forecast) {
  const w = el.clientWidth, h = el.clientHeight;
  if (!w || !h) return;
  const vals = [...history, forecast], n = history.length;
  const key = [w, h, ...vals].join(",");
  if (el.dataset.key === key) return;
  el.dataset.key = key;
  const lo = Math.min(...vals), hi = Math.max(...vals);
  const step = [1,2,3,4,5,8,10,15,20,25,50].find(s => Math.ceil(hi/s)-Math.floor(lo/s) <= 4);
  const base = Math.max(0, Math.ceil(hi/step) - 4) * step;
  const start = w < 480 ? 28 : 35, end = w - 25, bottom = h - 31, top = 23;
  const dx = (end - start) / n;
  const Y = v => bottom - (v-base)/(4*step) * (bottom-top);
  const pts = vals.map((v,i) => [start + i*dx, Y(v)]);
  const [x,y] = pts.at(-1), [lx,ly] = pts.at(-2);
  const line = curve(pts.slice(0,n)), id = el.id;
  const axis = Array.from({length:5}, (_,i) => {
    const v = base + step*i;
    return `<text x="0" y="${Y(v)+4}">${v}</text><path d="M${start} ${Y(v)}H${end+10}" class="guide"/>`;
  }).join("");
  const stride = Math.ceil(39/dx);
  const label = i => `${weeks-n+i+1}. hafta · ${i===n ? "Tahmin" : "Satış"} · ${fmt(vals[i],i===n?1:0)} adet`;
  el.innerHTML = `<svg width="${w}" height="${h}" role="group" aria-label="Haftalık satış adetleri">
    <defs><linearGradient id="fade${id}" x2="0" y2="1">
      <stop stop-color="#b3fa72" stop-opacity=".35"/><stop offset="1" stop-color="#93ee70" stop-opacity=".01"/>
    </linearGradient></defs>
    ${axis}
    <path d="M${lx} ${top}V${bottom}" class="guide"/>
    <path d="${line}" fill="none" stroke="#a7cf90" opacity=".35" stroke-width="2"/>
    <g class="reveal">
      <path fill="url(#fade${id})" d="${line} L${lx} ${bottom}H${start}Z"/>
      <path d="${line}" fill="none" stroke="var(--lime)" stroke-width="3"/>
      <path d="M${lx} ${ly}L${x} ${y}" stroke="#fff" stroke-width="2.5" stroke-dasharray="5 5"/>
      <circle cx="${x}" cy="${y}" r="11" fill="#ffffff33" class="pulse"/>
      ${pts.map(([a,b],i) => `<circle cx="${a}" cy="${b}" r="${i===n?5:3.7}" fill="${i===n?'white':'var(--lime)'}" stroke="#12392f" stroke-width="1.6"/>`).join("")}
    </g>
    ${pts.map(([a,b],i) => `${(n-i)%stride===0 || i===0 && n%stride*dx>35 ? `<text x="${a}" y="${h-5}" text-anchor="middle" class="${i===n?'future':''}">${weeks-n+i+1}. hf</text>` : ""}
      <rect tabindex="0" role="img" aria-label="${label(i)}" data-i="${i}" x="${a-dx/2}" width="${dx}" height="${h}" fill="transparent"/>`).join("")}
    </svg><div class="tooltip" hidden></div>`;
  const tip = el.lastElementChild;
  el.querySelectorAll("rect").forEach(rect => {
    const i = +rect.dataset.i;
    rect.onpointerenter = rect.onfocus = rect.onclick = () => {
      tip.textContent = label(i);
      tip.hidden = false;
      tip.style.left = Math.max(0,Math.min(w-tip.offsetWidth,pts[i][0]-tip.offsetWidth/2))+"px";
      tip.style.top = (pts[i][1] < 38 ? pts[i][1]+15 : pts[i][1]-39)+"px";
    };
    rect.onpointerleave = rect.onblur = () => tip.hidden = true;
  });
}

function stockChart() {
  let offset = 0, arcs = "";
  for (const [state,color] of Object.entries(states)) {
    const size = rows.filter(s => s.durum===state).length;
    if (!size) continue;
    const share = size / rows.length * 100;
    arcs += `<circle class="${color}" cx="60" cy="60" r="50" pathLength="100" stroke="var(--tone)"
      stroke-dasharray="${share-1.2} 100" stroke-dashoffset="${-offset-.6}"/>`;
    offset += share;
    $("key").innerHTML += `<button data-state="${state}" class="${color}"><b></b>${cap(state)}<strong>${size}</strong></button>`;
    $("filter").add(new Option(cap(state), state));
  }
  $("ring").innerHTML = `<svg viewBox="0 0 120 120" fill="none" stroke-width="16" aria-hidden="true">${arcs}</svg><div><strong>${rows.length}</strong>Ürün</div>`;
}
function table() {
  const query = $("search").value.trim().toLocaleLowerCase("tr");
  const list = rows.filter(s => (!$("filter").value || s.durum === $("filter").value)
    && (s.ad+" "+s.kod).toLocaleLowerCase("tr").includes(query));
  $("matches").textContent = list.length;
  $("table").innerHTML = `<div class="product labels"><span>Ürün adı</span><span>Satış trendi</span><span>Stok</span><span>Tahmin</span><span>Durum</span><span>Sipariş</span></div>`
    + list.map(s => `<a class="product" href="#analiz/${s.kod}">
      <span class="identity">${art(s)}<span>${s.ad}<small>${s.kod}</small></span></span>
      ${spark(s.gecmis)}
      <span class="stock">${s.stok}</span><span class="pred">${fmt(s.tahmin)}</span>
      ${badge(s)}
      <strong class="qty">${s.siparis ? s.siparis+' adet' : '—'}</strong>${icon("right")}</a>`).join("");
  if (!list.length) $("table").innerHTML += '<div class="empty">Ürün bulunamadı. <button id="reset">Filtreleri temizle</button></div>';
}
$("filter").onchange = $("search").oninput = table;
$("table").onclick = e => {
  if (e.target.id==="reset") {
    $("filter").value = $("search").value = "";
    table();
  }
};
$("key").onclick = e => {
  const btn = e.target.closest("button");
  if (!btn) return;
  $("filter").value = btn.dataset.state;
  $("search").value = "";
  table();
  $("table").parentElement.scrollIntoView({block:"nearest"});
};
let selected = rows[0];
function comparison(s) {
  return `<div class="methods">${Object.entries(s.hatalar).map(([ad,hata]) =>
    `<div class="${s.yontem===ad?"winner":""}">${cap(ad)} <strong>${fmt(hata,2)} adet ${s.yontem===ad?icon("check"):""}</strong></div>`
  ).join("")}</div>`;
}
function prediction(s) {
  const {a,b} = s.dogru;
  return s.yontem==="hareketli ortalama"
    ? `Son 4 haftanın ortalaması<br><b>(${s.gecmis.slice(-4).join(" + ")}) ÷ 4 = ${fmt(s.tahmin,2)}</b>`
    : `Haftalar sıfırdan sayılır. ${nextWeek}. hafta için x = ${weeks}.<br><b>${fmt(a,3)} ${b<0?"−":"+"} ${fmt(Math.abs(b),3)} × ${weeks} ≈ ${fmt(s.tahmin,2)}</b>`;
}
// Ara fark yalnızca açıklama içindir. Sipariş kararı ve adedi Python'dan gelir.
function shortage(s) {
  return `${fmt(s.tahmin,2)} + ${s.alt_sinir} − ${s.stok} = ${fmt(s.tahmin+s.alt_sinir-s.stok,2)}`;
}
function boxes(s) {
  return s.siparis ? `${s.siparis/s.koli_adedi} koli × ${s.koli_adedi} adet = ${s.siparis} adet` : "Sipariş gerekmiyor";
}
function analysis(s) {
  $("analiz").innerHTML = `<article class="panel picker">
    <div class="between">
      <div class="identity">${art(s)}<div><h2>${s.ad}</h2><small>${s.kod} · ${s.tedarikci}</small></div></div>
      ${badge(s)}
    </div>
    <label class="select"><i>${icon("box")}</i><select id="choose" aria-label="Ürün seç">
      ${rows.map(r=>`<option value="${r.kod}" ${r===s?"selected":""}>${r.ad}</option>`).join("")}
    </select><i>${icon("down")}</i></label>
  </article>
  <div class="details">
    <div>
      <article class="panel trend">
        <div class="between"><h2>${nextWeek}. hafta tahmini</h2><div class="legend"><span>Gerçekleşen</span><span>Tahmin</span></div></div>
        <div class="row"><strong>${fmt(s.tahmin)}</strong> adet</div>
        <div class="plot" id="detailChart"></div>
      </article>
      <div class="panel stats">${[["Mevcut stok",s.stok],["Alt sınır",s.alt_sinir],["Koli içi",s.koli_adedi],["Sipariş",s.siparis]].map(([key,val])=>`<div>${key}<b>${val} adet</b></div>`).join("")}</div>
    </div>
    <article class="panel steps">
      <h2>Sipariş nasıl hesaplandı?</h2>
      <ol>
        <li><h3>Yöntemleri karşılaştır</h3><p>Son 4 haftadaki ortalama mutlak hata ne kadar düşükse yöntem o kadar iyi.</p>${comparison(s)}</li>
        <li><h3>${cap(s.yontem)} ile tahmin et</h3><p>${prediction(s)} adet</p></li>
        <li><h3>Stok açığını kontrol et</h3><p>Tahmin + alt sınır − mevcut stok<br><b>${shortage(s)} adet</b></p></li>
        <li><h3>${s.siparis?"Tam koliye yuvarla":"Stok yeterli"}</h3><p>${s.siparis?"Eksikleri karşılayan en küçük tam koli sayısı alınır.":"Beklenen satıştan sonra stok alt sınırın altına düşmüyor."}</p>
        <a href="#siparis" class="result">${boxes(s)} ${icon("arrow")}</a></li>
      </ol>
    </article>
  </div>`;
  $("choose").onchange = e => navigate("#analiz/"+e.target.value);
}
function orders() {
  $("siparis").innerHTML = `<div class="panel banner">
    <div><h2>${data.toplam_siparis} adet · ${groupText}</h2><p>${nextWeek}. hafta için önerilen miktarlar. Henüz gönderilmedi.</p></div>
    <button id="print" class="btn">${icon("print")}Yazdır</button>
  </div>
  <div class="suppliers">${suppliers.map(([name,list],i)=>`<article class="panel supplier">
    <div class="identity"><span class="boxicon">${icon("truck")}</span><div><h2>${name}</h2><small>${list.length} ürün · ${total(list)} adet</small></div></div>
    ${list.map(p=>{
      const s = rows.find(r=>r.ad===p.ad);
      return `<a href="#analiz/${s.kod}" class="identity">${art(s)}<div>${s.ad}<small>${p.siparis/p.koli} koli × ${p.koli} adet</small></div><b>${p.siparis} adet</b></a>`;
    }).join("")}
    <button class="btn copy" data-index="${i}">${icon("copy")}Taslağı kopyala</button>
  </article>`).join("")}</div>`;
  $("print").onclick = () => window.print();
  document.querySelectorAll(".copy").forEach(btn => btn.onclick = async () => {
    const [name,list] = suppliers[btn.dataset.index];
    const msg = `${name} · ${nextWeek}. hafta sipariş taslağı (örnek veri)\n` +
      list.map(p => `${p.ad} — ${p.siparis} adet (${p.siparis/p.koli} koli)`).join("\n") + `\nToplam ${total(list)} adet`;
    try {
      await navigator.clipboard.writeText(msg);
      notify("Sipariş taslağı kopyalandı");
    } catch {
      window.prompt("Taslağı seçip kopyalayın", msg);
    }
  });
}
let toastTimer;
function notify(msg) {
  clearTimeout(toastTimer);
  $("toast").textContent = msg;
  toastTimer = setTimeout(()=> $("toast").textContent="",2500);
}
function redraw() {
  if (!$("ozet").hidden) chart($("overviewChart"),data.haftalik.slice(-Number($("range").value)),data.toplam_tahmin);
  if (!$("analiz").hidden) chart($("detailChart"),selected.gecmis, selected.tahmin);
}
let overviewY = 0, page;
function route() {
  const [dest,code] = location.hash.slice(1).split("/");
  const titles = {ozet:"Haftalık stok planı", analiz:"Ürün analizi", siparis:"Sipariş taslağı"};
  if (page==="ozet") overviewY = window.scrollY;
  page = Object.hasOwn(titles,dest) ? dest : "ozet";
  $("title").textContent = titles[page];
  document.title = titles[page]+" · StokPilot";
  for (const key of Object.keys(titles)) $(key).hidden = key!==page;
  document.querySelectorAll("nav a").forEach(a=>{
    a.hash==="#"+page ? a.setAttribute("aria-current","page") : a.removeAttribute("aria-current");
  });
  if (page==="analiz") {
    selected = rows.find(s=>s.kod===code) || selected;
    analysis(selected);
  }
  if (page==="siparis") orders();
  redraw();
  window.scrollTo(0,page==="ozet"?overviewY:0);
}
function navigate(hash) {
  if (hash!==location.hash) history.pushState(null,"",hash);
  route();
}
history.scrollRestoration = "manual";
document.addEventListener("click",e=>{
  const a = e.target.closest('a[href^="#"]');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  if (a.closest("header") && a.hash==="#ozet") {
    overviewY=0;
    window.scrollTo(0,0);
  }
  navigate(a.hash);
});
window.addEventListener("hashchange", route);
$("range").onchange = redraw;
new ResizeObserver(redraw).observe(document.querySelector("main"));
$("info").onclick = () => $("about").showModal();
if (!document.fullscreenEnabled) $("full").hidden=true;
$("full").onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  } catch { notify("Tarayıcı tam ekrana izin vermedi."); }
};
document.onfullscreenchange = () => {
  const full = !!document.fullscreenElement;
  $("full").innerHTML = icon(full?"exit":"full");
  $("full").title = full?"Tam ekrandan çık":"Tam ekran";
  $("full").setAttribute("aria-label",$("full").title);
};
document.querySelectorAll(".close").forEach(btn=>btn.onclick=()=>btn.closest("dialog").close());

// Sunum oynatıcı, Python'un sonuçlarını sırayla gösterir.
const stages = [["file","Excel"],["compare","Geri test"],["chart","Tahmin"],["box","Koli"],["truck","Taslak"]];
let step = 0, playing = false, timer, demo, started, remaining;
const duration = 6000;
function playback() {
  clearTimeout(timer);
  $("flow").classList.toggle("playing", playing);
  $("pause").innerHTML = playing?icon("pause")+"Duraklat":icon("play")+(step===4?"Baştan oynat":"Oynat");
  if (playing) {
    started = performance.now();
    timer = setTimeout(()=>{step++; renderFlow();},remaining);
  }
}
function renderFlow() {
  remaining = duration;
  const s = demo;
  const scenes = [
    ["Excel’den haftalık satışlar okunur",`${rows.length} ürün × ${weeks} hafta = ${rows.length*weeks} satış kaydı. Örnek ürünümüz ${s.ad}.`,
     `<div class="bars">${s.gecmis.map((v,i)=>`<div style="--n:${i};--h:${v/Math.max(...s.gecmis)*100}%"><b>${v}</b><span>${i+1}</span></div>`).join("")}</div><small>Hafta numarası · Satış adedi</small>`],
    ["Hangi yöntem daha az yanıldı?", "Son 4 hafta, her seferinde yalnızca önceki haftalar kullanılarak tahmin edildi. Ortalama mutlak hatası düşük olan yöntem seçildi.",comparison(s)],
    [`${nextWeek}. hafta için ${fmt(s.tahmin)} adet`,cap(s.yontem)+" ile beklenen satış hesaplandı.",`<div class="formula">${prediction(s)}</div>`],
    [boxes(s),s.siparis?"Satıştan sonra alt sınırı korumak için açık, tam koliye yuvarlandı.":"Mevcut stok beklenen satışa ve alt sınıra yetiyor.",
     `<div class="formula">Tahmin + alt sınır − stok<b>${shortage(s)} adet</b></div>
       <div class="parcels">${Array.from({length:s.siparis/s.koli_adedi},(_,i)=>
         `<span style="--n:${i}">${icon("box")}${s.koli_adedi} adet</span>`).join("")}</div>`],
    [`${data.toplam_siparis} adetlik sipariş taslağı`,`Tüm ürünler için aynı adımlar uygulandı. Sipariş gereken ${orderRows.length} ürün tedarikçiye göre gruplandı.`,
     `<div class="split">${suppliers.map(([t,l])=>`<div>${icon("truck")}${t}<b>${total(l)} adet</b></div>`).join("")}</div>`]
  ];
  $("track").innerHTML = stages.map(([ic,label],i)=>`<button data-step="${i}" class="${i===step?"current":i<step?"done":""}"><span>${icon(i<step?"check":ic)}</span>${label}</button>`).join("");
  const [title,body,visual] = scenes[step];
  $("scene").innerHTML = `<div class="frame"><div class="subject">${step<4 ? art(s)+s.ad : icon("bag")+"Tüm ürünler"}</div><h3>${title}</h3><p>${body}</p>${visual}</div>`;
  $("prev").disabled = step===0;
  if (step===4) playing=false;
  $("next").innerHTML = (step===4?"Taslağı gör":"İleri")+icon("arrow");
  playback();
}
$("play").onclick = () => {
  demo = page==="analiz" ? selected : rows[0];
  step=0;
  playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  $("flow").showModal();
  renderFlow();
};
$("flow").onclose = () => clearTimeout(timer);
$("pause").onclick = () => {
  if (step===4) { step=0; playing=true; renderFlow(); return; }
  if (playing) remaining = Math.max(0, remaining - (performance.now()-started));
  playing=!playing;
  playback();
};
$("next").onclick = () => {
  if (step===4) { $("flow").close(); navigate("#siparis"); }
  else { step++; renderFlow(); }
};
$("prev").onclick = () => { if (step) { step--; renderFlow(); } };
$("track").onclick = e => {
  const btn = e.target.closest("button");
  if (btn) { step=Number(btn.dataset.step); renderFlow(); }
};
$("flow").onkeydown = e => {
  if (e.key==="ArrowRight") $("next").click();
  if (e.key==="ArrowLeft") $("prev").click();
};
stockChart();
table();
route();
