import sqlite3
import pandas as pd

conn = sqlite3.connect("project1.db")

def run(title, query):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)
    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))


run("Q1: GROUP BY + Aggregations - consumption by country/year/facility_type", """
    SELECT country, year, facility_type,
           SUM(water_usage_million_litres) AS total_water,
           SUM(electricity_usage_gwh) AS total_electricity
    FROM datacenter_usage
    GROUP BY country, year, facility_type
    ORDER BY total_water DESC
    LIMIT 10;
""")

run("Q2: Window Function - RANK countries by total water usage", """
    SELECT country,
           SUM(water_usage_million_litres) AS total_water,
           RANK() OVER (ORDER BY SUM(water_usage_million_litres) DESC) AS water_rank
    FROM datacenter_usage
    GROUP BY country
    ORDER BY water_rank
    LIMIT 10;
""")

run("Q3: Window Function - Running total of electricity usage over years (global)", """
    WITH yearly AS (
        SELECT year, SUM(electricity_usage_gwh) AS elec
        FROM datacenter_usage
        GROUP BY year
    )
    SELECT year, elec,
           SUM(elec) OVER (ORDER BY year) AS running_total_elec
    FROM yearly
    ORDER BY year;
""")

run("Q4: CTE - Multi-stage analysis (country totals -> global share)", """
    WITH country_totals AS (
        SELECT country, SUM(water_usage_million_litres) AS total_water
        FROM datacenter_usage
        GROUP BY country
    ),
    global_total AS (
        SELECT SUM(total_water) AS grand_total FROM country_totals
    )
    SELECT ct.country, ct.total_water,
           ROUND(ct.total_water * 100.0 / gt.grand_total, 2) AS pct_of_global
    FROM country_totals ct, global_total gt
    ORDER BY pct_of_global DESC
    LIMIT 10;
""")

run("Q5: LAG - Year-over-year electricity change per country", """
    WITH yearly AS (
        SELECT country, year, SUM(electricity_usage_gwh) AS elec
        FROM datacenter_usage
        GROUP BY country, year
    )
    SELECT country, year, elec,
           LAG(elec) OVER (PARTITION BY country ORDER BY year) AS prev_year_elec,
           ROUND((elec - LAG(elec) OVER (PARTITION BY country ORDER BY year)) * 100.0
                 / LAG(elec) OVER (PARTITION BY country ORDER BY year), 2) AS yoy_pct_change
    FROM yearly
    ORDER BY country, year
    LIMIT 20;
""")

run("Q6: LEAD - Compare current year to next year's water usage", """
    WITH yearly AS (
        SELECT country, year, SUM(water_usage_million_litres) AS water
        FROM datacenter_usage
        GROUP BY country, year
    )
    SELECT country, year, water,
           LEAD(water) OVER (PARTITION BY country ORDER BY year) AS next_year_water
    FROM yearly
    ORDER BY country, year
    LIMIT 20;
""")

run("Q7: CASE WHEN - Classify rows into consumption tiers", """
    SELECT country, year, facility_type, electricity_usage_gwh,
           CASE
               WHEN electricity_usage_gwh < 50 THEN 'Low'
               WHEN electricity_usage_gwh < 150 THEN 'Medium'
               WHEN electricity_usage_gwh < 300 THEN 'High'
               ELSE 'Very High'
           END AS consumption_tier
    FROM datacenter_usage
    ORDER BY electricity_usage_gwh DESC
    LIMIT 15;
""")

run("Q8: Correlated Subquery - Top facility_type per country by water usage", """
    SELECT d1.country, d1.facility_type,
           SUM(d1.water_usage_million_litres) AS total_water
    FROM datacenter_usage d1
    GROUP BY d1.country, d1.facility_type
    HAVING SUM(d1.water_usage_million_litres) = (
        SELECT MAX(sub_total)
        FROM (
            SELECT SUM(d2.water_usage_million_litres) AS sub_total
            FROM datacenter_usage d2
            WHERE d2.country = d1.country
            GROUP BY d2.facility_type
        )
    )
    ORDER BY total_water DESC
    LIMIT 10;
""")

run("Q9: Subquery - Countries above the global average water usage", """
    SELECT country, total_water
    FROM (
        SELECT country, SUM(water_usage_million_litres) AS total_water
        FROM datacenter_usage
        GROUP BY country
    )
    WHERE total_water > (
        SELECT AVG(total_water) FROM (
            SELECT SUM(water_usage_million_litres) AS total_water
            FROM datacenter_usage
            GROUP BY country
        )
    )
    ORDER BY total_water DESC;
""")

run("Q10: Ratio Calculation - Water usage per facility (efficiency ratio)", """
    SELECT country, year, facility_type,
           water_usage_million_litres,
           num_facilities,
           ROUND(water_usage_million_litres / NULLIF(num_facilities, 0), 3) AS water_per_facility
    FROM datacenter_usage
    ORDER BY water_per_facility DESC
    LIMIT 10;
""")

run("Q11: NTILE + PERCENT_RANK - Percentile benchmarking of countries", """
    WITH totals AS (
        SELECT country, SUM(electricity_usage_gwh) AS elec
        FROM datacenter_usage
        GROUP BY country
    )
    SELECT country, elec,
           NTILE(4) OVER (ORDER BY elec DESC) AS quartile,
           ROUND(PERCENT_RANK() OVER (ORDER BY elec), 3) AS percentile_rank
    FROM totals
    ORDER BY elec DESC;
""")

conn.close()
