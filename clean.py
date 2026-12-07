import duckdb

con = duckdb.connect("hopital.duckdb")

con.execute("""
CREATE OR REPLACE TABLE clean_sejours AS
WITH base AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY patient_nbr ORDER BY encounter_id) AS num_visite
    FROM raw_sejours
    -- on retire les patients décédés ou partis en soins palliatifs
    WHERE discharge_disposition_id NOT IN (11, 13, 14, 19, 20, 21)
)
SELECT
    encounter_id,
    patient_nbr,
    COALESCE(NULLIF(race, '?'), 'Inconnu')              AS race,
    gender,
    age,
    admission_type_id,
    discharge_disposition_id,
    admission_source_id,
    time_in_hospital,
    COALESCE(NULLIF(medical_specialty, '?'), 'Inconnu') AS medical_specialty,
    num_lab_procedures,
    num_procedures,
    num_medications,
    number_outpatient,
    number_emergency,
    number_inpatient,
    COALESCE(NULLIF(diag_1, '?'), 'Inconnu')            AS diag_1,
    COALESCE(NULLIF(diag_2, '?'), 'Inconnu')            AS diag_2,
    COALESCE(NULLIF(diag_3, '?'), 'Inconnu')            AS diag_3,
    number_diagnoses,
    COALESCE(max_glu_serum, 'Non testé')                AS max_glu_serum,
    COALESCE(A1Cresult, 'Non testé')                    AS A1Cresult,
    insulin,
    change,
    diabetesMed,
    CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END      AS readmis_30j
FROM base
WHERE num_visite = 1
""")

print(con.execute("SELECT COUNT(*) FROM clean_sejours").fetchone())
print(con.execute("SELECT readmis_30j, COUNT(*) FROM clean_sejours GROUP BY 1").fetchall())