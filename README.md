# Sistema de Chamados de Suporte (Help Desk) + QA

[![Testes Automatizados (Pytest)](https://github.com/mateush888132/Sistema-chamados/actions/workflows/tests.yml/badge.svg)](https://github.com/mateush888132/Sistema-chamados/actions/workflows/tests.yml)

**Demo online:** [https://sistema-chamados-helpdesk-th0c.onrender.com/chamados](https://sistema-chamados-helpdesk-th0c.onrender.com/chamados)

> **Nota sobre a demonstração:** Esta é uma demo pública hospedada no plano gratuito do Render. Por utilizar armazenamento efêmero, os dados cadastrados são resetados periodicamente e o banco é repopulado automaticamente com chamados de exemplo. Além disso, o primeiro acesso pode levar cerca de 40 a 60 segundos para acordar o serviço após períodos de inatividade.

Aplicação web desenvolvida em **Python**, **Flask** e **SQLite** para gerenciamento de chamados de suporte técnico, com foco prático em **Garantia da Qualidade (QA)**: planejamento de casos de teste manuais, registro e correção de bugs e automação de testes de regressão e E2E com **pytest** e **Playwright**.

---

## Funcionalidades

- **Abertura de chamados:** Cadastro com nome, e-mail, categoria (`Hardware`, `Software`, `Rede`, `Acesso/Senha`, `Outros`) e descrição, com validação de campos obrigatórios e formato de e-mail.
- **Classificação por prioridade:** Prioridade Baixa, Média, Alta ou Crítica, com badges visuais na listagem.
- **Dashboard de métricas:** Cards clicáveis com total de chamados, abertos, em atendimento e resolvidos.
- **Listagem ordenada:** Exibição dos chamados mais recentes primeiro, com identificador único, data/hora de criação e status atual.
- **Filtro por status:** Visualização segmentada entre `aberto`, `em atendimento` e `resolvido`.
- **Atualização de status:** Alteração rápida do andamento diretamente na listagem, preservando filtros e buscas ativos.
- **Busca combinada:** Pesquisa por número do chamado (`ID`) ou trecho do nome do solicitante, combinável com o filtro de status e prioridade.

---

## Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Framework Web:** Flask e Gunicorn
- **Banco de Dados:** SQLite (`sqlite3`)
- **Front-end:** HTML e CSS (`static/style.css`)
- **Testes Automatizados:** Pytest (`flask.test_client`) e Playwright (`pytest-playwright`)
- **Integração Contínua e Deploy:** GitHub Actions e Render
- **Controle de Versão:** Git e GitHub

---

## Estrutura do Projeto

```text
sistema-chamados/
├── .github/workflows/
│   └── tests.yml              # Pipeline de CI com jobs separados (unitário/integração e E2E)
├── static/
│   └── style.css              # Estilização responsiva
├── templates/
│   ├── lista_chamados.html   # Listagem, filtros, busca e alteração de status
│   └── novo_chamado.html     # Formulário de abertura de chamado
├── app.py                    # Rotas, regras de negócio e validações
├── database.py               # Conexão, criação da tabela e seed de demonstração no SQLite
├── test_app.py               # Suíte de testes unitários e de integração (14 testes)
├── test_e2e.py               # Suíte de testes E2E no navegador com Playwright (7 testes)
├── requirements.txt          # Dependências do projeto
└── README.md
```

---

## Como Executar Localmente

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/mateush888132/Sistema-chamados.git](https://github.com/mateush888132/Sistema-chamados.git)
   cd Sistema-chamados
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # Linux/macOS:
   source venv/bin/activate
   ```

3. **Instale as dependências e o navegador do Playwright:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

4. **Inicie a aplicação:**
   ```bash
   python app.py
   ```
   Acesse no navegador: `http://127.0.0.1:5000`

---

## Processo de QA e Testes Executados

### 1. Casos de Teste Manuais (Ciclo Inicial)

| ID | Cenário | Resultado Esperado | Resultado Obtido (1ª Execução) | Status Inicial | Pós-Correção |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CT-01** | Abrir chamado com dados válidos | Exibe mensagem de sucesso e salva com status `aberto`. | Chamado cadastrado e listado corretamente. | Passou | Passou |
| **CT-02** | Abrir chamado com campo vazio ou só espaços | Bloqueia envio e exibe mensagem de erro. | Bloqueou envio e exibiu erro. | Passou | Passou |
| **CT-03** | Abrir chamado com e-mail inválido (`teste123`) | Bloqueia envio e informa e-mail inválido. | Sistema permitiu o cadastro com e-mail inválido. | **Falhou (BUG-01)** | **Passou** |
| **CT-04** | Abrir chamado sem categoria | Bloqueia envio e exibe erro. | Bloqueou envio e exibiu erro. | Passou | Passou |
| **CT-05** | Filtrar chamados por status | Exibe apenas chamados do status selecionado. | Exibiu apenas os chamados filtrados. | Passou | Passou |
| **CT-06** | Alterar status com busca ativa | Atualiza status e mantém o termo buscado na tela. | Atualizou o status, mas limpou a busca aplicada. | **Falhou (BUG-02)** | **Passou** |
| **CT-07** | Buscar chamado inexistente | Exibe `"Nenhum chamado encontrado."` sem erro. | Exibiu mensagem amigável sem falhas. | Passou | Passou |
| **CT-08** | Navegação entre rotas (`/`, `/chamados`, `/novo`) | Navegação fluida entre listagem e abertura de chamado. | Rota `/` exibia texto estático e `/novo` não tinha link de retorno. | **Falhou (MELHORIA-01)** | **Passou** |

### 2. Bugs Encontrados e Corrigidos

- **BUG-01 (Validação de E-mail e Categoria no Backend):** O backend validava apenas se os campos não estavam vazios. Corrigido com validação via expressão regular (`re`) para formato de e-mail e verificação estrita na lista de categorias permitidas.
- **BUG-02 (Perda de Estado da Busca ao Atualizar Status):** Ao salvar um novo status, apenas o filtro de status era reenviado no redirecionamento. Corrigido incluindo o parâmetro `busca` no formulário de ação e na rota `mudar_status`.
- **BUG-03 (Duplicação Visual na Coluna Ação — Regressão):** Durante a correção do BUG-02, um formulário duplicado permaneceu na célula da tabela, exibindo dois seletores por linha. Identificado em inspeção visual e corrigido antes da entrega.
- **MELHORIA-01 (Fluxo de Navegação):** Rota raiz `/` configurada para redirecionar automaticamente para `/chamados` e inclusão de link de retorno na tela `/novo`.

### 3. Testes Automatizados (`pytest` + `Playwright`)

Para evitar regressões a cada alteração no código, foram implementados **21 testes automatizados** utilizando banco SQLite temporário isolado, executados automaticamente em jobs separados pelo GitHub Actions a cada push:

- **Testes unitários e de integração (`test_app.py` — 14 testes):**
  ```bash
  python -m pytest test_app.py -v
  ```
  Cobre redirecionamento da rota raiz, abertura de chamados válidos (incluindo prioridade crítica), bloqueio de campos vazios, e-mail inválido e prioridade inválida, filtros por status e prioridade, busca por texto/ID e sem resultados, preservação da busca ao atualizar o status, integridade dos cards de métricas e casos de borda (descrição longa, escape de caracteres especiais/HTML e atualização em chamado inexistente).

- **Testes End-to-End no navegador (`test_e2e.py` — 7 testes):**
  ```bash
  python -m pytest test_e2e.py -v
  ```
  Executa os fluxos completos em navegador real (Chromium via Playwright) contra o servidor Flask: abertura e listagem de chamado, mensagens de erro em tela para campo vazio e e-mail inválido, filtros por status e prioridade, busca existente/inexistente, salvamento automático de status preservando busca ativa, consistência dos cards de métricas e bloqueio de prioridade adulterada no formulário.

---

## Autor

Desenvolvido por **Mateus Henrique** — Estudante de Análise e Desenvolvimento de Sistemas (Unisantos) em transição para a área de Tecnologia (QA / Suporte Técnico).