# Back-end - Agenda de Empreendedores Locais

API desenvolvida em Python com Flask para cadastrar, listar, buscar, editar e excluir empreendedores locais.

## Tecnologias utilizadas

- Python
- Flask
- SQLite
- Swagger / OpenAPI
- Flask-CORS

## Como executar

1. Crie e ative um ambiente virtual:

```bash
python -m venv venv
```

No Windows:

```bash
venv\Scripts\activate
```

No Linux/Mac:

```bash
source venv/bin/activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Execute o projeto:

```bash
python app.py
```

4. Acesse no navegador:

```text
http://127.0.0.1:5000
```

5. Documentação Swagger:

```text
http://127.0.0.1:5000/docs/
```

## Rotas principais

- `GET /` - Verifica se a API está funcionando
- `POST /empreendedores` - Cadastra um empreendedor
- `GET /empreendedores` - Lista todos os empreendedores
- `GET /empreendedores/<id>` - Busca empreendedor por ID
- `PUT /empreendedores/<id>` - Edita empreendedor
- `DELETE /empreendedores/<id>` - Remove empreendedor
- `GET /categorias` - Lista categorias sugeridas

## Banco de dados

O projeto utiliza SQLite com a tabela `empreendedores`.

Campos:

- id
- nome
- categoria
- descricao
- telefone
- instagram
- endereco
- data_cadastro
