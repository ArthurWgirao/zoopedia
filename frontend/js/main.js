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

mostrarCards(ANIMAIS_EXEMPLO);