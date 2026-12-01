"""Modelos de dados da Padoca da Yas Galeno."""

import uuid

from django.db import models


class Categoria(models.Model):
    """Categoria utilizada para organizar os produtos da padaria."""

    nome = models.CharField(
        "nome",
        max_length=100,
        unique=True,
    )

    slug = models.SlugField(
        "slug",
        max_length=120,
        unique=True,
    )

    ativa = models.BooleanField(
        "ativa",
        default=True,
    )

    class Meta:
        verbose_name = "categoria"
        verbose_name_plural = "categorias"
        ordering = ["nome"]

    def __str__(self) -> str:
        return self.nome


class Produto(models.Model):
    """Produto disponível para venda no catálogo da padaria."""

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="produtos",
        verbose_name="categoria",
    )

    nome = models.CharField(
        "nome",
        max_length=150,
    )

    slug = models.SlugField(
        "slug",
        max_length=170,
        unique=True,
    )

    descricao = models.TextField(
        "descrição",
        blank=True,
    )

    preco = models.DecimalField(
        "preço",
        max_digits=10,
        decimal_places=2,
    )

    imagem = models.ImageField(
        "imagem",
        upload_to="produtos/",
        blank=True,
    )

    disponivel = models.BooleanField(
        "disponível",
        default=True,
    )

    destaque = models.BooleanField(
        "destaque",
        default=False,
    )

    criado_em = models.DateTimeField(
        "criado em",
        auto_now_add=True,
    )

    atualizado_em = models.DateTimeField(
        "atualizado em",
        auto_now=True,
    )

    class Meta:
        verbose_name = "produto"
        verbose_name_plural = "produtos"
        ordering = ["nome"]

    def __str__(self) -> str:
        return self.nome


class Pedido(models.Model):
    """Pedido realizado pelo cliente para retirada na Padoca."""

    class Status(models.TextChoices):
        RECEBIDO = "recebido", "Recebido"
        PREPARANDO = "preparando", "Em preparação"
        PRONTO = "pronto", "Pronto para retirada"
        RETIRADO = "retirado", "Retirado"
        CANCELADO = "cancelado", "Cancelado"

    codigo = models.CharField(
        "código",
        max_length=12,
        unique=True,
        editable=False,
    )

    nome_cliente = models.CharField(
        "nome do cliente",
        max_length=150,
    )

    telefone = models.CharField(
        "telefone",
        max_length=20,
    )

    data_retirada = models.DateField(
        "data de retirada",
    )

    horario_retirada = models.TimeField(
        "horário de retirada",
    )

    observacoes = models.TextField(
        "observações",
        blank=True,
    )

    valor_total = models.DecimalField(
        "valor total",
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        "status",
        max_length=20,
        choices=Status.choices,
        default=Status.RECEBIDO,
    )

    criado_em = models.DateTimeField(
        "criado em",
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"
        ordering = ["-criado_em"]

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = f"PDC-{uuid.uuid4().hex[:8].upper()}"

        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.codigo} - {self.nome_cliente}"


class ItemPedido(models.Model):
    """Produto registrado dentro de um pedido confirmado."""

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="itens",
        verbose_name="pedido",
    )

    produto = models.ForeignKey(
        Produto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="itens_pedido",
        verbose_name="produto",
    )

    nome_produto = models.CharField(
        "nome do produto",
        max_length=150,
    )

    preco_unitario = models.DecimalField(
        "preço unitário",
        max_digits=10,
        decimal_places=2,
    )

    quantidade = models.PositiveIntegerField(
        "quantidade",
        default=1,
    )

    subtotal = models.DecimalField(
        "subtotal",
        max_digits=10,
        decimal_places=2,
    )

    class Meta:
        verbose_name = "item do pedido"
        verbose_name_plural = "itens do pedido"

    def __str__(self) -> str:
        return (
            f"{self.quantidade} × "
            f"{self.nome_produto} "
            f"({self.pedido.codigo})"
        )