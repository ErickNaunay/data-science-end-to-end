import duckdb

con = duckdb.connect("tienda.duckdb", read_only=True)
print(con.execute(open("consulta.sql").read()).df().to_string(index=False))
print("Monto en fct_ventas:", con.execute("SELECT round(sum(monto_neto), 2) FROM fct_ventas").fetchone()[0])
