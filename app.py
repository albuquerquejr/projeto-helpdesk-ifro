import os
from flask import Flask, redirect
from models import db
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from routes import init_routes

app = Flask(__name__)
CORS(app)

# Configurações - Aqui ele tenta ler o banco do Render; se não achar, usa o SQLite
database_url = os.environ.get('DATABASE_URL')
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = database_url or 'sqlite:///helpdesk.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'ifro-secret-token-2026' 

db.init_app(app)
jwt = JWTManager(app)

# Criar uma rota para o link principal não dar "Not Found"
@app.route('/')
def home():
    return "Servidor do Help Desk IFRO está online!"

with app.app_context():
    db.create_all()

init_routes(app)

if __name__ == '__main__':
    # Ajuste para rodar na porta correta do Render ou na 5000 localmente
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)