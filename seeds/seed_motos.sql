-- ============================================================
--  SEED: Catálogo Completo de Motos para Entregadores e Motoboys
--  Tabelas: motos_modelos + motos_versoes
--  Para rodar: psql -d gestao_motoca -U motoca -f seed_motos.sql
-- ============================================================

INSERT INTO motos_modelos (marca, modelo, cilindrada_cc, ativo) VALUES
  -- MOTTU / TVS
  ('Mottu', 'Sport 110i',           110, true),
  ('Mottu', 'Mottu-e (Elétrica)',     0, true),
  ('TVS', 'Sport 110i',             110, true),

  -- HONDA
  ('Honda', 'CG 160 Start',         160, true),
  ('Honda', 'CG 160 Fan',           160, true),
  ('Honda', 'CG 160 Titan',         160, true),
  ('Honda', 'CG 160 Cargo',         160, true),
  ('Honda', 'CG 150 Titan',         150, true),
  ('Honda', 'CG 150 Fan',           150, true),
  ('Honda', 'CG 125 Fan',           125, true),
  ('Honda', 'NXR 160 Bros',         160, true),
  ('Honda', 'NXR 150 Bros',         150, true),
  ('Honda', 'PCX 160',              160, true),
  ('Honda', 'PCX 150',              150, true),
  ('Honda', 'Elite 125',            125, true),
  ('Honda', 'CB 300F Twister',      300, true),
  ('Honda', 'CB 250F Twister',      250, true),
  ('Honda', 'CB 300R',              300, true),
  ('Honda', 'XRE 190',              190, true),
  ('Honda', 'Sahara 300',           300, true),
  ('Honda', 'Biz 125',              125, true),
  ('Honda', 'Pop 110i',             110, true),

  -- YAMAHA
  ('Yamaha', 'Factor 125',          125, true),
  ('Yamaha', 'Factor 150',          150, true),
  ('Yamaha', 'Fazer 150',           150, true),
  ('Yamaha', 'Crosser 150',         150, true),
  ('Yamaha', 'NMAX 160',            160, true),
  ('Yamaha', 'Fluo 125',            125, true),
  ('Yamaha', 'Fazer 250',           250, true),
  ('Yamaha', 'Lander 250',          250, true),
  ('Yamaha', 'YBR 125',             125, true),

  -- HAOJUE
  ('Haojue', 'DK 150',              150, true),
  ('Haojue', 'DK 160',              160, true),
  ('Haojue', 'Chopper 150',         150, true),
  ('Haojue', 'Lindy 125',           125, true),

  -- SHINERAY
  ('Shineray', 'Worker 125',        125, true),
  ('Shineray', 'Phoenix 125',       125, true),
  ('Shineray', 'Jet 125',           125, true),

  -- BAJAJ
  ('Bajaj', 'Dominar 160',          160, true),
  ('Bajaj', 'Dominar 200',          200, true),

  -- SUZUKI
  ('Suzuki', 'EN 125',              125, true),

  -- KASINSKI
  ('Kasinski', 'Mirage 150',        150, true),

  -- DAFRA
  ('Dafra', 'Speed 150',            150, true)

ON CONFLICT ON CONSTRAINT uq_motos_modelos_marca_modelo DO NOTHING;


-- ============================================================
--  VERSÕES (anos) por modelo com anos 2025 e 2026
-- ============================================================

INSERT INTO motos_versoes (moto_modelo_id, ano, tipo_combustivel, consumo_medio_km_l, capacidade_tanque_l, ativo)
SELECT m.id, v.ano, v.combustivel, v.consumo, v.tanque, true
FROM (VALUES
  -- Mottu Sport 110i
  ('Mottu', 'Sport 110i', 2020, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2021, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2022, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2023, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2024, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2025, 'GASOLINA', 65.0, 10.0),
  ('Mottu', 'Sport 110i', 2026, 'GASOLINA', 65.0, 10.0),

  -- Mottu-e Elétrica
  ('Mottu', 'Mottu-e (Elétrica)', 2022, 'ELETRICA', 50.0, 0.0),
  ('Mottu', 'Mottu-e (Elétrica)', 2023, 'ELETRICA', 50.0, 0.0),
  ('Mottu', 'Mottu-e (Elétrica)', 2024, 'ELETRICA', 50.0, 0.0),
  ('Mottu', 'Mottu-e (Elétrica)', 2025, 'ELETRICA', 50.0, 0.0),
  ('Mottu', 'Mottu-e (Elétrica)', 2026, 'ELETRICA', 50.0, 0.0),

  -- TVS Sport 110i
  ('TVS', 'Sport 110i', 2020, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2021, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2022, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2023, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2024, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2025, 'GASOLINA', 65.0, 10.0),
  ('TVS', 'Sport 110i', 2026, 'GASOLINA', 65.0, 10.0),

  -- Honda CG 160 Start (2016 a 2026)
  ('Honda', 'CG 160 Start', 2016, 'FLEX', 38.5, 13.0),
  ('Honda', 'CG 160 Start', 2017, 'FLEX', 38.5, 13.0),
  ('Honda', 'CG 160 Start', 2018, 'FLEX', 38.5, 13.0),
  ('Honda', 'CG 160 Start', 2019, 'FLEX', 38.5, 13.0),
  ('Honda', 'CG 160 Start', 2020, 'FLEX', 40.0, 13.0),
  ('Honda', 'CG 160 Start', 2021, 'FLEX', 40.0, 13.0),
  ('Honda', 'CG 160 Start', 2022, 'FLEX', 40.0, 13.0),
  ('Honda', 'CG 160 Start', 2023, 'FLEX', 41.0, 13.0),
  ('Honda', 'CG 160 Start', 2024, 'FLEX', 41.0, 13.0),
  ('Honda', 'CG 160 Start', 2025, 'FLEX', 41.0, 13.0),
  ('Honda', 'CG 160 Start', 2026, 'FLEX', 41.0, 13.0),

  -- Honda CG 160 Fan (2016 a 2026)
  ('Honda', 'CG 160 Fan',  2016, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Fan',  2017, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Fan',  2018, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Fan',  2019, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Fan',  2020, 'FLEX', 37.5, 13.0),
  ('Honda', 'CG 160 Fan',  2021, 'FLEX', 37.5, 13.0),
  ('Honda', 'CG 160 Fan',  2022, 'FLEX', 37.5, 13.0),
  ('Honda', 'CG 160 Fan',  2023, 'FLEX', 38.0, 13.0),
  ('Honda', 'CG 160 Fan',  2024, 'FLEX', 38.0, 13.0),
  ('Honda', 'CG 160 Fan',  2025, 'FLEX', 38.0, 13.0),
  ('Honda', 'CG 160 Fan',  2026, 'FLEX', 38.0, 13.0),

  -- Honda CG 160 Titan (2016 a 2026)
  ('Honda', 'CG 160 Titan', 2016, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Titan', 2017, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Titan', 2018, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Titan', 2019, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Titan', 2020, 'FLEX', 36.5, 13.0),
  ('Honda', 'CG 160 Titan', 2021, 'FLEX', 36.5, 13.0),
  ('Honda', 'CG 160 Titan', 2022, 'FLEX', 36.5, 13.0),
  ('Honda', 'CG 160 Titan', 2023, 'FLEX', 37.0, 13.0),
  ('Honda', 'CG 160 Titan', 2024, 'FLEX', 37.0, 13.0),
  ('Honda', 'CG 160 Titan', 2025, 'FLEX', 37.0, 13.0),
  ('Honda', 'CG 160 Titan', 2026, 'FLEX', 37.0, 13.0),

  -- Honda CG 160 Cargo (2018 a 2026)
  ('Honda', 'CG 160 Cargo', 2018, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2019, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2020, 'FLEX', 35.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2021, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2022, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2023, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2024, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2025, 'FLEX', 36.0, 13.0),
  ('Honda', 'CG 160 Cargo', 2026, 'FLEX', 36.0, 13.0),

  -- Honda Biz 125 (2015 a 2026)
  ('Honda', 'Biz 125', 2015, 'FLEX', 42.0, 5.0),
  ('Honda', 'Biz 125', 2016, 'FLEX', 42.0, 5.0),
  ('Honda', 'Biz 125', 2017, 'FLEX', 42.0, 5.0),
  ('Honda', 'Biz 125', 2018, 'FLEX', 42.0, 5.0),
  ('Honda', 'Biz 125', 2019, 'FLEX', 43.0, 5.0),
  ('Honda', 'Biz 125', 2020, 'FLEX', 43.0, 5.0),
  ('Honda', 'Biz 125', 2021, 'FLEX', 43.0, 5.0),
  ('Honda', 'Biz 125', 2022, 'FLEX', 44.0, 5.0),
  ('Honda', 'Biz 125', 2023, 'FLEX', 44.0, 5.0),
  ('Honda', 'Biz 125', 2024, 'FLEX', 44.0, 5.0),
  ('Honda', 'Biz 125', 2025, 'FLEX', 45.0, 5.0),
  ('Honda', 'Biz 125', 2026, 'FLEX', 45.0, 5.0),

  -- Honda Pop 110i (2016 a 2026)
  ('Honda', 'Pop 110i', 2016, 'FLEX', 45.0, 4.2),
  ('Honda', 'Pop 110i', 2017, 'FLEX', 45.0, 4.2),
  ('Honda', 'Pop 110i', 2018, 'FLEX', 45.0, 4.2),
  ('Honda', 'Pop 110i', 2019, 'FLEX', 46.0, 4.2),
  ('Honda', 'Pop 110i', 2020, 'FLEX', 46.0, 4.2),
  ('Honda', 'Pop 110i', 2021, 'FLEX', 46.0, 4.2),
  ('Honda', 'Pop 110i', 2022, 'FLEX', 47.0, 4.2),
  ('Honda', 'Pop 110i', 2023, 'FLEX', 47.0, 4.2),
  ('Honda', 'Pop 110i', 2024, 'FLEX', 47.0, 4.2),
  ('Honda', 'Pop 110i', 2025, 'FLEX', 48.0, 4.2),
  ('Honda', 'Pop 110i', 2026, 'FLEX', 48.0, 4.2),

  -- Yamaha Factor 125 (2016 a 2026)
  ('Yamaha', 'Factor 125', 2016, 'FLEX', 40.0, 12.0),
  ('Yamaha', 'Factor 125', 2017, 'FLEX', 40.0, 12.0),
  ('Yamaha', 'Factor 125', 2018, 'FLEX', 40.0, 12.0),
  ('Yamaha', 'Factor 125', 2019, 'FLEX', 40.5, 12.0),
  ('Yamaha', 'Factor 125', 2020, 'FLEX', 40.5, 12.0),
  ('Yamaha', 'Factor 125', 2021, 'FLEX', 40.5, 12.0),
  ('Yamaha', 'Factor 125', 2022, 'FLEX', 41.0, 12.0),
  ('Yamaha', 'Factor 125', 2023, 'FLEX', 41.0, 12.0),
  ('Yamaha', 'Factor 125', 2024, 'FLEX', 41.0, 12.0),
  ('Yamaha', 'Factor 125', 2025, 'FLEX', 41.0, 12.0),
  ('Yamaha', 'Factor 125', 2026, 'FLEX', 41.0, 12.0),

  -- Yamaha Factor 150 (2016 a 2026)
  ('Yamaha', 'Factor 150', 2016, 'FLEX', 38.0, 12.0),
  ('Yamaha', 'Factor 150', 2017, 'FLEX', 38.0, 12.0),
  ('Yamaha', 'Factor 150', 2018, 'FLEX', 38.0, 12.0),
  ('Yamaha', 'Factor 150', 2019, 'FLEX', 38.5, 12.0),
  ('Yamaha', 'Factor 150', 2020, 'FLEX', 38.5, 12.0),
  ('Yamaha', 'Factor 150', 2021, 'FLEX', 38.5, 12.0),
  ('Yamaha', 'Factor 150', 2022, 'FLEX', 39.0, 12.0),
  ('Yamaha', 'Factor 150', 2023, 'FLEX', 39.0, 12.0),
  ('Yamaha', 'Factor 150', 2024, 'FLEX', 39.0, 12.0),
  ('Yamaha', 'Factor 150', 2025, 'FLEX', 39.0, 12.0),
  ('Yamaha', 'Factor 150', 2026, 'FLEX', 39.0, 12.0),

  -- Yamaha Fazer 150 (2016 a 2026)
  ('Yamaha', 'Fazer 150', 2016, 'FLEX', 38.0, 15.2),
  ('Yamaha', 'Fazer 150', 2017, 'FLEX', 38.0, 15.2),
  ('Yamaha', 'Fazer 150', 2018, 'FLEX', 38.0, 15.2),
  ('Yamaha', 'Fazer 150', 2019, 'FLEX', 38.5, 15.2),
  ('Yamaha', 'Fazer 150', 2020, 'FLEX', 38.5, 15.2),
  ('Yamaha', 'Fazer 150', 2021, 'FLEX', 38.5, 15.2),
  ('Yamaha', 'Fazer 150', 2022, 'FLEX', 39.0, 15.2),
  ('Yamaha', 'Fazer 150', 2023, 'FLEX', 39.0, 15.2),
  ('Yamaha', 'Fazer 150', 2024, 'FLEX', 39.0, 15.2),
  ('Yamaha', 'Fazer 150', 2025, 'FLEX', 39.0, 15.2),
  ('Yamaha', 'Fazer 150', 2026, 'FLEX', 39.0, 15.2)

) AS v(marca, modelo, ano, combustivel, consumo, tanque)
JOIN motos_modelos m
  ON m.marca = v.marca AND m.modelo = v.modelo
ON CONFLICT ON CONSTRAINT uq_motos_versoes_modelo_ano DO NOTHING;
