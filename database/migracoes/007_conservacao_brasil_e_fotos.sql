BEGIN;

CREATE TABLE conservacao_brasil (
  especie_id  integer PRIMARY KEY REFERENCES especies (id) ON DELETE CASCADE,
  situacao    text NOT NULL CHECK (situacao IN ('nao_consta', 'VU', 'EN', 'CR', 'CR (PE)', 'EW', 'EX', 'RE')),
  lista       text NOT NULL CHECK (length(trim(lista)) > 0),
  ano_lista   smallint NOT NULL,
  fonte_id    integer NOT NULL REFERENCES fontes (id)
);

ALTER TABLE midias
  ADD COLUMN arquivo text
    CHECK (arquivo ~ '^img/animais/[a-z0-9-]+\.jpg$'),
  ADD COLUMN licenca_versao text
    CHECK (licenca_versao ~ '^[0-9]\.[0-9]$'),
  ADD COLUMN cortada boolean NOT NULL DEFAULT false,
  ADD COLUMN redimensionada boolean NOT NULL DEFAULT false,
  ADD COLUMN posicao text NOT NULL DEFAULT '50% 50%',
  ADD COLUMN posicao_ficha text NOT NULL DEFAULT '50% 50%';

COMMIT;
