from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Categoria, Fornecedor, Material, Estoque,
    RequisicaoMaterial, ItemRequisicao
)


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'ativo', 'criado_em']
    list_filter = ['ativo', 'criado_em']
    search_fields = ['nome', 'descricao']
    ordering = ['nome']


@admin.register(Fornecedor)
class FornecedorAdmin(admin.ModelAdmin):
    list_display = ['nome', 'cnpj', 'cidade', 'estado', 'telefone', 'ativo']
    list_filter = ['ativo', 'estado', 'cidade']
    search_fields = ['nome', 'cnpj', 'email', 'contato']
    ordering = ['nome']
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'cnpj', 'ativo')
        }),
        ('Contato', {
            'fields': ('email', 'telefone', 'contato')
        }),
        ('Endereço', {
            'fields': ('endereco', 'cidade', 'estado', 'cep')
        }),
        ('Observações', {
            'fields': ('observacoes',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = [
        'codigo', 'nome', 'categoria', 'unidade',
        'preco_unitario', 'estoque_minimo', 'fornecedor_principal',
        'status_estoque', 'ativo'
    ]
    list_filter = ['ativo', 'categoria', 'unidade']
    search_fields = ['codigo', 'nome', 'descricao']
    ordering = ['codigo']
    autocomplete_fields = ['fornecedor_principal']

    fieldsets = (
        ('Informações Básicas', {
            'fields': ('codigo', 'nome', 'descricao', 'categoria', 'ativo')
        }),
        ('Especificações', {
            'fields': ('unidade', 'preco_unitario')
        }),
        ('Controle de Estoque', {
            'fields': ('estoque_minimo', 'estoque_maximo')
        }),
        ('Fornecedor', {
            'fields': ('fornecedor_principal',)
        }),
        ('Observações', {
            'fields': ('observacoes',),
            'classes': ('collapse',)
        }),
    )

    def status_estoque(self, obj):
        estoque = obj.estoque_atual()
        if obj.abaixo_estoque_minimo():
            return format_html(
                '<span style="color: red; font-weight: bold;">Baixo ({:.2f})</span>',
                estoque
            )
        return format_html(
            '<span style="color: green;">OK ({:.2f})</span>',
            estoque
        )
    status_estoque.short_description = 'Status do Estoque'


@admin.register(Estoque)
class EstoqueAdmin(admin.ModelAdmin):
    list_display = [
        'material', 'tipo_movimentacao', 'quantidade',
        'data_movimentacao', 'usuario', 'documento'
    ]
    list_filter = ['tipo_movimentacao', 'data_movimentacao']
    search_fields = ['material__codigo', 'material__nome', 'documento']
    ordering = ['-data_movimentacao']
    autocomplete_fields = ['material']
    date_hierarchy = 'data_movimentacao'

    fieldsets = (
        ('Movimentação', {
            'fields': ('material', 'tipo_movimentacao', 'quantidade')
        }),
        ('Informações', {
            'fields': ('usuario', 'documento', 'observacoes')
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.usuario = request.user
        super().save_model(request, obj, form, change)


class ItemRequisicaoInline(admin.TabularInline):
    model = ItemRequisicao
    extra = 1
    autocomplete_fields = ['material']
    fields = ['material', 'quantidade', 'preco_unitario', 'observacoes']


@admin.register(RequisicaoMaterial)
class RequisicaoMaterialAdmin(admin.ModelAdmin):
    list_display = [
        'numero', 'solicitante', 'departamento', 'data_solicitacao',
        'data_necessidade', 'status_badge', 'prioridade_badge',
        'total_itens', 'valor_total_display'
    ]
    list_filter = ['status', 'prioridade', 'data_solicitacao', 'departamento']
    search_fields = ['numero', 'solicitante__username', 'departamento', 'justificativa']
    ordering = ['-data_solicitacao']
    date_hierarchy = 'data_solicitacao'
    inlines = [ItemRequisicaoInline]

    fieldsets = (
        ('Informações da Requisição', {
            'fields': ('numero', 'solicitante', 'departamento')
        }),
        ('Datas', {
            'fields': ('data_necessidade',)
        }),
        ('Status e Prioridade', {
            'fields': ('status', 'prioridade')
        }),
        ('Aprovação', {
            'fields': ('aprovador', 'data_aprovacao'),
            'classes': ('collapse',)
        }),
        ('Justificativa e Observações', {
            'fields': ('justificativa', 'observacoes')
        }),
    )

    def status_badge(self, obj):
        colors = {
            'RASCUNHO': 'gray',
            'PENDENTE': 'orange',
            'APROVADA': 'blue',
            'EM_COMPRA': 'purple',
            'RECEBIDA': 'green',
            'CANCELADA': 'red',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, 'gray'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def prioridade_badge(self, obj):
        colors = {
            'BAIXA': 'green',
            'MEDIA': 'blue',
            'ALTA': 'orange',
            'URGENTE': 'red',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.prioridade, 'gray'),
            obj.get_prioridade_display()
        )
    prioridade_badge.short_description = 'Prioridade'

    def valor_total_display(self, obj):
        return f"R$ {obj.valor_total():,.2f}"
    valor_total_display.short_description = 'Valor Total'

    def save_model(self, request, obj, form, change):
        if not change:
            obj.solicitante = request.user
        super().save_model(request, obj, form, change)


@admin.register(ItemRequisicao)
class ItemRequisicaoAdmin(admin.ModelAdmin):
    list_display = [
        'requisicao', 'material', 'quantidade',
        'preco_unitario', 'valor_total_display'
    ]
    list_filter = ['requisicao__status']
    search_fields = [
        'requisicao__numero', 'material__codigo', 'material__nome'
    ]
    autocomplete_fields = ['material', 'requisicao']

    def valor_total_display(self, obj):
        return f"R$ {obj.valor_total():,.2f}"
    valor_total_display.short_description = 'Valor Total'
