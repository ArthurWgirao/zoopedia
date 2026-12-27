ALTER TABLE especies
  ADD COLUMN tipo_alimentacao text
    CHECK (tipo_alimentacao IN ('carnivoro', 'herbivoro', 'onivoro', 'insetivoro', 'filtrador')),
  ADD COLUMN fonte_alimentacao_id integer REFERENCES fontes (id),
  ADD CONSTRAINT alimentacao_com_fonte
    CHECK ((tipo_alimentacao IS NULL) = (fonte_alimentacao_id IS NULL));

ALTER TABLE locais
  ADD CONSTRAINT continente_valido
    CHECK (continente IN ('africa', 'america-do-norte', 'america-central', 'america-do-sul', 'asia', 'europa', 'oceania', 'oceanos'));
