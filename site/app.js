"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const EN = document.documentElement.lang.startsWith("en");
  const raiz = document.body.dataset.raiz || "";
  const T = EN ? {
    dias: ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
    meses: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    fds: ["Saturday", "Sunday"],
    nenhum: "No municipality with that name",
    regiao: (d) => d === "Açores" ? "Azores Autonomous Region" : d === "Madeira" ? "Madeira Autonomous Region" : `${d} district`,
    aviso: (v, link) => `The date of this municipal holiday is still being confirmed. <a href="${link}">Do you know the right date?</a>`,
    copiado: "Link copied", copiar: "Copy link", copieLink: "Copy the link:",
    whats: (c, a, fm) => `Holidays in ${c} in ${a}${fm ? ": municipal holiday on " + fm : ""}.`,
    pagina: (c) => `${c} page (in Portuguese)`,
    calhaFds: " · falls on a weekend",
    ambito: { nacional: "national", regional: "regional", municipal: "municipal", facultativo: "optional" },
    porCausa: "because of",
    quando: (n) => n === 0 ? "is today" : n === 1 ? "is tomorrow" : `is in ${n} days`,
    contagem: (nome, q, f, a) => `The next holiday, <strong>${nome}</strong>, ${q}.` + (f ? ` ${f} holiday${f > 1 ? "s" : ""} left in ${a}.` : ""),
    estado: (n) => `${n} municipalities. Start typing to search.`,
    nomes: {
      "Ano Novo": "New Year's Day", "Carnaval": "Carnival", "Sexta-feira Santa": "Good Friday", "Páscoa": "Easter Sunday",
      "Dia da Liberdade": "Freedom Day", "Dia do Trabalhador": "Labour Day", "Corpo de Deus": "Corpus Christi",
      "Dia de Portugal, de Camões e das Comunidades Portuguesas": "Portugal Day",
      "Assunção de Nossa Senhora": "Assumption Day", "Implantação da República": "Republic Day",
      "Dia de Todos os Santos": "All Saints' Day", "Restauração da Independência": "Restoration of Independence",
      "Imaculada Conceição": "Immaculate Conception", "Natal": "Christmas Day",
      "Dia dos Açores (Segunda-feira do Espírito Santo)": "Azores Day", "Dia da Autonomia": "Autonomy Day",
      "Dia da Região Autónoma da Madeira": "Madeira Day", "Primeira Oitava": "Boxing Day",
    },
  } : {
    dias: ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"],
    meses: ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"],
    fds: ["sábado", "domingo"],
    nenhum: "Nenhum concelho com esse nome",
    regiao: (d) => d === "Açores" ? "Região Autónoma dos Açores" : d === "Madeira" ? "Região Autónoma da Madeira"
      : d === "Porto" ? "Distrito do Porto" : d === "Guarda" ? "Distrito da Guarda" : "Distrito de " + d,
    aviso: (v, link) => `A data do feriado municipal está por confirmar. ${v} <a href="${link}">Sabe a data certa?</a>`,
    copiado: "Link copiado", copiar: "Copiar link", copieLink: "Copie o link:",
    whats: (c, a, fm) => `${c}, feriados em ${a}${fm ? ": feriado municipal a " + fm : ""}.`,
    pagina: (c) => `Página do concelho (${c}), para partilhar`,
    calhaFds: " · calha ao fim de semana",
    ambito: { nacional: "nacional", regional: "regional", municipal: "municipal", facultativo: "facultativo" },
    porCausa: "por causa de",
    quando: (n) => n === 0 ? "é hoje" : n === 1 ? "é amanhã" : `é daqui a ${n} dias`,
    contagem: (nome, q, f, a) => `O próximo feriado, <strong>${nome}</strong>, ${q}.` + (f ? ` Faltam ${f} feriado${f > 1 ? "s" : ""} em ${a}.` : ""),
    estado: (n) => `${n} concelhos. Escreva para procurar.`,
    nomes: {},
  };
  const nome = (n) => T.nomes[n] ? `${T.nomes[n]} <small class="orig">(${n})</small>` : n;
  const nomeTxt = (n) => T.nomes[n] || n;
  const base = new URL(raiz || ".", location.href);
  const agora = new Date();
  const hoje = new Date(agora.getTime() - agora.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  const semAcentos = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const fmt = (iso) => {
    const d = new Date(iso + "T12:00:00");
    return { dia: d.getDate(), mes: T.meses[d.getMonth()], sem: T.dias[d.getDay()] };
  };

  let concelhos = [];
  let atual = null; // dados do concelho escolhido
  let ano = new Date().getFullYear();

  const q = $("q"), sug = $("sugestoes");
  let ativo = -1;

  function mostrarSugestoes() {
    const t = semAcentos(q.value.trim());
    sug.innerHTML = "";
    ativo = -1;
    if (!t) { sug.hidden = true; q.setAttribute("aria-expanded", "false"); return; }
    const res = concelhos
      .filter((c) => semAcentos(c.nome).includes(t) || c.codigo.toLowerCase() === t)
      .sort((a, b) => semAcentos(a.nome).indexOf(t) - semAcentos(b.nome).indexOf(t))
      .slice(0, 8);
    res.forEach((c, i) => {
      const li = document.createElement("li");
      li.role = "option";
      li.id = "op-" + i;
      li.innerHTML = `<span>${c.nome}</span><small>${c.distrito}</small>`;
      li.addEventListener("mousedown", (e) => { e.preventDefault(); escolher(c.id); });
      sug.appendChild(li);
    });
    if (!res.length) sug.innerHTML = `<li class="vazio">${T.nenhum}</li>`;
    sug.hidden = false;
    q.setAttribute("aria-expanded", "true");
  }

  q.addEventListener("input", mostrarSugestoes);
  q.addEventListener("keydown", (e) => {
    const itens = [...sug.querySelectorAll("[role=option]")];
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!itens.length) return;
      ativo = (ativo + (e.key === "ArrowDown" ? 1 : -1) + itens.length) % itens.length;
      itens.forEach((li, i) => li.setAttribute("aria-selected", i === ativo));
      q.setAttribute("aria-activedescendant", itens[ativo].id);
    } else if (e.key === "Enter") {
      const li = itens[ativo >= 0 ? ativo : 0];
      if (li) li.dispatchEvent(new MouseEvent("mousedown"));
    } else if (e.key === "Escape") {
      sug.hidden = true;
    }
  });
  q.addEventListener("blur", () => setTimeout(() => (sug.hidden = true), 100));

  async function escolher(id) {
    sug.hidden = true;
    q.setAttribute("aria-expanded", "false");
    const c = concelhos.find((x) => x.id === id);
    if (!c) return;
    q.value = c.nome;
    history.replaceState(null, "", "#" + id);
    try { localStorage.setItem("concelho", id); } catch (_) {}
    const r = await fetch(`${raiz}api/v1/concelhos/${id}.json`);
    atual = await r.json();
    if (!atual.anos[ano]) ano = Number(Object.keys(atual.anos).find((a) => a >= new Date().getFullYear()));
    desenhar();
  }

  function desenhar() {
    const c = atual;
    $("resultado").hidden = false;
    $("r-nome").textContent = c.nome;
    $("r-distrito").textContent = T.regiao(c.distrito);
    $("r-ano").textContent = ano;
    const anos = Object.keys(c.anos).map(Number);
    $("ano-ant").disabled = ano <= Math.min(...anos);
    $("ano-seg").disabled = ano >= Math.max(...anos);

    const aviso = $("r-aviso");
    aviso.hidden = !c.verificar;
    if (c.verificar) aviso.innerHTML = T.aviso(c.verificar, `${$("link-erro").href}&concelho=${encodeURIComponent(c.nome)}`);

    const urlIcs = new URL(`ics/${c.id}.ics`, base).href;
    const webcal = urlIcs.replace(/^https?:/, "webcal:");
    $("b-apple").href = webcal;
    $("b-google").href = "https://calendar.google.com/calendar/render?cid=" + encodeURIComponent(webcal);
    $("b-outlook").href = `https://outlook.live.com/calendar/0/addfromweb?url=${encodeURIComponent(urlIcs)}&name=${encodeURIComponent("Feriados " + c.nome)}`;
    $("b-ics").href = urlIcs;
    $("b-copiar").onclick = async () => {
      try { await navigator.clipboard.writeText(urlIcs); $("b-copiar").textContent = T.copiado; }
      catch (_) { prompt(T.copieLink, urlIcs); }
      setTimeout(() => ($("b-copiar").textContent = T.copiar), 2000);
    };

    const paginaUrl = new URL(`concelho/${c.id}/`, base).href;
    const fm = (c.anos[ano]?.feriados || []).find((f) => f.ambito === "municipal");
    const fmTxt = fm ? (() => { const d = fmt(fm.data); return `${d.dia} ${d.mes} (${fm.nome})`; })() : "";
    $("b-whatsapp").href = "https://wa.me/?text=" + encodeURIComponent(
      `${T.whats(c.nome, ano, fmTxt)} ${EN ? location.href.split("#")[0] + "#" + c.id : paginaUrl}`);
    $("r-pagina").href = paginaUrl;
    $("r-pagina").textContent = T.pagina(c.nome);
    $("b-pontes").href = new URL(`ics/pontes/${c.id}.ics`, base).href.replace(/^https?:/, "webcal:");

    const dados = c.anos[ano];
    const ol = $("r-lista");
    ol.innerHTML = "";
    let proximoMarcado = false;
    for (const f of dados.feriados) {
      const d = fmt(f.data);
      const li = document.createElement("li");
      li.className = `f ${f.ambito}` + (f.data < hoje ? " passado" : "") + (f.facultativo ? " facultativo" : "");
      if (!proximoMarcado && f.data >= hoje) { li.classList.add("proximo"); proximoMarcado = true; }
      const fds = T.fds.includes(d.sem);
      li.innerHTML = `<time datetime="${f.data}"><b>${d.dia}</b>${d.mes}</time>
        <div><span class="nome">${nome(f.nome)}</span>
        <small>${d.sem}${fds ? T.calhaFds : ""} · ${T.ambito[f.facultativo ? "facultativo" : f.ambito]}</small></div>`;
      ol.appendChild(li);
    }
    const ul = $("r-pontes");
    ul.innerHTML = "";
    dados.pontes.forEach((p) => {
      const d = fmt(p.data);
      const li = document.createElement("li");
      li.innerHTML = `<time datetime="${p.data}"><b>${d.dia}</b>${d.mes}</time><div><span class="nome">${d.sem}</span><small>${T.porCausa} ${nomeTxt(p.feriado)}</small></div>`;
      ul.appendChild(li);
    });
    $("r-pontes-bloco").hidden = !dados.pontes.length;

    const cont = $("r-contagem");
    const anoAtual = hoje.slice(0, 4);
    const seguintes = [...(c.anos[anoAtual]?.feriados || []), ...(c.anos[Number(anoAtual) + 1]?.feriados || [])]
      .filter((f) => !f.facultativo && f.data >= hoje);
    cont.hidden = !seguintes.length;
    if (seguintes.length) {
      const p = seguintes[0];
      const dias = Math.round((new Date(p.data + "T00:00:00") - new Date(hoje + "T00:00:00")) / 864e5);
      const faltam = seguintes.filter((f) => f.data.startsWith(anoAtual)).length;
      cont.innerHTML = T.contagem(nomeTxt(p.nome), T.quando(dias), faltam, anoAtual);
    }
  }

  $("ano-ant").onclick = () => { ano--; desenhar(); };
  $("ano-seg").onclick = () => { ano++; desenhar(); };

  async function proximos() {
    const r = await fetch(raiz + "api/v1/municipais.json");
    const lista = (await r.json()).filter((x) => x.data >= hoje).slice(0, 8);
    $("proximos").innerHTML = lista.map((x) => {
      const d = fmt(x.data);
      return `<li><time datetime="${x.data}"><b>${d.dia}</b>${d.mes}</time><div><a href="#${x.id}">${x.concelho}</a><small>${x.nome}</small></div></li>`;
    }).join("");
  }

  window.addEventListener("hashchange", () => {
    const id = location.hash.slice(1);
    if (id && (!atual || atual.id !== id)) escolher(id);
  });

  (async () => {
    const r = await fetch(raiz + "api/v1/concelhos.json");
    concelhos = await r.json();
    $("estado").textContent = T.estado(concelhos.length);
    let guardado = null;
    try { guardado = localStorage.getItem("concelho"); } catch (_) {}
    const id = location.hash.slice(1) || guardado;
    if (id) escolher(id);
    proximos();
  })();
})();
