ALTER TABLE especies
  ADD COLUMN autoria text,
  ALTER COLUMN nome_comum DROP NOT NULL,
  ALTER COLUMN fonte_nome_comum_id DROP NOT NULL,
  ADD CONSTRAINT nome_comum_com_fonte
    CHECK ((nome_comum IS NULL) = (fonte_nome_comum_id IS NULL));
