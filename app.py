from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, request, render_template
from psycopg2.extras import RealDictCursor

from wheater_service import buscar_clima_por_cidade, transformar_dados_clima

from database import get_connection

load_dotenv()

app = Flask(__name__)


# Removi a conexão global daqui para evitar que o app tente usar uma conexão fechada

@app.route('/', methods=['GET'])
def home():
    # Recebe o nome da cidade e a data, para verificar se existe no banco de dados

    data = datetime.now().strftime('%Y-%m-%d')
    cidade = request.args.get('cidade', '').strip()
    weather = None
    error = None

    # Se não houver cidade na URL, apenas renderiza a página
    if not cidade:
        return render_template("index.html", weather=weather, error=error, cidade=cidade)

    # Inicializamos a variável da conexão como None
    conn = None

    try:
        # Abrindo a conexão DENTRO da rota para cada nova requisição
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        params = [cidade, data]
        sql = "SELECT * FROM historico_clima WHERE cidade = %s AND data = %s"

        cursor.execute(sql, params)
        cidade_db = cursor.fetchone()

        if not cidade_db:
            # print(result['data'])
            result = buscar_clima_por_cidade(cidade)
            dic_dados = result.get("data")
            print(dic_dados)
            print(dic_dados['previsao'][0]['temperatura_max'])
            print(dic_dados['previsao'][0]['temperatura_min'])
            params = [dic_dados["cidade"], dic_dados["data"], dic_dados["temperatura"], dic_dados["umidade"], dic_dados["precipitacao"], dic_dados["vento"], dic_dados['previsao'][0]['temperatura_max'],dic_dados['previsao'][0]['temperatura_min']]
            sql = "INSERT INTO historico_clima(cidade, data, temperatura, umidade, vento, precipitacao,temp_min,temp_max) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            print(params)
            cursor.execute(sql, params)

            conn.commit()
            cursor.close()




            if result.get("error"):
                error = result.get("message")
            else:
                weather = result.get("data")
        else:
            cursor.close()
            dados = {
                "source": "local_db",
                "data": cidade_db
            }
            weather = transformar_dados_clima(dados)

        return render_template(
            "index.html",
            weather=weather,
            error=error,
            cidade=cidade
        )
    except Exception as ex:
        print('erro---------', ex)
        return ({"error": "Erro interno no servidor"}), 500

    finally:
        # O fechamento da conexão agora acontece aqui, garantindo que o banco
        # não fique sobrecarregado e nem tente usar conexões mortas
        if conn:
            conn.close()


if __name__ == '__main__':
    app.run(debug=True)