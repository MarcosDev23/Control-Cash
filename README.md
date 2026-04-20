# ControlCash

Sistema web de controle financeiro desenvolvido com **Python + Flask**, focado em **organização de receitas, despesas, contas a pagar, contas a receber, metas financeiras, fechamentos mensais, indicadores e relatórios**.

O projeto foi construído com foco em portfólio, organização de código, regras de negócio reais e estrutura próxima de aplicações usadas em pequenas empresas e rotinas administrativas.

---

## Visão geral

O **ControlCash** é um sistema de gestão financeira que permite:

- cadastrar e organizar categorias financeiras
- registrar receitas e despesas manuais
- controlar contas a pagar
- controlar contas a receber
- acompanhar fluxo de caixa
- definir metas financeiras
- gerar relatórios
- visualizar indicadores
- controlar acesso por perfil de usuário

A proposta do projeto é demonstrar domínio de:

- backend web com Flask
- organização em blueprints
- modelagem com SQLAlchemy
- migrations com Flask-Migrate / Alembic
- autenticação e autorização
- validação de regras de negócio
- templates com Jinja2
- estrutura profissional para GitHub

---

## Funcionalidades

### 1. Autenticação de usuários
O sistema possui autenticação com login e logout, protegendo as áreas internas da aplicação.

#### Recursos:
- login com e-mail e senha
- logout seguro
- proteção de rotas com `login_required`
- controle de permissões por perfil
- mensagens de acesso negado
- páginas de erro personalizadas

---

### 2. Controle de acesso por perfil
O projeto implementa autorização por papéis, permitindo restringir funcionalidades conforme o tipo de usuário.

#### Perfis do sistema:
- **admin**
- **financeiro**
- **analista**
- **operador**
- **visualizador**

#### Exemplo de restrições:
- usuários sem permissão não podem criar ou excluir dados críticos
- exportações de relatório exigem permissão específica
- rotas administrativas são protegidas com decorator de permissão

---

### 3. Dashboard
Tela inicial com visão geral da situação financeira.

#### Pode incluir:
- resumo de receitas
- resumo de despesas
- saldo atual
- contas pendentes
- indicadores rápidos
- atalhos para áreas importantes do sistema

---

### 4. Categorias financeiras
Cadastro e manutenção das categorias usadas nos lançamentos.

#### Recursos:
- criar categoria
- editar categoria
- ativar/desativar categoria
- excluir categoria
- definição de tipo:
  - receita
  - despesa
  - ambos
- escolha de cor para organização visual

#### Regras:
- categorias inativas não devem ser usadas em novos cadastros
- categorias devem respeitar compatibilidade com o tipo da movimentação

---

### 5. Lançamentos manuais
Área para registrar receitas e despesas diretamente.

#### Recursos:
- criar lançamento manual
- editar lançamento
- excluir lançamento
- informar:
  - descrição
  - valor
  - data de lançamento
  - data de pagamento
  - categoria
  - status

#### Tipos:
- receita
- despesa

#### Status comuns:
- recebido
- pago
- pendente

---

### 6. Contas a pagar
Módulo específico para controle de obrigações financeiras futuras.

#### Recursos:
- cadastrar conta a pagar
- editar conta a pagar
- excluir conta a pagar
- controlar vencimento
- registrar fornecedor ou responsável
- acompanhar situação do pagamento

#### Regras de negócio:
- aceita apenas transações do tipo **despesa**
- origem da transação: **conta_pagar**
- categoria deve ser compatível com despesa
- rotas de edição/exclusão não aceitam outros tipos de transação por ID

---

### 7. Contas a receber
Módulo para controle de recebimentos pendentes.

#### Recursos:
- cadastrar conta a receber
- editar conta a receber
- excluir conta a receber
- definir vencimento
- registrar cliente ou origem
- acompanhar status do recebimento

#### Regras de negócio:
- aceita apenas transações do tipo **receita**
- origem da transação: **conta_receber**
- categoria deve ser compatível com receita
- rotas de edição/exclusão não aceitam outros tipos de transação por ID

---

### 8. Fluxo de caixa
Visualização consolidada das entradas e saídas financeiras.

#### Objetivos:
- facilitar acompanhamento do saldo
- compreender comportamento financeiro
- apoiar fechamento mensal
- ajudar análise operacional

---

### 9. Metas financeiras
Módulo para criação e acompanhamento de metas.

#### Recursos:
- criar meta
- editar meta
- ativar/desativar meta
- excluir meta
- acompanhar progresso

#### Exemplos:
- meta de faturamento
- meta de redução de despesas
- meta de reserva financeira

---

### 10. Fechamentos mensais
Área para consolidação financeira por período.

#### Recursos:
- registrar fechamento
- visualizar históricos
- excluir fechamento
- apoiar análises por mês

#### Utilidade:
- congelar visão de um período
- gerar base para comparações
- melhorar controle gerencial

---

### 11. Indicadores
Painel com métricas para apoio à análise financeira.

#### Exemplos de indicadores:
- total de receitas
- total de despesas
- saldo
- contas pendentes
- desempenho por período
- comparativos mensais

---

### 12. Relatórios
Módulo responsável por consolidar dados e permitir exportação.

#### Recursos:
- visualização de relatórios
- exportação para Excel
- exportação para PDF

#### Segurança:
- exportações protegidas por permissão
- acesso somente para perfis autorizados

---

### 13. Gestão de usuários
Área administrativa de usuários e perfis.

#### Recursos:
- cadastro de usuários
- edição de dados
- alteração de perfil
- ativação/desativação
- controle administrativo de acesso

---

## Regras de negócio implementadas

O projeto não é apenas um CRUD visual. Ele possui validações importantes de negócio.

### Principais regras:
- apenas usuários autorizados podem executar ações sensíveis
- contas a pagar aceitam somente `despesa + conta_pagar`
- contas a receber aceitam somente `receita + conta_receber`
- categorias precisam ser compatíveis com o tipo de lançamento
- categorias inativas não devem ser usadas em novos registros
- senhas não ficam hardcoded no código
- administrador não é criado com credenciais fixas
- variáveis sensíveis são carregadas por ambiente

---

## Tecnologias utilizadas

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-Migrate
- Flask-WTF
- SQLAlchemy
- Alembic

### Banco de dados
- SQLite

### Frontend
- HTML
- CSS
- Jinja2

### Testes
- Pytest

---

## Estrutura do projeto

```bash
controlcash/
├── app/
│   ├── content/
│   ├── extensions.py
│   ├── models/
│   │   ├── category.py
│   │   ├── financial_goal.py
│   │   ├── monthly_closing.py
│   │   ├── transaction.py
│   │   └── user.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── cashflow.py
│   │   ├── categories.py
│   │   ├── closings.py
│   │   ├── dashboard.py
│   │   ├── goals.py
│   │   ├── indicators.py
│   │   ├── payables.py
│   │   ├── receivables.py
│   │   ├── reports.py
│   │   ├── transactions.py
│   │   └── users.py
│   ├── security/
│   │   └── access.py
│   ├── services/
│   ├── templates/
│   ├── utils/
│   │   └── finance.py
│   └── __init__.py
├── instance/
├── migrations/
├── tests/
├── .env.example
├── .gitignore
├── config.py
├── requirements.txt
├── run.py
└── README.md
