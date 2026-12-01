"""Carrinho de compras armazenado na sessão do Django."""

from decimal import Decimal

from loja.models import Produto


CHAVE_CARRINHO = "carrinho"


class Carrinho:
    """Gerencia produtos e quantidades armazenados na sessão."""

    def __init__(self, request):
        self.session = request.session

        carrinho = self.session.get(CHAVE_CARRINHO)

        if carrinho is None:
            carrinho = self.session[CHAVE_CARRINHO] = {}

        self.carrinho = carrinho

    def adicionar(
        self,
        produto: Produto,
        quantidade: int = 1,
        substituir_quantidade: bool = False,
    ) -> None:
        """Adiciona um produto ou atualiza sua quantidade."""

        produto_id = str(produto.id)

        if produto_id not in self.carrinho:
            self.carrinho[produto_id] = {
                "quantidade": 0,
                "preco": str(produto.preco),
            }

        if substituir_quantidade:
            self.carrinho[produto_id]["quantidade"] = quantidade
        else:
            self.carrinho[produto_id]["quantidade"] += quantidade

        self.salvar()

    def remover(self, produto: Produto) -> None:
        """Remove completamente um produto do carrinho."""

        produto_id = str(produto.id)

        if produto_id in self.carrinho:
            del self.carrinho[produto_id]
            self.salvar()

    def salvar(self) -> None:
        """Marca a sessão como modificada."""

        self.session.modified = True

    def __len__(self) -> int:
        """Retorna a quantidade total de itens."""

        return sum(
            item["quantidade"]
            for item in self.carrinho.values()
        )

    def __iter__(self):
        """Retorna os produtos com preços e subtotais."""

        produto_ids = self.carrinho.keys()

        produtos = Produto.objects.filter(
            id__in=produto_ids,
            disponivel=True,
        )

        carrinho = self.carrinho.copy()

        for produto in produtos:
            carrinho[str(produto.id)]["produto"] = produto

        for item in carrinho.values():
            item["preco"] = Decimal(item["preco"])

            item["subtotal"] = (
                item["preco"]
                * item["quantidade"]
            )

            yield item

    def total(self) -> Decimal:
        """Calcula o valor total do carrinho."""

        return sum(
            (
                Decimal(item["preco"])
                * item["quantidade"]
            )
            for item in self.carrinho.values()
        )

    def limpar(self) -> None:
        """Remove o carrinho inteiro da sessão."""

        if CHAVE_CARRINHO in self.session:
            del self.session[CHAVE_CARRINHO]

        self.salvar()