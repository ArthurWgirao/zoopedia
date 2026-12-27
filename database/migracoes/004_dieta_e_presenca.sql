BEGIN;

ALTER TABLE especies
  ADD COLUMN percentual_animal smallint
    CHECK (percentual_animal BETWEEN 0 AND 100),
  ADD CONSTRAINT percentual_com_tipo
    CHECK (percentual_animal IS NULL OR tipo_alimentacao IS NOT NULL);

ALTER TABLE locais
  ADD COLUMN presenca text NOT NULL DEFAULT 'atual'
    CHECK (presenca IN ('atual', 'incerta')),
  ADD CONSTRAINT local_sem_repetir
    UNIQUE NULLS NOT DISTINCT (especie_id, continente, regiao, pais_codigo);

COMMIT;
