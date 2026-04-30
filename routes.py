from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User, Chamado

def init_routes(app):

    @app.route('/auth/register', methods=['POST'])
    def register():
        data = request.json
        if User.query.filter_by(username=data.get('username')).first():
            return jsonify({"erro": "Usuário já existe"}), 400
        novo_usuario = User(username=data.get('username'), role=data.get('role', 'comum'))
        novo_usuario.set_password(data.get('password'))
        db.session.add(novo_usuario)
        db.session.commit()
        return jsonify({"mensagem": "Conta criada com sucesso!"}), 201

    @app.route('/auth/login', methods=['POST'])
    def login():
        data = request.json
        usuario = User.query.filter_by(username=data.get('username')).first()
        if usuario and usuario.check_password(data.get('password')):
            token = create_access_token(identity=str(usuario.id), additional_claims={"role": usuario.role})
            return jsonify({"access_token": token}), 200
        return jsonify({"erro": "Credenciais inválidas"}), 401

    @app.route('/chamados', methods=['POST'])
    @jwt_required()
    def criar_chamado():
        user_id = get_jwt_identity()
        data = request.json
        novo_chamado = Chamado(titulo=data.get('titulo'), descricao=data.get('descricao'), user_id=user_id)
        db.session.add(novo_chamado)
        db.session.commit()
        return jsonify({"mensagem": "Chamado aberto com sucesso!"}), 201

    @app.route('/chamados', methods=['GET'])
    @jwt_required()
    def listar_chamados():
        user_id = get_jwt_identity()
        usuario = User.query.get(user_id)
        if usuario.role == 'admin':
            chamados = Chamado.query.all()
        else:
            chamados = Chamado.query.filter_by(user_id=user_id).all()
        return jsonify([{"id": c.id, "titulo": c.titulo, "status": c.status, "autor": c.autor.username} for c in chamados]), 200

    @app.route('/chamados/<int:id>', methods=['PUT'])
    @jwt_required()
    def editar_chamado(id):
        user_id = int(get_jwt_identity())
        usuario = User.query.get(user_id)
        chamado = Chamado.query.get_or_404(id)
        if usuario.role != 'admin' and chamado.user_id != user_id:
            return jsonify({"erro": "Acesso negado"}), 403
        data = request.json
        chamado.titulo = data.get('titulo', chamado.titulo)
        chamado.status = data.get('status', chamado.status)
        db.session.commit()
        return jsonify({"mensagem": "Atualizado com sucesso!"}), 200

    @app.route('/chamados/<int:id>', methods=['DELETE'])
    @jwt_required()
    def excluir_chamado(id):
        usuario = User.query.get(get_jwt_identity())
        if usuario.role != 'admin':
            return jsonify({"erro": "Apenas admins excluem"}), 403
        chamado = Chamado.query.get_or_404(id)
        db.session.delete(chamado)
        db.session.commit()
        return jsonify({"mensagem": "Excluído com sucesso!"}), 200