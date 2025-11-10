from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Categoria(models.Model):
    """Categoria de materiais"""
    nome = models.CharField(max_length=100, unique=True, verbose_name="Nome")
    descricao = models.TextField(blank=True, verbose_name="Descrição")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categorias"
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Fornecedor(models.Model):
    """Fornecedor de materiais"""
    nome = models.CharField(max_length=200, verbose_name="Nome")
    cnpj = models.CharField(max_length=18, unique=True, verbose_name="CNPJ")
    email = models.EmailField(verbose_name="E-mail")
    telefone = models.CharField(max_length=20, verbose_name="Telefone")
    endereco = models.TextField(verbose_name="Endereço")
    cidade = models.CharField(max_length=100, verbose_name="Cidade")
    estado = models.CharField(max_length=2, verbose_name="Estado")
    cep = models.CharField(max_length=10, verbose_name="CEP")
    contato = models.CharField(max_length=100, verbose_name="Pessoa de Contato")
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"
        ordering = ['nome']

    def __str__(self):
        return f"{self.nome} - {self.cnpj}"


class Material(models.Model):
    """Material do sistema"""
    UNIDADE_CHOICES = [
        ('UN', 'Unidade'),
        ('KG', 'Quilograma'),
        ('MT', 'Metro'),
        ('LT', 'Litro'),
        ('CX', 'Caixa'),
        ('PC', 'Pacote'),
        ('M2', 'Metro Quadrado'),
        ('M3', 'Metro Cúbico'),
    ]

    codigo = models.CharField(max_length=50, unique=True, verbose_name="Código")
    nome = models.CharField(max_length=200, verbose_name="Nome")
    descricao = models.TextField(blank=True, verbose_name="Descrição")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, verbose_name="Categoria")
    unidade = models.CharField(max_length=2, choices=UNIDADE_CHOICES, default='UN', verbose_name="Unidade")
    preco_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Preço Unitário"
    )
    estoque_minimo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name="Estoque Mínimo"
    )
    estoque_maximo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name="Estoque Máximo"
    )
    fornecedor_principal = models.ForeignKey(
        Fornecedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Fornecedor Principal"
    )
    ativo = models.BooleanField(default=True, verbose_name="Ativo")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Material"
        verbose_name_plural = "Materiais"
        ordering = ['codigo']

    def __str__(self):
        return f"{self.codigo} - {self.nome}"

    def estoque_atual(self):
        """Retorna o estoque atual do material"""
        return self.estoque_set.aggregate(
            total=models.Sum('quantidade')
        )['total'] or Decimal('0')

    def abaixo_estoque_minimo(self):
        """Verifica se o material está abaixo do estoque mínimo"""
        return self.estoque_atual() < self.estoque_minimo


class Estoque(models.Model):
    """Controle de estoque de materiais"""
    TIPO_MOVIMENTACAO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SAIDA', 'Saída'),
        ('AJUSTE', 'Ajuste'),
        ('DEVOLUCAO', 'Devolução'),
    ]

    material = models.ForeignKey(Material, on_delete=models.PROTECT, verbose_name="Material")
    tipo_movimentacao = models.CharField(
        max_length=10,
        choices=TIPO_MOVIMENTACAO_CHOICES,
        verbose_name="Tipo de Movimentação"
    )
    quantidade = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0'))],
        verbose_name="Quantidade"
    )
    data_movimentacao = models.DateTimeField(auto_now_add=True, verbose_name="Data da Movimentação")
    usuario = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Usuário")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    documento = models.CharField(max_length=50, blank=True, verbose_name="Número do Documento")

    class Meta:
        verbose_name = "Estoque"
        verbose_name_plural = "Estoques"
        ordering = ['-data_movimentacao']

    def __str__(self):
        return f"{self.material.codigo} - {self.tipo_movimentacao} - {self.quantidade}"


class RequisicaoMaterial(models.Model):
    """Requisição de materiais"""
    STATUS_CHOICES = [
        ('RASCUNHO', 'Rascunho'),
        ('PENDENTE', 'Pendente'),
        ('APROVADA', 'Aprovada'),
        ('EM_COMPRA', 'Em Compra'),
        ('RECEBIDA', 'Recebida'),
        ('CANCELADA', 'Cancelada'),
    ]

    PRIORIDADE_CHOICES = [
        ('BAIXA', 'Baixa'),
        ('MEDIA', 'Média'),
        ('ALTA', 'Alta'),
        ('URGENTE', 'Urgente'),
    ]

    numero = models.CharField(max_length=20, unique=True, verbose_name="Número")
    solicitante = models.ForeignKey(User, on_delete=models.PROTECT, related_name='requisicoes_solicitadas', verbose_name="Solicitante")
    departamento = models.CharField(max_length=100, verbose_name="Departamento")
    data_solicitacao = models.DateTimeField(auto_now_add=True, verbose_name="Data de Solicitação")
    data_necessidade = models.DateField(verbose_name="Data de Necessidade")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='RASCUNHO', verbose_name="Status")
    prioridade = models.CharField(max_length=10, choices=PRIORIDADE_CHOICES, default='MEDIA', verbose_name="Prioridade")
    aprovador = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='requisicoes_aprovadas',
        verbose_name="Aprovador"
    )
    data_aprovacao = models.DateTimeField(null=True, blank=True, verbose_name="Data de Aprovação")
    justificativa = models.TextField(verbose_name="Justificativa")
    observacoes = models.TextField(blank=True, verbose_name="Observações")
    criado_em = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    atualizado_em = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

    class Meta:
        verbose_name = "Requisição de Material"
        verbose_name_plural = "Requisições de Materiais"
        ordering = ['-data_solicitacao']

    def __str__(self):
        return f"{self.numero} - {self.solicitante.username} - {self.status}"

    def total_itens(self):
        """Retorna o número total de itens na requisição"""
        return self.itens.count()

    def valor_total(self):
        """Calcula o valor total da requisição"""
        return sum(item.valor_total() for item in self.itens.all())


class ItemRequisicao(models.Model):
    """Item de uma requisição de material"""
    requisicao = models.ForeignKey(
        RequisicaoMaterial,
        on_delete=models.CASCADE,
        related_name='itens',
        verbose_name="Requisição"
    )
    material = models.ForeignKey(Material, on_delete=models.PROTECT, verbose_name="Material")
    quantidade = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Quantidade"
    )
    preco_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Preço Unitário"
    )
    observacoes = models.TextField(blank=True, verbose_name="Observações")

    class Meta:
        verbose_name = "Item de Requisição"
        verbose_name_plural = "Itens de Requisição"
        ordering = ['id']

    def __str__(self):
        return f"{self.requisicao.numero} - {self.material.codigo}"

    def valor_total(self):
        """Calcula o valor total do item"""
        return self.quantidade * self.preco_unitario

    def save(self, *args, **kwargs):
        """Sobrescreve o método save para definir o preço unitário automaticamente"""
        if not self.preco_unitario:
            self.preco_unitario = self.material.preco_unitario
        super().save(*args, **kwargs)
