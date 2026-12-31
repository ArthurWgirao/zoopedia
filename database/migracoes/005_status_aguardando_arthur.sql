BEGIN;

ALTER TABLE fichas
  DROP CONSTRAINT fichas_status_check,
  ADD CONSTRAINT fichas_status_check
    CHECK (status IN ('rascunho', 'aguardando Arthur', 'conferido', 'publicado')),
  DROP CONSTRAINT fichas_check,
  ADD CONSTRAINT fichas_check
    CHECK (status IN ('rascunho', 'aguardando Arthur')
           OR (conferida_em IS NOT NULL AND conferida_por IS NOT NULL));

COMMIT;
