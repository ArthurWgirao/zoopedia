const FONTE_EXEMPLO = { nome: "Fonte de exemplo", url: "https://example.org/" };
const FONTE_SEM_LINK = { nome: "Fonte de exemplo sem link", url: null };

const ANIMAIS_EXEMPLO = [
  {
    id: 1,
    exemplo: true,
    nome: "Exemplo 1",
    nomeCientifico: "Gênero espécie",
    grupo: "mamiferos",
    bioma: "savana",
    conservacao: { categoria: "NT", ano: null, fonte: FONTE_EXEMPLO },
    tipoAlimentacao: { valor: "carnivoro", percentualAnimal: 90, fonte: FONTE_EXEMPLO },
    paisesCompletos: true,
    locais: [
      { continente: "america-do-sul", regiao: "Região de exemplo", pais: "BR", fonte: FONTE_EXEMPLO },
      { continente: "america-central", regiao: null, pais: "MX", fonte: FONTE_EXEMPLO },
    ],
    ficha: {
      video: null,
      alimentacao: { texto: "Texto de exemplo sobre a alimentação.", fonte: FONTE_EXEMPLO },
      tamanho: { texto: "Texto de exemplo sobre o tamanho.", fonte: FONTE_EXEMPLO },
      peso: { texto: "Texto de exemplo sobre o peso.", fonte: FONTE_SEM_LINK },
      habitos: { texto: "Texto de exemplo sobre os hábitos.", fonte: FONTE_EXEMPLO },
      curiosidade: { texto: "Curiosidade de exemplo.", fonte: FONTE_EXEMPLO },
      conferidaEm: "2026-12-20",
    },
  },
  {
    id: 2,
    exemplo: true,
    nome: "Exemplo 2",
    nomeCientifico: "Gênero espécie",
    grupo: "aves",
    bioma: "floresta-tropical",
    conservacao: { categoria: "EN", ano: null, fonte: FONTE_EXEMPLO },
    tipoAlimentacao: { valor: "herbivoro", percentualAnimal: 5, fonte: FONTE_EXEMPLO },
    paisesCompletos: true,
    locais: [
      { continente: "africa", regiao: "Região de exemplo", pais: "KE", fonte: FONTE_EXEMPLO },
    ],
    ficha: {
      video: null,
      alimentacao: { texto: "Texto de exemplo sobre a alimentação.", fonte: FONTE_EXEMPLO },
      tamanho: { texto: "Texto de exemplo sobre o tamanho.", fonte: FONTE_EXEMPLO },
      peso: { texto: "Este campo não tem fonte, então não deve aparecer.", fonte: null },
      habitos: { texto: "Texto de exemplo sobre os hábitos.", fonte: FONTE_EXEMPLO },
      curiosidade: null,
      conferidaEm: null,
    },
  },
  { id: 3, exemplo: true, nome: "Exemplo 3", nomeCientifico: "Gênero espécie", grupo: "peixes", bioma: "recifes-de-coral", ficha: null },
  { id: 4, exemplo: true, nome: "Exemplo 4", nomeCientifico: "Gênero espécie", grupo: "repteis", bioma: "deserto", ficha: null },
  { id: 5, exemplo: true, nome: "Exemplo 5", nomeCientifico: "Gênero espécie", grupo: "anfibios", bioma: "agua-doce", ficha: null },
  { id: 6, exemplo: true, nome: "Exemplo 6", nomeCientifico: "Gênero espécie", grupo: "invertebrados", bioma: "oceano-aberto", ficha: null },
  { id: 7, exemplo: true, nome: "Exemplo 7", nomeCientifico: "Gênero espécie", grupo: "mamiferos", bioma: "tundra", ficha: null },
  { id: 8, exemplo: true, nome: "Exemplo 8", nomeCientifico: "Gênero espécie", grupo: "aves", bioma: "taiga", ficha: null },
];
