# Sistema de Planejamento de Materiais

Sistema completo de planejamento e controle de materiais desenvolvido em Django com banco de dados SQLite.

## Funcionalidades

- **Gestão de Categorias**: Organização de materiais por categorias
- **Cadastro de Fornecedores**: Controle completo de fornecedores com dados de contato e endereço
- **Gestão de Materiais**: Cadastro de materiais com informações detalhadas, preços e controle de estoque
- **Controle de Estoque**: Sistema de movimentação com entrada, saída, ajuste e devolução
- **Requisições de Material**: Sistema completo de solicitação com workflow de aprovação
- **Dashboard**: Painel com estatísticas, alertas de estoque baixo e movimentações recentes
- **Interface Administrativa**: Django Admin totalmente configurado com filtros e buscas

## Modelos do Sistema

### Categoria
- Organização dos materiais em categorias
- Campos: nome, descrição, status ativo

### Fornecedor
- Cadastro completo de fornecedores
- Campos: nome, CNPJ, email, telefone, endereço completo, contato, observações

### Material
- Cadastro de materiais
- Campos: código, nome, descrição, categoria, unidade de medida, preço unitário
- Controle: estoque mínimo, estoque máximo, fornecedor principal
- Unidades suportadas: Unidade, Quilograma, Metro, Litro, Caixa, Pacote, M², M³

### Estoque
- Controle de movimentações de estoque
- Tipos de movimentação: Entrada, Saída, Ajuste, Devolução
- Rastreamento: usuário responsável, data, documento, observações

### Requisição de Material
- Sistema de solicitação de materiais
- Status: Rascunho, Pendente, Aprovada, Em Compra, Recebida, Cancelada
- Prioridades: Baixa, Média, Alta, Urgente
- Workflow com aprovação e rastreamento completo

### Item de Requisição
- Itens individuais de cada requisição
- Quantidade, preço unitário e cálculo automático de valores

## Tecnologias

- **Django 5.2.8**: Framework web Python
- **SQLite**: Banco de dados relacional
- **Python 3.11**: Linguagem de programação
- **Django Admin**: Interface administrativa

## Instalação

1. Clone o repositório:
```bash
git clone <repository-url>
cd altanaplandjango
```

2. Instale o Django:
```bash
pip3 install django
```

3. Execute as migrações:
```bash
python3 manage.py migrate
```

4. Crie um superusuário:
```bash
python3 create_superuser.py
```

## Executando o Sistema

1. Inicie o servidor de desenvolvimento:
```bash
python3 manage.py runserver
```

2. Acesse o sistema:
- Homepage: http://127.0.0.1:8000/
- Dashboard: http://127.0.0.1:8000/dashboard/
- Admin: http://127.0.0.1:8000/admin/

3. Credenciais padrão (criadas pelo script):
- Username: `admin`
- Password: `admin123`

## Estrutura do Projeto

```
altanaplandjango/
├── manage.py
├── create_superuser.py
├── db.sqlite3
├── material_planning/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── planning/
    ├── models.py          # Modelos do banco de dados
    ├── views.py           # Views da aplicação
    ├── admin.py           # Configuração do Django Admin
    ├── urls.py            # URLs do app
    └── templates/
        ├── planning/
        │   ├── base.html
        │   ├── home.html
        │   ├── dashboard.html
        │   ├── lista_materiais.html
        │   └── lista_requisicoes.html
        └── registration/
            └── login.html
```

## Configurações

- **Banco de Dados**: SQLite (db.sqlite3)
- **Idioma**: Português do Brasil (pt-br)
- **Timezone**: America/Sao_Paulo
- **Debug**: Habilitado (apenas para desenvolvimento)

## Interface Administrativa

O Django Admin está totalmente configurado com:
- Filtros por categoria, status, datas
- Busca em todos os modelos
- Campos customizados com cores e badges
- Inline editing para itens de requisição
- Autocomplete para seleção de materiais e fornecedores
- Cálculos automáticos de valores e estoques
- Alertas visuais para estoque baixo

## Próximas Melhorias

- Relatórios em PDF
- Gráficos e dashboards avançados
- Sistema de notificações por email
- API REST para integração
- Importação/exportação de dados
- Sistema de cotações de preços
- Histórico de preços dos materiais
- Multi-tenant para diferentes empresas

## Licença

Este projeto foi criado para fins educacionais e de demonstração.
