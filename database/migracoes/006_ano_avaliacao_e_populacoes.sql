BEGIN;

ALTER TABLE conservacao
  ADD COLUMN fonte_ano_id integer REFERENCES fontes (id),
  ADD CONSTRAINT ano_com_fonte
    CHECK ((ano_avaliacao IS NULL) = (fonte_ano_id IS NULL));

CREATE TABLE populacoes (
  id        integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  ficha_id  integer NOT NULL REFERENCES fichas (id) ON DELETE CASCADE,
  ordem     smallint NOT NULL,
  nome      text CHECK (length(trim(nome)) > 0),
  campo     text NOT NULL CHECK (campo IN ('introducao', 'proposta_de_divisao', 'onde_vive', 'tamanho', 'alimentacao')),
  texto     text NOT NULL CHECK (length(trim(texto)) > 0),
  fonte_id  integer NOT NULL REFERENCES fontes (id),
  CHECK ((nome IS NULL) = (campo IN ('introducao', 'proposta_de_divisao'))),
  UNIQUE NULLS NOT DISTINCT (ficha_id, nome, campo)
);

COMMIT;
