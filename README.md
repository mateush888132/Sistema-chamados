# Sistema de Chamados de Suporte (Help Desk) + QA

Aplicação web desenvolvida em **Python**, **Flask** e **SQLite** para gerenciamento de chamados de suporte técnico, com foco prático em **Garantia da Qualidade (QA)**: planejamento de casos de teste manuais, registro e correção de bugs e automação de testes de regressão com **pytest**.

---

## Funcionalidades

- **Abertura de chamados:** Cadastro com nome, e-mail, categoria (`Hardware`, `Software`, `Rede`, `Acesso/Senha`, `Outros`) e descrição, com validação de campos obrigatórios e formato de e-mail.
- **Listagem ordenada:** Exibição dos chamados mais recentes primeiro, com identificador único, data/hora de criação e status atual.
- **Filtro por status:** Visualização segmentada entre `aberto`, `em atendimento` e `resolvido`.
- **Atualização de status:** Alteração rápida do andamento diretamente na listagem, preservando filtros e buscas ativos.
- **Busca combinada:** Pesquisa por número do chamado (`ID`) ou trecho do nome do solicitante, combinável com o filtro de status.

---

## Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Framework Web:** Flask
- **Banco de Dados:** SQLite (`sqlite3`)
- **Testes Automatizados:** Pytest (`flask.test_client`)
- **Controle de Versão:** Git e GitHub

---

## Estrutura do Projeto

```text
sistema-chamados/
├── templates/
│   ├── lista_chamados.html   # Listagem, filtros, busca e alteração de status
│   └── novo_chamado.html     # Formulário de abertura de chamado
├── app.py                    # Rotas, regras de negócio e validações
├── database.py               # Conexão e criação da tabela no SQLite
├── test_app.py               # Suíte de testes automatizados com pytest
├── requirements.txt          # Dependências do projeto
└── README.md