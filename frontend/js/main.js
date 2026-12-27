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

const ANIMAIS = [...ANIMAIS_REAIS];

const grade = document.querySelector(".grade");
const modeloCard = document.querySelector("#modelo-card");

const LICENCAS_ACEITAS = ["CC0", "CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"];

function fotoValida(foto) {
  return Boolean(
    foto &&
    foto.url &&
    foto.autor &&
    urlSegura(foto.licencaUrl) &&
    urlSegura(foto.paginaUrl) &&
    typeof foto.licenca === "string" &&
    LICENCAS_ACEITAS.includes(foto.licenca.replace(/ \d\.\d$/, ""))
  );
}

function mostrarFoto(card, animal) {
  const credito = card.querySelector(".credito");

  if (!fotoValida(animal.foto)) {
    credito.textContent = "Crédito: pendente";
    return;
  }

  const { url, posicao, autor, licenca, cortada } = animal.foto;
  const imagem = document.createElement("img");
  imagem.src = url;
  imagem.alt = animal.nome;
  imagem.style.objectPosition = posicao;

  const pendente = card.querySelector(".foto-pendente");
  animal.fotoFalhou = false;
  imagem.addEventListener("error", () => {
    animal.fotoFalhou = true;
    imagem.replaceWith(pendente);
    credito.textContent = "Crédito: pendente";
  });

  pendente.replaceWith(imagem);
  credito.textContent = `Foto: ${autor} · ${licenca}${cortada ? " · cortada" : ""}`;
}

function criarCard(animal) {
  const card = modeloCard.content.firstElementChild.cloneNode(true);

  card.dataset.id = animal.id;
  card.dataset.grupo = animal.grupo;
  card.dataset.bioma = animal.bioma;

  card.querySelector(".nome").textContent = animal.nome;
  card.querySelector(".nome-cientifico").textContent = animal.nomeCientifico;
  card.querySelector(".grupo").textContent = NOMES_GRUPOS[animal.grupo];
  card.querySelector(".bioma").textContent = NOMES_BIOMAS[animal.bioma];
  card.querySelector(".card-abrir").setAttribute("aria-label", `Abrir ficha de ${animal.nome}`);
  mostrarFoto(card, animal);

  return card;
}

function mostrarCards(lista) {
  grade.replaceChildren(); 
  for (const animal of lista) {
    grade.append(criarCard(animal));
  }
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
    ["brasil", "Ocorre no Brasil"],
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
  return (animal.locais ?? []).filter(temFonte);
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
    .replace(/-/g, " ")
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

  const [atual, proxima] = camadas;
  atual.classList.remove("visivel");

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
  fecharDestaque();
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

let cardDestacado = null;

function destacarCard(card) {
  fecharDestaque();
  cardDestacado = card;
  card.classList.add("em-destaque");
  grade.classList.add("com-destaque");

  const animal = ANIMAIS.find((a) => a.id === Number(card.dataset.id));

  if (reduzirMovimento.matches) {
    abrirFicha(animal);
    return;
  }

  card.addEventListener("transitionend", function aoTerminarGiro(evento) {
    if (evento.target !== card || evento.propertyName !== "transform") return;
    card.removeEventListener("transitionend", aoTerminarGiro);
    if (cardDestacado === card) abrirFicha(animal);
  });
}

function fecharDestaque() {
  if (!cardDestacado) return;
  cardDestacado.classList.remove("em-destaque");
  grade.classList.remove("com-destaque");
  cardDestacado = null;
}

grade.addEventListener("click", (evento) => {
  const card = evento.target.closest(".card");
  if (!card) return;

  if (card === cardDestacado) {
    fecharDestaque();
  } else {
    destacarCard(card);
  }
});

document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") fecharDestaque();
});

const CAMPOS_FICHA = ["alimentacao", "tamanho", "peso", "ondeVive", "habitos", "conservacao", "curiosidade"];

const ficha = document.querySelector(".ficha");
const fichaVideo = ficha.querySelector("video");
const reduzirMovimento = window.matchMedia("(prefers-reduced-motion: reduce)");

function urlSegura(url) {
  return typeof url === "string" && (url.startsWith("https://") || url.startsWith("http://"));
}

function criarReferencia(fonte) {
  if (!urlSegura(fonte.url)) return document.createTextNode(fonte.nome);

  const link = document.createElement("a");
  link.href = fonte.url;
  link.textContent = fonte.nome;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function textoOndeVive(local) {
  return [
    `Continente: ${(local.continentes ?? []).join(", ")}`,
    `Região: ${local.regiao ?? ""}`,
    `Países: ${(local.paises ?? []).join(", ")}`,
  ].join("\n");
}

function preencherCampo(chave, campo) {
  const bloco = ficha.querySelector(`[data-campo="${chave}"]`);
  const valido = Boolean(campo && campo.texto && campo.fonte);

  bloco.hidden = !valido;
  if (!valido) return false;

  bloco.querySelector(".valor").textContent = campo.texto;
  bloco.querySelector(".fonte").replaceChildren("Fonte: ", criarReferencia(campo.fonte));
  return true;
}

function mostrarVideo(video) {
  const pendente = ficha.querySelector(".video-pendente");
  const credito = ficha.querySelector(".ficha-video figcaption");
  const valido = Boolean(
    video &&
    urlSegura(video.url) &&
    video.autor &&
    video.fonte &&
    LICENCAS_ACEITAS.includes(video.licenca)
  );

  fichaVideo.hidden = !valido;
  pendente.hidden = valido;

  if (!valido) {
    fichaVideo.removeAttribute("src");
    credito.replaceChildren();
    return;
  }

  fichaVideo.src = video.url;
  credito.replaceChildren(`Vídeo: ${video.autor} · ${video.licenca} · `, criarReferencia(video.fonte));
  if (!reduzirMovimento.matches) fichaVideo.play().catch(() => {});
}

function mostrarCreditoFoto(foto) {
  const credito = ficha.querySelector(".ficha-foto");
  const valida = fotoValida(foto);

  credito.hidden = !valida;
  if (!valida) {
    credito.replaceChildren();
    return;
  }

  credito.replaceChildren(
    "Foto do card: ",
    criarReferencia({ nome: foto.autor, url: foto.paginaUrl }),
    " · ",
    criarReferencia({ nome: foto.licenca, url: foto.licencaUrl }),
    foto.cortada ? " · foto cortada e redimensionada" : ""
  );
}

function formatarData(iso) {
  return new Date(`${iso}T12:00:00`).toLocaleDateString("pt-BR");
}

function abrirFicha(animal) {
  const dados = animal.ficha ?? {};

  ficha.querySelector(".ficha-aviso").hidden = !animal.exemplo;
  ficha.querySelector("#ficha-nome").textContent = animal.nome;
  ficha.querySelector(".ficha-cientifico").textContent = animal.nomeCientifico;
  ficha.querySelector(".ficha-classificacao").textContent =
    `${NOMES_GRUPOS[animal.grupo]} · ${NOMES_BIOMAS[animal.bioma]}`;

  mostrarVideo(dados.video);
  mostrarCreditoFoto(animal.fotoFalhou ? null : animal.foto);

  const campos = {
    ...dados,
    ondeVive: dados.ondeVive && {
      texto: textoOndeVive(dados.ondeVive),
      fonte: dados.ondeVive.fonte,
    },
  };

  let preenchidos = 0;
  for (const chave of CAMPOS_FICHA) {
    if (preencherCampo(chave, campos[chave])) preenchidos++;
  }
  ficha.querySelector(".ficha-em-preparo").hidden = preenchidos > 0;

  ficha.querySelector(".ficha-conferida").textContent = dados.conferidaEm
    ? `Ficha conferida em ${formatarData(dados.conferidaEm)}`
    : "Ficha ainda não conferida";

  ficha.showModal();
}

ficha.querySelector(".ficha-fechar").addEventListener("click", () => ficha.close());

ficha.addEventListener("click", (evento) => {
  if (evento.target === ficha) ficha.close();
});

ficha.addEventListener("close", () => {
  fichaVideo.pause();
  fecharDestaque();
});

atualizar();
