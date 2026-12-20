CREATE TABLE fontes (
  id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nome         text NOT NULL,
  url          text CHECK (url ~ '^https?://'),
  tipo         text NOT NULL CHECK (tipo IN ('api', 'artigo', 'livro', 'site_institucional')),
  acessada_em  date NOT NULL DEFAULT current_date,
  UNIQUE (nome, url)
);

CREATE TABLE especies (
  id                   integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nome_cientifico      text NOT NULL UNIQUE,
  nome_comum           text NOT NULL,
  grupo                text NOT NULL CHECK (grupo IN ('mamiferos', 'aves', 'peixes', 'repteis', 'anfibios', 'invertebrados')),
  gbif_id              bigint UNIQUE,
  inaturalist_id       bigint UNIQUE,
  col_id               text UNIQUE,
  iucn_id              bigint UNIQUE,
  fonte_taxonomia_id   integer NOT NULL REFERENCES fontes (id),
  fonte_nome_comum_id  integer NOT NULL REFERENCES fontes (id),
  criada_em            timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE especie_biomas (
  especie_id  integer NOT NULL REFERENCES especies (id) ON DELETE CASCADE,
  bioma       text NOT NULL CHECK (bioma IN ('tundra', 'taiga', 'floresta-tropical', 'savana', 'deserto', 'oceano-aberto', 'recifes-de-coral', 'agua-doce')),
  principal   boolean NOT NULL DEFAULT false,
  fonte_id    integer NOT NULL REFERENCES fontes (id),
  PRIMARY KEY (especie_id, bioma)
);

CREATE UNIQUE INDEX um_bioma_principal_por_especie
  ON especie_biomas (especie_id)
  WHERE principal;

CREATE TABLE locais (
  id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  especie_id   integer NOT NULL REFERENCES especies (id) ON DELETE CASCADE,
  continente   text,
  regiao       text,
  pais_codigo  char(2) CHECK (pais_codigo ~ '^[A-Z]{2}$'),
  fonte_id     integer NOT NULL REFERENCES fontes (id),
  CHECK (continente IS NOT NULL OR regiao IS NOT NULL OR pais_codigo IS NOT NULL)
);

CREATE TABLE conservacao (
  especie_id     integer PRIMARY KEY REFERENCES especies (id) ON DELETE CASCADE,
  categoria      text NOT NULL CHECK (categoria IN ('EX', 'EW', 'CR', 'EN', 'VU', 'NT', 'LC', 'DD', 'NE')),
  ano_avaliacao  smallint,
  fonte_id       integer NOT NULL REFERENCES fontes (id)
);

CREATE TABLE midias (
  id                  integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  especie_id          integer NOT NULL REFERENCES especies (id) ON DELETE CASCADE,
  tipo                text NOT NULL CHECK (tipo IN ('foto', 'video')),
  url                 text NOT NULL UNIQUE CHECK (url ~ '^https://'),
  pagina_url          text NOT NULL CHECK (pagina_url ~ '^https://'),
  autor               text NOT NULL CHECK (length(trim(autor)) > 0),
  licenca             text NOT NULL CHECK (licenca IN ('CC0', 'CC BY', 'CC BY-SA', 'CC BY-NC', 'CC BY-NC-SA')),
  licenca_url         text NOT NULL CHECK (licenca_url ~ '^https://creativecommons\.org/'),
  especie_confirmada  boolean NOT NULL DEFAULT false,
  principal           boolean NOT NULL DEFAULT false,
  fonte_id            integer NOT NULL REFERENCES fontes (id)
);

CREATE UNIQUE INDEX uma_midia_principal_por_tipo
  ON midias (especie_id, tipo)
  WHERE principal;

CREATE TABLE fichas (
  id             integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  especie_id     integer NOT NULL UNIQUE REFERENCES especies (id) ON DELETE CASCADE,
  status         text NOT NULL DEFAULT 'rascunho' CHECK (status IN ('rascunho', 'conferido', 'publicado')),
  conferida_em   date,
  conferida_por  text,
  atualizada_em  timestamptz NOT NULL DEFAULT now(),
  CHECK (status = 'rascunho' OR (conferida_em IS NOT NULL AND conferida_por IS NOT NULL))
);

CREATE TABLE informacoes (
  id        integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  ficha_id  integer NOT NULL REFERENCES fichas (id) ON DELETE CASCADE,
  campo     text NOT NULL CHECK (campo IN ('alimentacao', 'tamanho', 'peso', 'habitos', 'curiosidade')),
  texto     text NOT NULL CHECK (length(trim(texto)) > 0),
  fonte_id  integer NOT NULL REFERENCES fontes (id),
  UNIQUE (ficha_id, campo)
);
