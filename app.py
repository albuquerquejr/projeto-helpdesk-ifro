from flask import Flask
from models import db
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from routes import init_routes

app = Flask(__name__)
CORS(app)

# Configurações
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///helpdesk.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'ifro-secret-token-2026' 

db.init_app(app)
jwt = JWTManager(app)

with app.app_context():
    db.create_all()

init_routes(app)

if __name__ == '__main__':
    app.run(debug=True)