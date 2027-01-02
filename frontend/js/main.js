const NOMES_GRUPOS = {
  mamiferos: "Mamíferos",
  aves: "Aves",
  peixes: "Peixes",
  repteis: "Répteis",
  anfibios: "Anfíbios",
  invertebrados: "Invertebrados",
};

const NOMES_BIOMAS = {
  "tundra": "Tundra",
  "taiga": "Taiga",
  "floresta-tropical": "Floresta tropical",
  "savana": "Savana",
  "deserto": "Deserto",
  "oceano-aberto": "Oceano aberto",
  "recifes-de-coral": "Recifes de coral",
  "agua-doce": "Água doce",
};

const COM_EXEMPLOS = new URLSearchParams(window.location.search).has("exemplos");
const ANIMAIS = [
  ...ANIMAIS_REAIS.map(juntarColeta),
  ...animaisSoDoBanco().map(juntarColeta),
  ...(COM_EXEMPLOS ? ANIMAIS_EXEMPLO : []),
];

function animaisSoDoBanco() {
  const escritos = new Set(ANIMAIS_REAIS.map((animal) => animal.nomeCientifico));
  return Object.entries(DADOS_COLETADOS)
    .filter(([nomeCientifico, { card }]) =>
      !escritos.has(nomeCientifico) && card?.nome && card.bioma && card.foto
    )
    .map(([nomeCientifico, { card }]) => ({ id: card.id, nomeCientifico }));
}

function juntarColeta(animal) {
  const coleta = DADOS_COLETADOS[animal.nomeCientifico];
  if (!coleta) return animal;

  const { conferidaEm, textos, card, ...dados } = coleta;
  return {
    ...animal,
    ...dados,
    ...card,
    id: animal.id,
    ficha: { ...animal.ficha, ...textos, conferidaEm },
  };
}

const grade = document.querySelector(".grade");
const modeloCard = document.querySelector("#modelo-card");

const reduzirMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");

const LICENCAS_ACEITAS = ["CC0", "CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"];

function urlSegura(url) {
  return typeof url === "string" && (url.startsWith("https://") || url.startsWith("http://"));
}

function licencaAceita(licenca) {
  return typeof licenca === "string" && LICENCAS_ACEITAS.includes(licenca.replace(/ \d\.\d$/, ""));
}

function midiaValida(midia) {
  return Boolean(
    midia &&
    midia.url &&
    midia.autor &&
    urlSegura(midia.licencaUrl) &&
    urlSegura(midia.paginaUrl) &&
    licencaAceita(midia.licenca)
  );
}

function criarFotoPendente() {
  return criarElemento("div", "foto-pendente", "Foto pendente");
}

function criarFoto(animal, posicao, aoFalhar = () => {}) {
  if (!midiaValida(animal.foto)) return criarFotoPendente();

  const imagem = document.createElement("img");
  imagem.alt = animal.nome;
  imagem.style.objectPosition = posicao;
  imagem.addEventListener("error", () => {
    imagem.replaceWith(criarFotoPendente());
    aoFalhar();
  });
  imagem.src = animal.foto.url;
  return imagem;
}

function criarCard(animal) {
  const card = modeloCard.content.firstElementChild.cloneNode(true);

  card.dataset.id = animal.id;
  card.querySelector(".nome").textContent = animal.nome;
  card.querySelector(".nome-cientifico").textContent = animal.nomeCientifico;
  card.querySelector(".card-info").textContent = `${NOMES_GRUPOS[animal.grupo]} · ${NOMES_BIOMAS[animal.bioma]}`;
  card.querySelector(".card-abrir").setAttribute("aria-label", `Abrir ficha de ${animal.nome}`);
  card.querySelector(".card-foto").replaceChildren(criarFoto(animal, animal.foto?.posicao));

  return card;
}

function mostrarCards(lista) {
  grade.replaceChildren(...lista.map(criarCard));
}

const OPCOES = {
  conservacao: [
    ["LC", "Pouco preocupante", "#60c659"],
    ["NT", "Quase ameaçada", "#cce226"],
    ["VU", "Vulnerável", "#f9e814"],
    ["EN", "Em perigo", "#fc7f3f"],
    ["CR", "Criticamente em perigo", "#d81e05"],
    ["DD", "Dados insuficientes", "#d1d1c6"],
    ["NE", "Não avaliado", "#ffffff"],
  ],
  alimentacao: [
    ["carnivoro", "Carnívoro"],
    ["herbivoro", "Herbívoro"],
    ["onivoro", "Onívoro"],
    ["insetivoro", "Insetívoro"],
    ["filtrador", "Filtrador"],
  ],
  local: [
    ["brasil", "Vive no Brasil"],
    ["africa", "África"],
    ["america-do-norte", "América do Norte"],
    ["america-central", "América Central"],
    ["america-do-sul", "América do Sul"],
    ["asia", "Ásia"],
    ["europa", "Europa"],
    ["oceania", "Oceania"],
    ["oceanos", "Oceanos"],
  ],
};

const filtros = {
  bioma: null,
  busca: "",
  grupo: new Set(),
  conservacao: new Set(),
  alimentacao: new Set(),
  local: new Set(),
};

const FILTROS_MULTIPLOS = ["grupo", "conservacao", "alimentacao", "local"];

function temFonte(dado) {
  return Boolean(dado && dado.fonte && dado.fonte.nome);
}

function locaisComFonte(animal) {
  return (animal.locais ?? []).filter((local) => temFonte(local) && local.presenca !== "incerta");
}

function valoresDoAnimal(animal, filtro) {
  if (filtro === "grupo") return [animal.grupo];
  if (filtro === "conservacao") return temFonte(animal.conservacao) ? [animal.conservacao.categoria] : [];
  if (filtro === "alimentacao") return temFonte(animal.tipoAlimentacao) ? [animal.tipoAlimentacao.valor] : [];

  return locaisComFonte(animal).flatMap((local) =>
    local.pais === "BR" ? [local.continente, "brasil"] : [local.continente]
  );
}

function normalizar(texto) {
  return texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[-\s]+/g, " ")
    .toLowerCase()
    .trim();
}

function animalPassa(animal, filtroIgnorado) {
  if (filtros.bioma && animal.bioma !== filtros.bioma) return false;

  for (const filtro of FILTROS_MULTIPLOS) {
    const marcados = filtros[filtro];
    if (filtro === filtroIgnorado || marcados.size === 0) continue;
    if (!valoresDoAnimal(animal, filtro).some((valor) => marcados.has(valor))) return false;
  }

  const termo = normalizar(filtros.busca);
  return !termo || normalizar(`${animal.nome} ${animal.nomeCientifico}`).includes(termo);
}

function criarElemento(tag, classe, texto = "") {
  const elemento = document.createElement(tag);
  elemento.className = classe;
  elemento.textContent = texto;
  return elemento;
}

function criarOpcoes(filtro) {
  const lista = document.querySelector(`[data-opcoes="${filtro}"]`);

  for (const [valor, nome, cor] of OPCOES[filtro]) {
    const botao = criarElemento("button", "");
    botao.type = "button";
    botao.dataset.filtro = filtro;
    botao.dataset.valor = valor;
    botao.append(criarElemento("span", "caixinha"));

    if (cor) {
      const amostra = criarElemento("span", "cor-iucn");
      amostra.style.background = cor;
      botao.append(amostra);
    }

    botao.append(criarElemento("span", "rotulo", nome), criarElemento("span", "contagem"));
    lista.append(botao);
  }

  lista.querySelector(".sem-dados").hidden = ANIMAIS.some((animal) => valoresDoAnimal(animal, filtro).length > 0);
}

Object.keys(OPCOES).forEach(criarOpcoes);

const botoesBioma = document.querySelectorAll(".biomas button");
const botoesFiltro = document.querySelectorAll(".lateral [data-filtro]");
const botaoLimpar = document.querySelector(".limpar");
const campoBusca = document.querySelector("#busca");

function atualizarFiltros() {
  for (const botao of botoesBioma) {
    botao.setAttribute("aria-pressed", botao.dataset.bioma === filtros.bioma);
  }

  for (const filtro of FILTROS_MULTIPLOS) {
    const candidatos = ANIMAIS.filter((animal) => animalPassa(animal, filtro));
    const marcados = filtros[filtro];

    for (const botao of botoesFiltro) {
      if (botao.dataset.filtro !== filtro) continue;

      const { valor } = botao.dataset;
      const total = valor
        ? candidatos.filter((animal) => valoresDoAnimal(animal, filtro).includes(valor)).length
        : candidatos.length;
      const marcado = valor ? marcados.has(valor) : marcados.size === 0;

      botao.setAttribute("aria-pressed", marcado);
      botao.disabled = Boolean(valor) && total === 0 && !marcado;
      botao.querySelector(".contagem").textContent = total;
    }

    const lista = document.querySelector(`[data-opcoes="${filtro}"]`);
    if (lista) lista.parentElement.querySelector(".marcadas").textContent = marcados.size || "";
  }

  botaoLimpar.hidden = FILTROS_MULTIPLOS.every((filtro) => filtros[filtro].size === 0);
}

const camadas = [...document.querySelectorAll(".cenario img")];

function pintarBioma(bioma) {
  const raiz = document.documentElement;
  if ((raiz.dataset.bioma ?? null) === bioma) return;

  const proxima = camadas[1];
  for (const camada of camadas) {
    camada.onload = null;
    camada.classList.remove("visivel");
  }

  if (!bioma) {
    delete raiz.dataset.bioma;
    return;
  }

  raiz.dataset.bioma = bioma;
  proxima.onload = () => {
    if (raiz.dataset.bioma === bioma) proxima.classList.add("visivel");
  };
  proxima.src = `img/biomas/${bioma}.jpg`;
  camadas.reverse();
}

const mensagemVazia = document.querySelector(".vazio");

function atualizar() {
  pintarBioma(filtros.bioma);
  atualizarFiltros();

  const resultado = ANIMAIS.filter((animal) => animalPassa(animal));
  mostrarCards(resultado);
  mensagemVazia.hidden = resultado.length > 0;
}

function limparFiltros() {
  for (const filtro of FILTROS_MULTIPLOS) filtros[filtro].clear();
}

for (const botao of botoesBioma) {
  botao.addEventListener("click", () => {
    const { bioma } = botao.dataset;
    filtros.bioma = filtros.bioma === bioma ? null : bioma;
    atualizar();
  });
}

for (const botao of botoesFiltro) {
  botao.addEventListener("click", () => {
    const { filtro, valor } = botao.dataset;
    const marcados = filtros[filtro];

    if (!valor) marcados.clear();
    else if (marcados.has(valor)) marcados.delete(valor);
    else marcados.add(valor);

    atualizar();
  });
}

botaoLimpar.addEventListener("click", () => {
  limparFiltros();
  atualizar();
  botoesFiltro[0].focus({ preventScroll: true });
});

campoBusca.addEventListener("input", () => {
  filtros.busca = campoBusca.value;
  atualizar();
});

document.querySelector(".inicio").addEventListener("click", () => {
  limparFiltros();
  filtros.bioma = null;
  filtros.busca = "";
  campoBusca.value = "";
  atualizar();
  window.scrollTo({ top: 0, behavior: reduzirMovimento.matches ? "auto" : "smooth" });
});

if (window.matchMedia("(max-width: 820px)").matches) {
  document.querySelector(".filtro[open]").open = false;
}

const CAMPOS_TEXTO = {
  curiosidade: "curiosidade",
  habitos: "hábitos",
  alimentacao: "alimentação",
  tamanho: "tamanho",
  peso: "peso",
};

const CAMPOS_POPULACAO = {
  ondeVive: "Onde vive",
  tamanho: "Tamanho",
  alimentacao: "Alimentação",
};

const ORDEM_FONTES = [
  "nome comum",
  "bioma",
  "curiosidade",
  "hábitos",
  "onde vive",
  "alimentação",
  "tamanho",
  "peso",
  "conservação",
  "ano da avaliação",
  "conservação no Brasil",
  "subespécies e populações",
];

const ESCALA_IUCN = ["LC", "NT", "VU", "EN", "CR"];

const SITUACOES_BRASIL = {
  "nao_consta": "Não consta na lista oficial de espécies ameaçadas",
  "VU": "Vulnerável",
  "EN": "Em perigo",
  "CR": "Criticamente em perigo",
  "CR (PE)": "Criticamente em perigo (possivelmente extinta)",
  "EW": "Extinta na natureza",
  "EX": "Extinta",
  "RE": "Regionalmente extinta",
};

const ficha = document.querySelector(".ficha");
const fichaVideo = ficha.querySelector("video");
const fichaProgresso = ficha.querySelector(".ficha-progresso");
const nomesPaises = new Intl.DisplayNames("pt-BR", { type: "region" });
const juntarNomes = new Intl.ListFormat("pt-BR", { type: "conjunction" });

let cardAberto = null;
let emMovimento = false;

function criarLink(nome, url) {
  if (!urlSegura(url)) return document.createTextNode(nome);

  const link = document.createElement("a");
  link.href = url;
  link.textContent = nome;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function semRepetir(lista) {
  return [...new Set(lista.filter(Boolean))];
}

function nomeDaOpcao(filtro, valor) {
  return OPCOES[filtro].find(([codigo]) => codigo === valor)?.[1];
}

function preencherCampo(chave, conteudo) {
  const bloco = ficha.querySelector(`[data-campo="${chave}"]`);
  const partes = [conteudo].flat().filter(Boolean);
  bloco.hidden = partes.length === 0;
  bloco.querySelector(".valor").replaceChildren(...partes);
  return partes.length > 0;
}

function descreverDieta(dieta) {
  const nome = nomeDaOpcao("alimentacao", dieta.valor);
  const animal = dieta.percentualAnimal;
  if (animal == null || animal === 0 || animal === 100) return nome;

  const vegetal = 100 - animal;
  if (dieta.valor === "carnivoro") return `${nome}, com cerca de ${vegetal}% de origem vegetal`;
  if (dieta.valor === "herbivoro") return `${nome}, com cerca de ${animal}% de origem animal`;
  return `${nome}: cerca de ${animal}% de origem animal e ${vegetal}% vegetal`;
}

function descreverConservacaoBrasil({ situacao, lista, ano }) {
  return [
    SITUACOES_BRASIL[situacao],
    criarElemento("span", "detalhe", `Lista de ${ano}: ${lista}`),
    situacao === "nao_consta" && criarElemento("span", "detalhe", "Não é o mesmo que pouco preocupante"),
  ];
}

function preencherDados(animal) {
  const conferida = Boolean(animal.ficha?.conferidaEm);
  const dados = conferida ? animal.ficha : {};
  const locais = conferida ? locaisComFonte(animal) : [];
  const status = conferida && temFonte(animal.conservacao) ? animal.conservacao : null;
  const fontes = [];

  for (const [chave, assunto] of Object.entries(CAMPOS_TEXTO)) {
    const campo = temFonte(dados[chave]) ? dados[chave] : null;
    if (preencherCampo(chave, campo?.texto)) fontes.push([assunto, campo.fonte]);
  }

  if (conferida && temFonte(animal.tipoAlimentacao)) {
    preencherCampo("alimentacao", [
      criarElemento("span", "dieta", descreverDieta(animal.tipoAlimentacao)),
      temFonte(dados.alimentacao) && dados.alimentacao.texto,
    ]);
    fontes.push(["alimentação", animal.tipoAlimentacao.fonte]);
  }

  const continentes = semRepetir(locais.map((local) => nomeDaOpcao("local", local.continente)));
  const regioes = semRepetir(locais.map((local) => local.regiao));
  const paises = animal.paisesCompletos ? semRepetir(locais.map((local) => local.pais)) : [];
  const mostrarBrasil = !animal.paisesCompletos && locais.some((local) => local.pais === "BR");
  ficha.querySelector('[data-campo="continente"] dt').textContent =
    continentes.join() === "Oceanos" ? "Ambiente" : "Continente";
  const camposLocal = [
    preencherCampo("continente", juntarNomes.format(continentes)),
    preencherCampo("regiao", regioes.join("; ")),
    preencherCampo("brasil", mostrarBrasil && "Faz parte da fauna brasileira"),
    preencherCampo("paises", paises.map((pais) => criarElemento("span", "", nomesPaises.of(pais)))),
  ];
  ficha.querySelector(".ficha-local").hidden = !camposLocal.includes(true);
  for (const local of locais) fontes.push(["onde vive", local.fonte]);

  const ano = status?.fonteAno?.nome ? status.ano : null;
  const conservacao = [
    nomeDaOpcao("conservacao", status?.categoria),
    ano && criarElemento("span", "detalhe", `Avaliação de ${ano}`),
  ];
  if (preencherCampo("conservacao", conservacao)) fontes.push(["conservação", status.fonte]);
  if (ano) fontes.push(["ano da avaliação", status.fonteAno]);

  const escala = ficha.querySelector(".escala-iucn");
  escala.hidden = !ESCALA_IUCN.includes(status?.categoria);
  escala.replaceChildren(
    ...ESCALA_IUCN.map((nivel) => criarElemento("span", nivel === status?.categoria ? "atual" : ""))
  );

  const brasil = conferida && temFonte(animal.conservacaoBrasil) ? animal.conservacaoBrasil : null;
  if (preencherCampo("conservacao-brasil", brasil && descreverConservacaoBrasil(brasil))) {
    fontes.push(["conservação no Brasil", brasil.fonte]);
  }

  for (const fonte of preencherPopulacoes(conferida ? animal.populacoes : null)) {
    fontes.push(["subespécies e populações", fonte]);
  }

  ficha.querySelector(".ficha-em-preparo").hidden = fontes.length > 0;
  ficha.querySelector(".ficha-dados").hidden = fontes.length === 0;

  if (conferida) {
    if (animal.fontes?.nome) fontes.push(["nome comum", animal.fontes.nome]);
    if (animal.fontes?.bioma) fontes.push(["bioma", animal.fontes.bioma]);
  }
  mostrarFontes(fontes, dados.conferidaEm);
}

function criarMarcador(numero, fonte) {
  const marcador = criarElemento("sup", "marcador-fonte");
  marcador.append(criarLink(`[${numero}]`, fonte.url));
  marcador.querySelector("a")?.setAttribute("aria-label", `Fonte ${numero}: ${fonte.nome}`);
  return marcador;
}

function criarPopulacao(grupo, citar) {
  const campos = criarElemento("dl", "ficha-campos");
  for (const [chave, nome] of Object.entries(CAMPOS_POPULACAO)) {
    const conteudo = citar(grupo[chave]);
    if (conteudo.length === 0) continue;

    const valor = criarElemento("dd", "");
    valor.append(...conteudo);
    const campo = document.createElement("div");
    campo.append(criarElemento("dt", "", nome), valor);
    campos.append(campo);
  }

  const bloco = criarElemento("details", "populacao");
  bloco.append(criarElemento("summary", "", grupo.nome), campos);
  return bloco;
}

function preencherPopulacoes(populacoes) {
  const secao = ficha.querySelector(".ficha-populacoes");
  const fontes = [];

  const citar = (campo) => {
    if (!temFonte(campo)) return [];

    let posicao = fontes.findIndex((fonte) => chaveDaFonte(fonte) === chaveDaFonte(campo.fonte));
    if (posicao < 0) posicao = fontes.push(campo.fonte) - 1;
    return [campo.texto, criarMarcador(posicao + 1, campo.fonte)];
  };

  const partes = {
    ".populacoes-introducao": citar(populacoes?.introducao),
    ".populacoes-proposta": citar(populacoes?.propostaDeDivisao),
    ".populacoes-grupos": (populacoes?.grupos ?? []).map((grupo) => criarPopulacao(grupo, citar)),
  };
  for (const [seletor, conteudo] of Object.entries(partes)) {
    const bloco = secao.querySelector(seletor);
    bloco.hidden = conteudo.length === 0;
    bloco.replaceChildren(...conteudo);
  }

  secao.querySelector(".populacoes-fontes").replaceChildren(
    ...fontes.map((fonte) => {
      const item = document.createElement("li");
      item.append(criarLink(fonte.nome, fonte.url));
      return item;
    })
  );
  secao.hidden = fontes.length === 0;
  return fontes;
}

function chaveDaFonte(fonte) {
  return `${fonte.nome}|${fonte.url}`;
}

function mostrarFontes(fontes, conferidaEm) {
  const linha = ficha.querySelector(".ficha-conferida");
  const porFonte = new Map();
  const emOrdem = fontes.toSorted(
    ([a], [b]) => ORDEM_FONTES.indexOf(a) - ORDEM_FONTES.indexOf(b)
  );

  for (const [assunto, fonte] of emOrdem) {
    const chave = chaveDaFonte(fonte);
    if (!porFonte.has(chave)) porFonte.set(chave, { fonte, assuntos: new Set() });
    porFonte.get(chave).assuntos.add(assunto);
  }

  linha.hidden = porFonte.size === 0;
  linha.replaceChildren(`Ficha conferida em ${formatarData(conferidaEm)} · Fontes: `);
  [...porFonte.values()].forEach(({ fonte, assuntos }, posicao) => {
    linha.append(posicao ? "; " : "", criarLink(fonte.nome, fonte.url), ` (${[...assuntos].join(", ")})`);
  });
}

function formatarData(iso) {
  return iso ? new Date(`${iso}T12:00:00`).toLocaleDateString("pt-BR") : "";
}

function descreverAlteracoes({ cortada, redimensionada }) {
  const alteracoes = [cortada && "cortada", redimensionada && "redimensionada"].filter(Boolean);
  return alteracoes.length ? `, ${alteracoes.join(" e ")}` : "";
}

function mostrarCredito(seletor, tipo, midia) {
  const linha = ficha.querySelector(seletor);
  linha.hidden = !midiaValida(midia);
  if (linha.hidden) return;

  linha.replaceChildren(
    `${tipo}: `,
    criarLink(midia.autor, midia.paginaUrl),
    ", ",
    criarLink(midia.licenca, midia.licencaUrl),
    descreverAlteracoes(midia)
  );
}

function descarregarVideo() {
  fichaVideo.onerror = null;
  fichaVideo.pause();
  fichaVideo.removeAttribute("src");
  fichaVideo.load();
}

function mostrarMidia(animal) {
  descarregarVideo();
  const video = animal.ficha?.video;
  const temVideo = midiaValida(video) && urlSegura(video.url);

  ficha.querySelector(".ficha-foto").hidden = temVideo;
  for (const elemento of [fichaVideo, fichaProgresso, ficha.querySelector(".ficha-loop")]) {
    elemento.hidden = !temVideo;
  }

  mostrarCredito(".ficha-credito-video", "Vídeo", temVideo ? video : null);
  mostrarCredito(".ficha-credito-foto", "Foto", animal.foto);
  ficha.querySelector(".ficha-foto").replaceChildren(
    criarFoto(animal, animal.foto?.posicaoFicha, () => mostrarCredito(".ficha-credito-foto", "Foto", null))
  );

  fichaProgresso.style.width = "0";
  if (!temVideo) return;

  fichaVideo.onerror = () => mostrarMidia({ ...animal, ficha: { ...animal.ficha, video: null } });
  fichaVideo.src = video.url;
  if (!reduzirMovimento.matches) fichaVideo.play().catch(() => {});
}

function preencherFicha(animal) {
  ficha.querySelector(".ficha-aviso").hidden = !animal.exemplo;
  ficha.querySelector("#ficha-nome").textContent = animal.nome;
  ficha.querySelector(".ficha-cientifico").textContent = animal.nomeCientifico;
  ficha.querySelector(".ficha-grupo").textContent = NOMES_GRUPOS[animal.grupo];
  ficha.querySelector(".ficha-bioma").textContent = NOMES_BIOMAS[animal.bioma];
  mostrarMidia(animal);
  preencherDados(animal);
}

function posicaoDoCard(card) {
  const origem = card.getBoundingClientRect();
  const destino = ficha.getBoundingClientRect();
  const x = origem.left + origem.width / 2 - (destino.left + destino.width / 2);
  const y = origem.top + origem.height / 2 - (destino.top + destino.height / 2);
  const escala = `${origem.width / destino.width}, ${origem.height / destino.height}`;
  return `perspective(1600px) translate(-50%, -50%) translate(${x}px, ${y}px) scale(${escala})`;
}

function girar(quadros, opcoes, aoTerminar) {
  emMovimento = true;
  ficha.animate(quadros, opcoes).onfinish = () => {
    emMovimento = false;
    aoTerminar();
  };
}

function abrirFicha(card) {
  if (cardAberto || emMovimento) return;

  cardAberto = card;
  preencherFicha(ANIMAIS.find((animal) => animal.id === Number(card.dataset.id)));
  ficha.showModal();
  ficha.scrollTop = 0;

  const noCard = posicaoDoCard(card);
  ficha.classList.add("em-foco");
  card.style.visibility = "hidden";
  if (reduzirMovimento.matches) return;

  girar(
    [
      { transform: `${noCard} rotateY(0deg)`, opacity: 0.6 },
      { transform: "perspective(1600px) translate(-50%, -50%) rotateY(360deg)", opacity: 1 },
    ],
    { duration: 1500, easing: "cubic-bezier(.45,.05,.25,1)" },
    () => {}
  );
}

function fecharFicha() {
  if (!cardAberto || emMovimento) return;

  ficha.classList.remove("em-foco");
  if (reduzirMovimento.matches) {
    ficha.close();
    return;
  }

  girar(
    [
      { transform: "perspective(1600px) translate(-50%, -50%) rotateY(0deg)", opacity: 1 },
      { transform: `${posicaoDoCard(cardAberto)} rotateY(-360deg)`, opacity: 0.6 },
    ],
    { duration: 1200, easing: "cubic-bezier(.5,0,.35,1)", fill: "forwards" },
    () => ficha.close()
  );
}

grade.addEventListener("click", (evento) => {
  const card = evento.target.closest(".card");
  if (card) abrirFicha(card);
});

ficha.querySelector(".ficha-fechar").addEventListener("click", fecharFicha);

ficha.addEventListener("click", (evento) => {
  if (evento.target === ficha) fecharFicha();
});

document.addEventListener("keydown", (evento) => {
  if (evento.key !== "Escape" || !ficha.open) return;
  evento.preventDefault();
  fecharFicha();
});

ficha.addEventListener("cancel", (evento) => {
  evento.preventDefault();
  fecharFicha();
});

ficha.addEventListener("close", () => {
  for (const animacao of ficha.getAnimations()) animacao.cancel();
  ficha.classList.remove("em-foco");
  descarregarVideo();
  emMovimento = false;

  const card = cardAberto;
  cardAberto = null;
  card.style.visibility = "";
  card.querySelector(".card-abrir").focus({ preventScroll: true });
});

fichaVideo.addEventListener("timeupdate", () => {
  fichaProgresso.style.width = `${(fichaVideo.currentTime / fichaVideo.duration) * 100 || 0}%`;
});

atualizar();
