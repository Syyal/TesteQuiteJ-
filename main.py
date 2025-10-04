from flask import Flask, jsonify
import pandas as pd
import zipfile
from pandasql import sqldf

with zipfile.ZipFile("dados.zip", "r") as zip_ref:
    zip_ref.extractall()

origem = pd.read_csv("origem-dados.csv", sep=",")
tipos = pd.read_csv("tipos.csv", sep=",")
#print(origem.to_string())

criticos = origem[origem["status"] == "CRITICO"]
criticos = criticos.sort_values("created_at")
criticos = criticos.merge(tipos, left_on="tipo", right_on="id", how="left")
criticos.rename(columns = {"nome" : "nome_tipo"}, inplace=True)
#print(criticos)

#Gerar arquivo insert-dados.sql
with open("insert-dados.sql", "w", encoding="utf-8") as f:
    for i, row in criticos.iterrows():
        sql = f"""
        INSERT INTO dados_finais (created_at, product_code, customer_code, status, tipo, nome_tipo) 
        VALUES ("{row["created_at"]}", "{row["product_code"]}', '{row["customer_code"]}', '{row["status"]}", {row["tipo"]}, '{row["nome_tipo"]}");
        """
        f.write(sql)

print("Arquivo insert-dados.sql gerado com sucesso!")

criticos["created_at"] = pd.to_datetime(criticos['created_at'])

query = """
SELECT DATE(created_at) AS dia, nome_tipo, COUNT(*) AS quantidade
FROM criticos
WHERE status = 'CRITICO'
GROUP BY DATE(created_at), nome_tipo
ORDER BY dia, nome_tipo
"""

itens_agr = sqldf(query)

print(itens_agr)

app = Flask(__name__)

#Rota para pegar tipo pelo ID
@app.route("/tipo/<int:tipo_id>", methods=["GET"])
def get_tipo(tipo_id):
    tipo = tipos[tipos['id'] == tipo_id]
    if not tipo.empty:
        return jsonify({
            "id": int(tipo.iloc[0]["id"]),
            "nome": tipo.iloc[0]["nome"]
        })
    else:
        return jsonify({"error": "Tipo não encontrado"}), 404

#Roda  a API
if __name__ == "__main__":
    app.run(debug=True)