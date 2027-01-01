-- one spelling for each variety and market
CREATE OR REPLACE TABLE pattis_named AS
SELECT *,
  CASE
    WHEN VARIETY IN ('Royal Delicious', 'Royal', 'RD', 'Delicious') THEN 'Royal Delicious'
    WHEN VARIETY IN ('GS', 'Granny', 'Granny Smith') THEN 'Granny Smith'
    WHEN VARIETY IN ('Royal Gala', 'Gala', 'Galla') THEN 'Gala'
    WHEN VARIETY IN ('RG', 'Red Gold') THEN 'Red Gold'
    ELSE VARIETY
  END AS variety_clean,
  CASE
    WHEN MARKET IN ('Azadpur', 'Delhi Azadpur') THEN 'Azadpur'
    WHEN MARKET IN ('Bhattakufar', 'Shimla (Bhattakufar)') THEN 'Shimla (Bhattakufar)'
    ELSE MARKET
  END AS market_clean,
  CASE
    WHEN GRADE IN ('Extra Large', 'EL', 'XL') THEN 'EL'   -- client confirmed 25 Dec
    WHEN GRADE IN ('Large', 'L') THEN 'L'
    WHEN GRADE IN ('Medium', 'M') THEN 'M'
    WHEN GRADE IN ('Small', 'S') THEN 'S'
    WHEN GRADE IN ('Extra Small', 'ES') THEN 'ES'
    WHEN GRADE IN ('Pittu', 'Pitto') THEN 'Pittu'
    ELSE GRADE
  END AS grade_clean
FROM pattis;