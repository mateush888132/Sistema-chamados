markdown
# Sistema de Chamados de Suporte (Help Desk) + QA

[
github.com

badge.svg

](https://github.com/mateush888132/Sistema-chamados/actions/workflows/tests.yml)

Aplicação web desenvolvida em Python, Flask e SQLite para gerenciamento de chamados de suporte técnico, com foco prático em Garantia da Qualidade (QA): planejamento de casos de teste manuais, registro e correção de bugs, automação de testes de regressão com pytest e integração contínua com GitHub Actions.

Funcionalidades
Abertura de chamados: Cadastro com nome, e-mail, categoria (Hardware, Software, Rede, Acesso/Senha, Outros), prioridade e descrição, com validação de campos obrigatórios, formato de e-mail, categoria e prioridade.
Classificação por prioridade: Prioridade Baixa, Média, Alta ou Crítica, com badges visuais na listagem.
Dashboard de métricas: Cards clicáveis com total de chamados, abertos, em atendimento e resolvidos, calculados a partir dos dados reais do banco.
Listagem ordenada: Exibição dos chamados mais recentes primeiro, com identificador único, data/hora de criação e status atual.
Filtros combinados: Filtragem simultânea por status, prioridade e busca por ID ou trecho do nome do solicitante.
Atualização rápida de status: Alteração do andamento diretamente na listagem, preservando filtros e busca ativos.
Tecnologias Utilizadas
Linguagem: Python 3
Framework Web: Flask
Banco de Dados: SQLite (sqlite3)
Front-end: HTML (Jinja2) e CSS (static/style.css)
Testes Automatizados: Pytest (flask.test_client)
Integração Contínua: GitHub Actions
Controle de Versão: Git e GitHub
Estrutura do Projeto
text
Sistema-chamados/
├── .github/workflows/
│   └── tests.yml            # Pipeline de CI com pytest
├── static/
│   └── style.css            # Estilização responsiva
├── templates/
│   ├── lista_chamados.html  # Dashboard, filtros, busca e status
│   └── novo_chamado.html    # Formulário de abertura de chamado
├── app.py                   # Rotas, regras de negócio e validações
├── database.py              # Conexão e criação da tabela no SQLite
├── test_app.py              # Suíte de testes automatizados com pytest
├── requirements.txt         # Dependências do projeto
└── README.md
Como Executar Localmente
Clone o repositório:
bash
git clone https://github.com/mateush888132/Sistema-chamados.git
cd Sistema-chamados
Crie e ative o ambiente virtual:
bash
python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux/macOS:
source venv/bin/activate
Instale as dependências:
bash
pip install -r requirements.txt
Inicie a aplicação:
bash
python app.py
Acesse no navegador: http://127.0.0.1:5000
Processo de QA e Testes Executados
1. Casos de Teste Manuais (Ciclo Inicial)
ID	Cenário	Resultado Esperado	Resultado Obtido (1ª Execução)	Status Inicial	Pós-Correção
CT-01	Abrir chamado com dados válidos	Exibe mensagem de sucesso e salva com status Aberto.	Chamado cadastrado e listado corretamente.	Passou	Passou
CT-02	Abrir chamado com campo vazio ou só espaços	Bloqueia envio e exibe mensagem de erro.	Bloqueou envio e exibiu erro.	Passou	Passou
CT-03	Abrir chamado com e-mail inválido (teste123)	Bloqueia envio e informa e-mail inválido.	Sistema permitiu o cadastro com e-mail inválido.	Falhou (BUG-01)	Passou
CT-04	Abrir chamado sem categoria	Bloqueia envio e exibe erro.	Bloqueou envio e exibiu erro.	Passou	Passou
CT-05	Filtrar chamados por status	Exibe apenas chamados do status selecionado.	Exibiu apenas os chamados filtrados.	Passou	Passou
CT-06	Alterar status com busca ativa	Atualiza status e mantém o termo buscado na tela.	Atualizou o status, mas limpou a busca aplicada.	Falhou (BUG-02)	Passou
CT-07	Buscar chamado inexistente	Exibe "Nenhum chamado encontrado." sem erro.	Exibiu mensagem amigável sem falhas.	Passou	Passou
CT-08	Navegação entre rotas (/, /chamados, /novo)	Navegação fluida entre listagem e abertura de chamado.	Rota / exibia texto estático e /novo não tinha link de retorno.	Falhou (MELHORIA-01)	Passou
2. Bugs Encontrados e Corrigidos
BUG-01 (Validação de E-mail e Categoria no Backend): O backend validava apenas se os campos não estavam vazios. Corrigido com validação via expressão regular (re) para formato de e-mail e verificação estrita na lista de categorias permitidas.
BUG-02 (Perda de Estado da Busca ao Atualizar Status): Ao salvar um novo status, apenas o filtro de status era reenviado no redirecionamento. Corrigido incluindo o parâmetro busca no formulário de ação e na rota de atualização de status.
BUG-03 (Duplicação Visual na Coluna Ação — Regressão): Durante a correção do BUG-02, um formulário duplicado permaneceu na célula da tabela, exibindo dois seletores por linha. Identificado em inspeção visual e corrigido antes da entrega.
BUG-04 (Compatibilidade Windows x Linux): Templates com extensão .HTML causavam TemplateNotFound no runner Ubuntu do GitHub Actions. Corrigido padronizando para .html, além de ajustar o encoding do app.py para UTF-8 sem BOM.
MELHORIA-01 (Fluxo de Navegação): Rota raiz / configurada para redirecionar automaticamente para /chamados e inclusão de link de retorno na tela /novo.
3. Testes Automatizados (pytest) e CI
Para evitar regressões a cada alteração no código, foram implementados 11 testes automatizados em test_app.py, utilizando banco SQLite temporário isolado. A suíte cobre redirecionamento da rota raiz, abertura de chamado válido e com prioridade crítica, bloqueio de campos vazios, e-mail inválido e prioridade inválida, filtros por status e prioridade, busca por texto/ID e sem resultados, preservação da busca ao atualizar status e integridade dos contadores de métricas.

bash
python -m pytest -v
O GitHub Actions executa pytest -v automaticamente a cada push ou pull_request na branch main, em ambiente Ubuntu com Python 3.13.

Autor
Desenvolvido por Mateus Henrique — Estudante de Análise e Desenvolvimento de Sistemas (Unisantos) em transição para a área de Tecnologia (QA / Suporte Técnico).