"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const DIAS = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
  const MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  const base = new URL(".", location.href);
  const agora = new Date();
  const hoje = new Date(agora.getTime() - agora.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  const semAcentos = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  const fmt = (iso) => {
    const d = new Date(iso + "T12:00:00");
    return { dia: d.getDate(), mes: MESES[d.getMonth()], sem: DIAS[d.getDay()] };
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
    if (!res.length) sug.innerHTML = `<li class="vazio">Nenhum concelho com esse nome</li>`;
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
    const r = await fetch(`api/v1/concelhos/${id}.json`);
    atual = await r.json();
    if (!atual.anos[ano]) ano = Number(Object.keys(atual.anos).find((a) => a >= new Date().getFullYear()));
    desenhar();
  }

  function desenhar() {
    const c = atual;
    $("resultado").hidden = false;
    $("r-nome").textContent = c.nome;
    $("r-distrito").textContent = c.distrito === "Açores" ? "Região Autónoma dos Açores"
      : c.distrito === "Madeira" ? "Região Autónoma da Madeira"
      : c.distrito === "Porto" ? "Distrito do Porto" : c.distrito === "Guarda" ? "Distrito da Guarda"
      : "Distrito de " + c.distrito;
    $("r-ano").textContent = ano;
    const anos = Object.keys(c.anos).map(Number);
    $("ano-ant").disabled = ano <= Math.min(...anos);
    $("ano-seg").disabled = ano >= Math.max(...anos);

    const aviso = $("r-aviso");
    aviso.hidden = !c.verificar;
    if (c.verificar) aviso.innerHTML = `A data do feriado municipal está por confirmar. ${c.verificar} <a href="${$("link-erro").href}&concelho=${encodeURIComponent(c.nome)}">Sabe a data certa?</a>`;

    const urlIcs = new URL(`ics/${c.id}.ics`, base).href;
    const webcal = urlIcs.replace(/^https?:/, "webcal:");
    $("b-apple").href = webcal;
    $("b-google").href = "https://calendar.google.com/calendar/render?cid=" + encodeURIComponent(webcal);
    $("b-outlook").href = `https://outlook.live.com/calendar/0/addfromweb?url=${encodeURIComponent(urlIcs)}&name=${encodeURIComponent("Feriados " + c.nome)}`;
    $("b-ics").href = urlIcs;
    $("b-copiar").onclick = async () => {
      try { await navigator.clipboard.writeText(urlIcs); $("b-copiar").textContent = "Link copiado"; }
      catch (_) { prompt("Copie o link:", urlIcs); }
      setTimeout(() => ($("b-copiar").textContent = "Copiar link"), 2000);
    };

    $("r-pagina").href = `concelho/${c.id}/`;
    $("r-pagina").textContent = `Página de ${c.nome}, para partilhar`;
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
      const fds = ["sábado", "domingo"].includes(d.sem);
      li.innerHTML = `<time datetime="${f.data}"><b>${d.dia}</b>${d.mes}</time>
        <div><span class="nome">${f.nome}</span>
        <small>${d.sem}${fds ? " · calha ao fim de semana" : ""} · ${f.facultativo ? "facultativo" : f.ambito}</small></div>`;
      ol.appendChild(li);
    }
    const ul = $("r-pontes");
    ul.innerHTML = "";
    dados.pontes.forEach((p) => {
      const d = fmt(p.data);
      const li = document.createElement("li");
      li.innerHTML = `<time datetime="${p.data}"><b>${d.dia}</b>${d.mes}</time><div><span class="nome">${d.sem}</span><small>por causa de ${p.feriado}</small></div>`;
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
      const quando = dias === 0 ? "é hoje" : dias === 1 ? "é amanhã" : `é daqui a ${dias} dias`;
      const faltam = seguintes.filter((f) => f.data.startsWith(anoAtual)).length;
      cont.innerHTML = `O próximo feriado, <strong>${p.nome}</strong>, ${quando}.` +
        (faltam ? ` Faltam ${faltam} feriado${faltam > 1 ? "s" : ""} em ${anoAtual}.` : "");
    }
  }

  $("ano-ant").onclick = () => { ano--; desenhar(); };
  $("ano-seg").onclick = () => { ano++; desenhar(); };

  async function proximos() {
    const r = await fetch("api/v1/municipais.json");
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
    const r = await fetch("api/v1/concelhos.json");
    concelhos = await r.json();
    $("estado").textContent = `${concelhos.length} concelhos. Escreva para procurar.`;
    let guardado = null;
    try { guardado = localStorage.getItem("concelho"); } catch (_) {}
    const id = location.hash.slice(1) || guardado;
    if (id) escolher(id);
    proximos();
  })();
})();
