import psycopg2
import os
from dotenv import load_dotenv

# O load_dotenv só vai carregar o arquivo .env se ele existir (no seu PC).
# No Render, ele não encontrará o arquivo e usará as variáveis do painel.
load_dotenv()


def get_connection():
    # 1. Tentativa prioritária: DATABASE_URL (Padrão do Neon/Render)
    # Essa URL já vem com host, user, password e SSL configurados.
    db_url = os.getenv("DATABASE_URL")

    try:
        if db_url:
            # Se houver uma URL completa, conectamos por ela
            return psycopg2.connect(db_url)

        # 2. Fallback: Conexão campo a campo (Para seu localhost)
        # Se não houver DATABASE_URL, ele tenta usar as variáveis separadas
        return psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            # Se o host for localhost, desativa SSL. Se não for, exige SSL.
            sslmode="disable" if os.getenv("DB_HOST") == "localhost" else "require"
        )
    except Exception as ex:
        print(f'Erro crítico na conexão com o banco: {ex}', flush=True)
        return None