# DoaFácil

MVP acadêmico de gestão comunitária de alimentos, alinhado ao ODS 2, meta 2.1.

## Funcionalidades atuais
- Login de demonstração com Argon2id e proteção CSRF.
- Estoque, pesquisa por nome e alertas de validade.
- Distribuição de um lote por operação, com baixa transacional.
- Histórico e alto contraste persistente no navegador.

## Tecnologias
Python 3.12, Flask, Jinja2, SQLAlchemy, SQLite, HTML, CSS e JavaScript.

## Executar localmente
```bash
python -m pip install -r requirements.txt
python run.py
```
Acesse http://127.0.0.1:5000. Defina uma senha de demonstração exclusiva e entre com demo@doafacil.local.

## Publicação em PythonAnywhere
Clone o repositório no diretório pessoal, crie um virtualenv Python 3.12 e instale requirements.txt. Execute python setup_cloud.py para configurar o banco e a chave secreta em ~/.doafacil, fora do Git. Crie uma aplicação Web com configuração manual Python 3.12, vincule o virtualenv e importe application de wsgi.py no arquivo WSGI da hospedagem. Ative HTTPS e recarregue a aplicação.

## Testes
```bash
python -m pip install coverage
python -m coverage run --source=app -m unittest discover -s tests -v
python -m coverage report -m
```

## Monitoramento
GET /health verifica a aplicação e uma consulta SQLite, retornando HTTP 200 quando disponível ou 503 em falha de conexão. Pode ser usado por um monitor HTTPS externo.

## Limitações
Versão de demonstração com dados fictícios. Ainda não adequada a dados pessoais reais: cadastros completos, RBAC, limitação de tentativas, revogação de sessão, backups operacionais e outras funcionalidades previstas permanecem pendentes. Não publique credenciais, segredos ou bancos de dados no GitHub. A avaliação comunitária real e os indicadores sociais ainda precisam ser medidos.
