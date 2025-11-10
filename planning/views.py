from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from .models import Material, RequisicaoMaterial, Estoque, Fornecedor, Categoria


def home(request):
    """View para a página inicial"""
    return render(request, 'planning/home.html')


@login_required
def dashboard(request):
    """Dashboard com estatísticas do sistema"""

    # Estatísticas gerais
    total_materiais = Material.objects.filter(ativo=True).count()
    total_fornecedores = Fornecedor.objects.filter(ativo=True).count()
    total_categorias = Categoria.objects.filter(ativo=True).count()

    # Requisições
    requisicoes_pendentes = RequisicaoMaterial.objects.filter(
        status='PENDENTE'
    ).count()

    requisicoes_urgentes = RequisicaoMaterial.objects.filter(
        prioridade='URGENTE',
        status__in=['PENDENTE', 'APROVADA', 'EM_COMPRA']
    ).count()

    # Materiais com estoque baixo
    materiais_estoque_baixo = []
    for material in Material.objects.filter(ativo=True):
        if material.abaixo_estoque_minimo():
            materiais_estoque_baixo.append({
                'material': material,
                'estoque_atual': material.estoque_atual(),
                'estoque_minimo': material.estoque_minimo
            })

    # Últimas movimentações de estoque
    ultimas_movimentacoes = Estoque.objects.all()[:10]

    # Últimas requisições
    ultimas_requisicoes = RequisicaoMaterial.objects.all()[:10]

    context = {
        'total_materiais': total_materiais,
        'total_fornecedores': total_fornecedores,
        'total_categorias': total_categorias,
        'requisicoes_pendentes': requisicoes_pendentes,
        'requisicoes_urgentes': requisicoes_urgentes,
        'materiais_estoque_baixo': materiais_estoque_baixo,
        'ultimas_movimentacoes': ultimas_movimentacoes,
        'ultimas_requisicoes': ultimas_requisicoes,
    }

    return render(request, 'planning/dashboard.html', context)


@login_required
def lista_materiais(request):
    """Lista todos os materiais"""
    materiais = Material.objects.filter(ativo=True).select_related(
        'categoria', 'fornecedor_principal'
    )

    # Filtro de busca
    search = request.GET.get('search', '')
    if search:
        materiais = materiais.filter(
            Q(codigo__icontains=search) |
            Q(nome__icontains=search) |
            Q(descricao__icontains=search)
        )

    context = {
        'materiais': materiais,
        'search': search
    }

    return render(request, 'planning/lista_materiais.html', context)


@login_required
def lista_requisicoes(request):
    """Lista todas as requisições"""
    requisicoes = RequisicaoMaterial.objects.all().select_related('solicitante')

    # Filtros
    status = request.GET.get('status', '')
    if status:
        requisicoes = requisicoes.filter(status=status)

    prioridade = request.GET.get('prioridade', '')
    if prioridade:
        requisicoes = requisicoes.filter(prioridade=prioridade)

    context = {
        'requisicoes': requisicoes,
        'status_choices': RequisicaoMaterial.STATUS_CHOICES,
        'prioridade_choices': RequisicaoMaterial.PRIORIDADE_CHOICES,
        'status_filtro': status,
        'prioridade_filtro': prioridade,
    }

    return render(request, 'planning/lista_requisicoes.html', context)
