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

const filtros = {
  bioma: null,
  grupo: null,
  busca: "",
};

function normalizar(texto) {
  return texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/-/g, " ")
    .toLowerCase()
    .trim();
}

function animalPassa(animal) {
  if (filtros.bioma && animal.bioma !== filtros.bioma) return false;
  if (filtros.grupo && animal.grupo !== filtros.grupo) return false;

  const termo = normalizar(filtros.busca);
  if (termo) {
    const texto = normalizar(animal.nome + " " + animal.nomeCientifico);
    if (!texto.includes(termo)) return false;
  }

  return true;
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

  const resultado = ANIMAIS.filter(animalPassa);
  mostrarCards(resultado);
  mensagemVazia.hidden = resultado.length > 0;
}

function configurarBotoes(seletor, chave) {
  const botoes = document.querySelectorAll(seletor);

  for (const botao of botoes) {
    botao.addEventListener("click", () => {
      const valor = botao.dataset[chave];

      filtros[chave] = filtros[chave] === valor ? null : valor;

      for (const b of botoes) {
        const ativo = b.dataset[chave] === filtros[chave];
        b.classList.toggle("ativo", ativo);
        b.setAttribute("aria-pressed", ativo);
      }

      atualizar();
    });
  }
}

configurarBotoes(".biomas button", "bioma");
configurarBotoes(".lateral button", "grupo");

const campoBusca = document.querySelector("#busca");

campoBusca.addEventListener("input", () => {
  filtros.busca = campoBusca.value;
  atualizar();
});

document.querySelector(".inicio").addEventListener("click", () => {
  filtros.bioma = null;
  filtros.grupo = null;
  filtros.busca = "";
  campoBusca.value = "";

  for (const botao of document.querySelectorAll("[aria-pressed]")) {
    botao.classList.remove("ativo");
    botao.setAttribute("aria-pressed", "false");
  }

  atualizar();
  window.scrollTo({ top: 0, behavior: reduzirMovimento.matches ? "auto" : "smooth" });
});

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
