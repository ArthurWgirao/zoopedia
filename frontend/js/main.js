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

const grade = document.querySelector(".grade");
const modeloCard = document.querySelector("#modelo-card");

function criarCard(animal) {
  const card = modeloCard.content.firstElementChild.cloneNode(true);

  card.dataset.grupo = animal.grupo;
  card.dataset.bioma = animal.bioma;

  card.querySelector(".nome").textContent = animal.nome;
  card.querySelector(".nome-cientifico").textContent = animal.nomeCientifico;
  card.querySelector(".grupo").textContent = NOMES_GRUPOS[animal.grupo];
  card.querySelector(".bioma").textContent = NOMES_BIOMAS[animal.bioma];
  card.querySelector(".credito").textContent = animal.credito ?? "Crédito: pendente";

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

const mensagemVazia = document.querySelector(".vazio");

function atualizar() {
  fecharDestaque();
  const resultado = ANIMAIS_EXEMPLO.filter(animalPassa);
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

let cardDestacado = null;

function destacarCard(card) {
  fecharDestaque();
  cardDestacado = card;
  card.classList.add("em-destaque");
  grade.classList.add("com-destaque");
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

grade.addEventListener("keydown", (evento) => {
  if (evento.key !== "Enter" && evento.key !== " ") return;
  const card = evento.target.closest(".card");
  if (!card) return;

  evento.preventDefault();
  card.click();
});

document.addEventListener("keydown", (evento) => {
  if (evento.key === "Escape") fecharDestaque();
});

atualizar();
