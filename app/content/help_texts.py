HELP_CONTENT = {
    "dashboard": {
        "title": "Como funciona esta área",
        "subtitle": "Visão geral da situação financeira.",
        "objective": (
            "O Dashboard mostra um resumo rápido do desempenho financeiro do sistema. "
            "Ele reúne receitas, despesas, saldo, contas pendentes e o gráfico anual."
        ),
        "what_you_can_do": [
            "Acompanhar receitas e despesas do período atual",
            "Visualizar o saldo consolidado do mês",
            "Consultar contas a pagar e a receber pendentes",
            "Analisar o gráfico de movimentação anual"
        ],
        "impact": (
            "Tudo o que aparece aqui depende dos lançamentos, contas a pagar, contas a receber "
            "e datas informadas no sistema. Preenchimentos incorretos afetam diretamente o painel."
        ),
        "how_to_use": [
            "Cadastre categorias corretamente",
            "Adicione receitas, despesas, contas a pagar e contas a receber",
            "Atualize as datas de pagamento e recebimento",
            "Use o dashboard como leitura rápida, não como análise final detalhada"
        ],
        "important_rules": [
            "Receitas aumentam o saldo",
            "Despesas reduzem o saldo",
            "Contas pendentes e atrasadas mudam a leitura gerencial",
            "O gráfico anual ajuda a identificar tendência de crescimento ou queda"
        ]
    },
    "categories": {
        "title": "Como funcionam as categorias",
        "subtitle": "Organização da estrutura financeira do sistema.",
        "objective": (
            "As categorias servem para classificar os lançamentos e permitir relatórios, "
            "indicadores e metas mais precisos."
        ),
        "what_you_can_do": [
            "Criar categorias de receita",
            "Criar categorias de despesa",
            "Criar categorias do tipo ambos",
            "Editar, ativar, desativar e organizar categorias"
        ],
        "impact": (
            "Sem categorias bem definidas, os relatórios ficam genéricos e os indicadores "
            "por categoria perdem valor. Essa área afeta diretamente metas, relatórios e análises."
        ),
        "how_to_use": [
            "Cadastre categorias claras, como Vendas, Serviços, Aluguel e Marketing",
            "Use tipo receita para entradas",
            "Use tipo despesa para saídas",
            "Use tipo ambos apenas quando a categoria fizer sentido nos dois cenários"
        ],
        "important_rules": [
            "Categorias inativas não devem ser usadas em novos registros",
            "Nomes duplicados dificultam leitura do sistema",
            "Uma categoria bem definida melhora o fechamento mensal"
        ]
    },
    "transactions": {
        "title": "Como funcionam receitas e despesas",
        "subtitle": "Cadastro manual de movimentações financeiras.",
        "objective": (
            "Esta área registra lançamentos manuais que representam entradas e saídas do caixa "
            "da empresa, fora da área específica de contas a pagar e a receber."
        ),
        "what_you_can_do": [
            "Cadastrar receitas manuais",
            "Cadastrar despesas manuais",
            "Editar e excluir lançamentos",
            "Filtrar por tipo, categoria e período"
        ],
        "impact": (
            "Esses lançamentos afetam o dashboard, o fluxo de caixa, os relatórios e os indicadores. "
            "Uma data ou valor incorreto muda o resultado financeiro final."
        ),
        "how_to_use": [
            "Selecione o tipo correto: receita ou despesa",
            "Escolha uma categoria compatível",
            "Informe a data do lançamento",
            "Preencha vencimento e pagamento quando for necessário controlar prazo",
            "Use observações para registrar contexto do lançamento"
        ],
        "important_rules": [
            "A data de pagamento ou recebimento pode alterar o status automaticamente",
            "Valores devem refletir o valor real da operação",
            "Categorias corretas melhoram relatórios e metas"
        ]
    },
    "payables": {
        "title": "Como funcionam as contas a pagar",
        "subtitle": "Controle de obrigações financeiras da empresa.",
        "objective": (
            "Esta área registra contas futuras ou atuais que a empresa precisa pagar, "
            "como aluguel, internet, fornecedores e outras despesas programadas."
        ),
        "what_you_can_do": [
            "Cadastrar contas a pagar",
            "Controlar vencimentos",
            "Registrar data de pagamento",
            "Filtrar por status e período"
        ],
        "impact": (
            "Contas a pagar afetam o fluxo de caixa, o dashboard e os relatórios. "
            "Atrasos e pagamentos alteram a leitura financeira e o planejamento."
        ),
        "how_to_use": [
            "Cadastre a conta com descrição clara",
            "Informe vencimento corretamente",
            "Defina o fornecedor quando fizer sentido",
            "Preencha a data de pagamento quando a obrigação for quitada"
        ],
        "important_rules": [
            "Sem data de pagamento, a conta continua pendente ou atrasada",
            "Despesa vencida sem pagamento vira atraso automaticamente",
            "Essa área representa compromissos financeiros da empresa"
        ]
    },
    "receivables": {
        "title": "Como funcionam as contas a receber",
        "subtitle": "Controle de entradas futuras da empresa.",
        "objective": (
            "Esta área registra valores que a empresa ainda tem para receber, "
            "como vendas a prazo, contratos e cobranças futuras."
        ),
        "what_you_can_do": [
            "Cadastrar contas a receber",
            "Controlar vencimentos",
            "Registrar data de recebimento",
            "Filtrar por status e período"
        ],
        "impact": (
            "Contas a receber influenciam o planejamento financeiro e o fluxo de caixa. "
            "Recebimentos atrasados reduzem a previsibilidade das entradas."
        ),
        "how_to_use": [
            "Cadastre a cobrança com descrição clara",
            "Informe corretamente a data de vencimento",
            "Preencha o cliente quando necessário",
            "Atualize a data de recebimento assim que o valor entrar"
        ],
        "important_rules": [
            "Conta recebida muda de status automaticamente",
            "Conta vencida sem recebimento pode virar atraso",
            "Essa área ajuda a prever entradas futuras"
        ]
    },
    "cashflow": {
        "title": "Como funciona o fluxo de caixa",
        "subtitle": "Leitura consolidada da movimentação do período.",
        "objective": (
            "O fluxo de caixa mostra como o dinheiro entra e sai no tempo, com saldo acumulado "
            "por dia e resumo mensal das movimentações."
        ),
        "what_you_can_do": [
            "Selecionar mês e ano",
            "Visualizar entradas e saídas do período",
            "Acompanhar saldo acumulado diário",
            "Ler as movimentações consolidadas"
        ],
        "impact": (
            "Essa área é essencial para entender se a empresa mantém equilíbrio financeiro ao longo do mês. "
            "Ela é uma das leituras mais importantes do sistema."
        ),
        "how_to_use": [
            "Escolha o mês e o ano desejados",
            "Analise o total de entradas e saídas",
            "Observe o saldo acumulado por dia",
            "Verifique se existe concentração de gastos ou recebimentos em datas específicas"
        ],
        "important_rules": [
            "O sistema usa primeiro a data de pagamento/recebimento",
            "Se ela não existir, usa vencimento",
            "Se vencimento também não existir, usa a data de lançamento",
            "Datas corretas são fundamentais para um fluxo confiável"
        ]
    },
    "reports": {
        "title": "Como funcionam os relatórios",
        "subtitle": "Análise filtrada e exportação gerencial.",
        "objective": (
            "A área de relatórios permite filtrar movimentações e gerar uma leitura mensal "
            "mais detalhada, inclusive com exportação para Excel e PDF."
        ),
        "what_you_can_do": [
            "Filtrar por mês e ano",
            "Filtrar por tipo, origem, categoria e status",
            "Visualizar resumo financeiro",
            "Exportar os resultados"
        ],
        "impact": (
            "Os relatórios ajudam na tomada de decisão, auditoria, conferência de números "
            "e apresentação dos resultados para clientes ou gestores."
        ),
        "how_to_use": [
            "Selecione o período desejado",
            "Aplique filtros conforme a análise necessária",
            "Revise o resumo por categoria",
            "Exporte quando precisar compartilhar ou arquivar"
        ],
        "important_rules": [
            "Filtros alteram os totais exibidos",
            "Excel é útil para análise e edição",
            "PDF é útil para envio e apresentação formal"
        ]
    },
    "goals": {
        "title": "Como funcionam as metas",
        "subtitle": "Planejamento financeiro por categoria.",
        "objective": (
            "As metas definem valores esperados para receitas ou limites desejados para despesas "
            "em cada categoria e período."
        ),
        "what_you_can_do": [
            "Criar metas por mês e ano",
            "Definir metas por categoria",
            "Separar metas de receita e despesa",
            "Ativar, editar ou desativar metas"
        ],
        "impact": (
            "As metas alimentam os indicadores por categoria. Sem metas, o sistema mostra apenas "
            "o realizado, sem comparação com planejamento."
        ),
        "how_to_use": [
            "Escolha o mês e o ano da meta",
            "Selecione tipo receita ou despesa",
            "Escolha a categoria correspondente",
            "Defina um valor realista para acompanhamento"
        ],
        "important_rules": [
            "Meta de receita representa objetivo de alcançar ou superar valor",
            "Meta de despesa representa limite ideal de gasto",
            "Metas coerentes tornam os indicadores mais úteis"
        ]
    },
    "indicators": {
        "title": "Como funcionam os indicadores",
        "subtitle": "Comparativo entre meta e realizado.",
        "objective": (
            "Esta área compara o valor planejado com o valor realizado por categoria, "
            "ajudando a medir desempenho financeiro."
        ),
        "what_you_can_do": [
            "Comparar meta x realizado",
            "Analisar progresso percentual",
            "Identificar categorias acima, abaixo ou dentro do limite",
            "Visualizar gráfico comparativo"
        ],
        "impact": (
            "Os indicadores ajudam a transformar dados em decisão. Eles mostram onde a empresa "
            "está performando bem e onde precisa corrigir rota."
        ),
        "how_to_use": [
            "Cadastre metas primeiro",
            "Registre movimentações normalmente",
            "Abra os indicadores no período desejado",
            "Compare o realizado com a meta definida"
        ],
        "important_rules": [
            "Para receita, atingir ou superar a meta é positivo",
            "Para despesa, ficar dentro do limite é positivo",
            "Sem meta cadastrada, a categoria aparece sem comparação"
        ]
    },
    "closings": {
        "title": "Como funciona o fechamento mensal",
        "subtitle": "Registro consolidado do resultado de um período.",
        "objective": (
            "O fechamento mensal salva um retrato do desempenho financeiro do mês, "
            "registrando totais, saldo e quantidade de lançamentos."
        ),
        "what_you_can_do": [
            "Visualizar prévia do mês",
            "Salvar fechamento mensal",
            "Atualizar fechamento existente",
            "Consultar histórico de fechamentos"
        ],
        "impact": (
            "Essa área ajuda a transformar movimentações em histórico gerencial. "
            "Ela é útil para controle interno, conferência e acompanhamento evolutivo."
        ),
        "how_to_use": [
            "Selecione o mês e o ano",
            "Revise os números do período",
            "Adicione observações relevantes",
            "Salve o fechamento para manter histórico"
        ],
        "important_rules": [
            "O fechamento depende da qualidade dos lançamentos cadastrados",
            "Fechar um mês não substitui a conferência financeira",
            "É recomendado revisar contas pendentes antes de fechar"
        ]
    }
}