# Artesanatos da Eva — MVP

Sistema web mobile-first desenvolvido para auxiliar o microempreendimento **Artesanatos da Eva** no controle de encomendas sob medida, prazos de entrega, pagamentos (sinais e saldos) e estoque de materiais (linhas, fios e tecidos) com geração automática de lista de compras.

## Tecnologias Utilizadas
* **Linguagem:** Python 3.12
* **Framework Web:** Flask 3.0
* **Banco de Dados:** SQLite 3
* **Interface Responsiva:** HTML5, CSS3 e Bootstrap 5.3

## Estrutura Planejada do Projeto
* `app.py` — Rotas da aplicação, regras de negócio e autenticação
* `database.py` — Criação das tabelas (`Encomenda` e `Insumo`) e consultas parametrizadas
* `templates/` — Telas HTML responsivas com foco em acessibilidade (fontes ampliadas, alto contraste e botões de toque facilitado)
* `tests/` — Testes automatizados das regras de saldo e alerta de estoque mínimo

## Como executar localmente
1. Instale as dependências: `pip install -r requirements.txt`
2. Inicie a aplicação: `python app.py`
3. Execute os testes: `python -m unittest discover tests`
