"""Configuração administrativa da Padoca da Yas Galeno."""

from django.contrib import admin

from loja.models import Categoria, ItemPedido, Pedido, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    """Administração das categorias."""

    list_display = (
        "nome",
        "slug",
        "ativa",
    )

    list_filter = (
        "ativa",
    )

    search_fields = (
        "nome",
    )

    prepopulated_fields = {
        "slug": ("nome",),
    }


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    """Administração dos produtos."""

    list_display = (
        "nome",
        "categoria",
        "preco",
        "disponivel",
        "destaque",
        "atualizado_em",
    )

    list_filter = (
        "categoria",
        "disponivel",
        "destaque",
    )

    search_fields = (
        "nome",
        "descricao",
    )

    prepopulated_fields = {
        "slug": ("nome",),
    }

    list_editable = (
        "preco",
        "disponivel",
        "destaque",
    )


class ItemPedidoInline(admin.TabularInline):
    """Exibe os itens diretamente dentro do pedido."""

    model = ItemPedido
    extra = 0

    fields = (
        "nome_produto",
        "preco_unitario",
        "quantidade",
        "subtotal",
    )

    readonly_fields = (
        "nome_produto",
        "preco_unitario",
        "quantidade",
        "subtotal",
    )

    can_delete = False


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    """Administração dos pedidos recebidos pela Padoca."""

    list_display = (
        "codigo",
        "nome_cliente",
        "retirada",
        "valor_total",
        "status",
        "criado_em",
    )

    list_filter = (
        "status",
        "data_retirada",
        "criado_em",
    )

    search_fields = (
        "codigo",
        "nome_cliente",
        "telefone",
    )

    readonly_fields = (
        "codigo",
        "nome_cliente",
        "telefone",
        "data_retirada",
        "horario_retirada",
        "observacoes",
        "valor_total",
        "criado_em",
    )

    fields = (
        "codigo",
        "nome_cliente",
        "telefone",
        "data_retirada",
        "horario_retirada",
        "observacoes",
        "valor_total",
        "status",
        "criado_em",
    )

    inlines = [
        ItemPedidoInline,
    ]

    ordering = (
        "-criado_em",
    )

    @admin.display(
        description="Retirada",
        ordering="data_retirada",
    )
    def retirada(self, pedido):
        """Apresenta data e horário de retirada na listagem."""

        return (
            f"{pedido.data_retirada:%d/%m/%Y} "
            f"{pedido.horario_retirada:%H:%M}"
        )