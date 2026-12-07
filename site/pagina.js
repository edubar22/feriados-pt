"use strict";
// Páginas de concelho: marca feriados passados, o próximo, e mostra quantos dias faltam.
(() => {
  const hoje = new Date();
  const iso = new Date(hoje.getTime() - hoje.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  let proximo = null;
  document.querySelectorAll("ol.ano li.f").forEach((li) => {
    const d = li.dataset.data;
    if (d < iso) li.classList.add("passado");
    else if (!proximo && !li.classList.contains("facultativo")) { proximo = li; li.classList.add("proximo"); }
  });
  const el = document.getElementById("contagem");
  if (!proximo || !el) return;
  const dias = Math.round((new Date(proximo.dataset.data + "T00:00:00") - new Date(iso + "T00:00:00")) / 864e5);
  const nome = proximo.querySelector(".nome").textContent;
  const quando = dias === 0 ? "é hoje" : dias === 1 ? "é amanhã" : `é daqui a ${dias} dias`;
  const ano = iso.slice(0, 4);
  const faltam = [...document.querySelectorAll("ol.ano li.f:not(.facultativo)")]
    .filter((li) => li.dataset.data >= iso && li.dataset.data.startsWith(ano)).length;
  el.innerHTML = `O próximo feriado, <strong>${nome}</strong>, ${quando}.` +
    (faltam ? ` Faltam ${faltam} feriado${faltam > 1 ? "s" : ""} este ano.` : "");
  el.hidden = false;
})();
