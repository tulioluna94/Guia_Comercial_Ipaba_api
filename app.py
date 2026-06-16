from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
from database import criar_banco, conectar

app = Flask(__name__)
CORS(app)

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs/"
}

swagger_template = {
    "info": {
        "title": "Guia Comercial de Ipaba",
        "description": "API para cadastro, consulta, edição e exclusão de empreendedores locais.",
        "version": "1.0.0"
    }
}

Swagger(app, config=swagger_config, template=swagger_template)
criar_banco()


@app.route("/")
def home():
    """
    Página inicial da API.
    ---
    responses:
      200:
        description: API funcionando.
    """
    return jsonify({"mensagem": "API Guia Comercial de Ipaba funcionando!"})


@app.route("/empreendedores", methods=["POST"])
def cadastrar_empreendedor():
    """
    Cadastra um novo empreendedor.
    ---
    tags:
      - Empreendedores
    parameters:
      - in: body
        name: empreendedor
        required: true
        schema:
          type: object
          required:
            - nome
            - categoria
            - telefone
          properties:
            nome:
              type: string
              example: "Padaria Nobre Sabor"
            categoria:
              type: string
              example: "Alimentação"
            descricao:
              type: string
              example: "Padaria artesanal com café da manhã."
            telefone:
              type: string
              example: "31999999999"
            instagram:
              type: string
              example: "padarianobresabor"
            endereco:
              type: string
              example: "Av Jose Rodrigues de Almeida, 527, Centro"
    responses:
      201:
        description: Empreendedor cadastrado com sucesso.
      400:
        description: Campos obrigatórios ausentes.
    """
    dados = request.get_json()

    if not dados:
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    nome = dados.get("nome")
    categoria = dados.get("categoria")
    telefone = dados.get("telefone")

    if not nome or not categoria or not telefone:
        return jsonify({"erro": "Nome, categoria e telefone são obrigatórios."}), 400

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        INSERT INTO empreendedores (nome, categoria, descricao, telefone, instagram, endereco)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        nome,
        categoria,
        dados.get("descricao", ""),
        telefone,
        dados.get("instagram", ""),
        dados.get("endereco", "")
    ))

    conexao.commit()
    novo_id = cursor.lastrowid
    conexao.close()

    return jsonify({"mensagem": "Empreendedor cadastrado com sucesso!", "id": novo_id}), 201


@app.route("/empreendedores", methods=["GET"])
def listar_empreendedores():
    """
    Lista todos os empreendedores cadastrados.
    ---
    tags:
      - Empreendedores
    responses:
      200:
        description: Lista de empreendedores.
    """
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM empreendedores ORDER BY data_cadastro DESC")
    registros = cursor.fetchall()
    conexao.close()

    empreendedores = [dict(registro) for registro in registros]

    return jsonify(empreendedores), 200


@app.route("/empreendedores/<int:id>", methods=["GET"])
def buscar_empreendedor(id):
    """
    Busca um empreendedor pelo ID.
    ---
    tags:
      - Empreendedores
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID do empreendedor.
    responses:
      200:
        description: Empreendedor encontrado.
      404:
        description: Empreendedor não encontrado.
    """
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM empreendedores WHERE id = ?", (id,))
    registro = cursor.fetchone()
    conexao.close()

    if registro is None:
        return jsonify({"erro": "Empreendedor não encontrado."}), 404

    return jsonify(dict(registro)), 200


@app.route("/empreendedores/<int:id>", methods=["PUT"])
def editar_empreendedor(id):
    """
    Edita os dados de um empreendedor.
    ---
    tags:
      - Empreendedores
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID do empreendedor.
      - in: body
        name: empreendedor
        schema:
          type: object
          properties:
            nome:
              type: string
            categoria:
              type: string
            descricao:
              type: string
            telefone:
              type: string
            instagram:
              type: string
            endereco:
              type: string
    responses:
      200:
        description: Empreendedor atualizado.
      404:
        description: Empreendedor não encontrado.
    """
    dados = request.get_json()

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM empreendedores WHERE id = ?", (id,))
    registro = cursor.fetchone()

    if registro is None:
        conexao.close()
        return jsonify({"erro": "Empreendedor não encontrado."}), 404

    registro = dict(registro)

    nome = dados.get("nome", registro["nome"])
    categoria = dados.get("categoria", registro["categoria"])
    descricao = dados.get("descricao", registro["descricao"])
    telefone = dados.get("telefone", registro["telefone"])
    instagram = dados.get("instagram", registro["instagram"])
    endereco = dados.get("endereco", registro["endereco"])

    cursor.execute("""
        UPDATE empreendedores
        SET nome = ?, categoria = ?, descricao = ?, telefone = ?, instagram = ?, endereco = ?
        WHERE id = ?
    """, (nome, categoria, descricao, telefone, instagram, endereco, id))

    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Empreendedor atualizado com sucesso!"}), 200


@app.route("/empreendedores/<int:id>", methods=["DELETE"])
def deletar_empreendedor(id):
    """
    Deleta um empreendedor.
    ---
    tags:
      - Empreendedores
    parameters:
      - name: id
        in: path
        type: integer
        required: true
        description: ID do empreendedor.
    responses:
      200:
        description: Empreendedor removido.
      404:
        description: Empreendedor não encontrado.
    """
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM empreendedores WHERE id = ?", (id,))
    registro = cursor.fetchone()

    if registro is None:
        conexao.close()
        return jsonify({"erro": "Empreendedor não encontrado."}), 404

    cursor.execute("DELETE FROM empreendedores WHERE id = ?", (id,))
    conexao.commit()
    conexao.close()

    return jsonify({"mensagem": "Empreendedor deletado com sucesso!"}), 200


@app.route("/categorias", methods=["GET"])
def listar_categorias():
    """
    Lista categorias sugeridas para cadastro.
    ---
    tags:
      - Categorias
    responses:
      200:
        description: Lista de categorias.
    """
    categorias = [
  
    "Alimentação",
    "Aluguel/Venda de Imóveis",
    "Automotivo",
    "Beleza",
    "Construção",
    "Educação",
    "Escritório de Advocacia",
    "Esporte",
    "Informática",
    "Moda",
    "Pet Shop",
    "Saúde",
    "Serviços Gerais",
    "Tecnologia",
    "Vendas de Produtos",
    "Outro"
    ] 
    return jsonify(categorias), 200


if __name__ == "__main__":
    app.run(debug=True)
