-- Fonction utilisée par job_load_dwh (dates YYYYMMDD, parfois "20240122.0"). À exécuter une fois après 01_create_schema.sql.
CREATE OR REPLACE FUNCTION dwh.to_date8(t text) RETURNS date LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN NULLIF(t,'') IS NULL THEN NULL
                ELSE to_date(split_part(t,'.',1), 'YYYYMMDD') END
$$;
