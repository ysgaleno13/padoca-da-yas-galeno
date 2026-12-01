"""Views públicas da Padoca da Yas Galeno."""

from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from loja.carrinho import Carrinho
from loja.forms import ConsultaPedidoForm, PedidoForm
from loja.models import Categoria, ItemPedido, Pedido, Produto


def inicio(request):
    """Exibe a página inicial com produtos disponíveis em destaque."""

    produtos_destaque = Produto.objects.filter(
        disponivel=True,
        destaque=True,
    ).select_related("categoria")

    contexto = {
        "produtos_destaque": produtos_destaque,
    }

    return render(
        request,
        "loja/inicio.html",
        contexto,
    )


def catalogo(request):
    """Exibe produtos disponíveis e permite filtro por categoria."""

    categorias = Categoria.objects.filter(
        ativa=True,
    )

    produtos = Produto.objects.filter(
        disponivel=True,
    ).select_related("categoria")

    categoria_slug = request.GET.get("categoria")
    categoria_selecionada = None

    if categoria_slug:
        categoria_selecionada = categorias.filter(
            slug=categoria_slug,
        ).first()

        if categoria_selecionada is not None:
            produtos = produtos.filter(
                categoria=categoria_selecionada,
            )

    contexto = {
        "categorias": categorias,
        "produtos": produtos,
        "categoria_selecionada": categoria_selecionada,
    }

    return render(
        request,
        "loja/catalogo.html",
        contexto,
    )


def detalhe_produto(request, slug):
    """Exibe os detalhes de um produto disponível."""

    produto = get_object_or_404(
        Produto.objects.select_related("categoria"),
        slug=slug,
        disponivel=True,
    )

    contexto = {
        "produto": produto,
    }

    return render(
        request,
        "loja/detalhe_produto.html",
        contexto,
    )


@require_POST
def carrinho_adicionar(request, produto_id):
    """Adiciona um produto disponível ao carrinho."""

    produto = get_object_or_404(
        Produto,
        id=produto_id,
        disponivel=True,
    )

    carrinho = Carrinho(request)
    carrinho.adicionar(
        produto=produto,
    )

    return redirect(
        "loja:carrinho_detalhe"
    )


@require_POST
def carrinho_remover(request, produto_id):
    """Remove completamente um produto do carrinho."""

    produto = get_object_or_404(
        Produto,
        id=produto_id,
    )

    carrinho = Carrinho(request)
    carrinho.remover(
        produto
    )

    return redirect(
        "loja:carrinho_detalhe"
    )


def carrinho_detalhe(request):
    """Exibe o conteúdo atual do carrinho."""

    carrinho = Carrinho(request)

    contexto = {
        "carrinho": carrinho,
    }

    return render(
        request,
        "loja/carrinho.html",
        contexto,
    )


def pedido_criar(request):
    """Cria um pedido persistente a partir do carrinho."""

    carrinho = Carrinho(request)

    if len(carrinho) == 0:
        return redirect(
            "loja:carrinho_detalhe"
        )

    if request.method == "POST":
        formulario = PedidoForm(
            request.POST
        )

        if formulario.is_valid():
            with transaction.atomic():
                pedido = formulario.save(
                    commit=False
                )

                pedido.valor_total = (
                    carrinho.total()
                )

                pedido.save()

                for item in carrinho:
                    ItemPedido.objects.create(
                        pedido=pedido,
                        produto=item["produto"],
                        nome_produto=(
                            item["produto"].nome
                        ),
                        preco_unitario=(
                            item["preco"]
                        ),
                        quantidade=(
                            item["quantidade"]
                        ),
                        subtotal=(
                            item["subtotal"]
                        ),
                    )

                carrinho.limpar()

            request.session[
                "ultimo_pedido_codigo"
            ] = pedido.codigo

            return redirect(
                "loja:pedido_sucesso",
                codigo=pedido.codigo,
            )

    else:
        formulario = PedidoForm()

    contexto = {
        "formulario": formulario,
        "carrinho": carrinho,
    }

    return render(
        request,
        "loja/pedido_formulario.html",
        contexto,
    )


def pedido_sucesso(request, codigo):
    """Exibe a confirmação de um pedido recém-criado."""

    codigo_sessao = request.session.get(
        "ultimo_pedido_codigo"
    )

    if codigo_sessao != codigo:
        return redirect(
            "loja:inicio"
        )

    pedido = get_object_or_404(
        Pedido.objects.prefetch_related(
            "itens"
        ),
        codigo=codigo,
    )

    contexto = {
        "pedido": pedido,
    }

    return render(
        request,
        "loja/pedido_sucesso.html",
        contexto,
    )


def pedido_consulta(request):
    """Permite consultar publicamente um pedido pelo código."""

    formulario = ConsultaPedidoForm(
        request.GET or None
    )

    if formulario.is_valid():
        codigo = formulario.cleaned_data[
            "codigo"
        ]

        return redirect(
            "loja:pedido_acompanhamento",
            codigo=codigo,
        )

    contexto = {
        "formulario": formulario,
    }

    return render(
        request,
        "loja/pedido_consulta.html",
        contexto,
    )


def pedido_acompanhamento(request, codigo):
    """Exibe os dados públicos de acompanhamento do pedido."""

    pedido = get_object_or_404(
        Pedido.objects.prefetch_related(
            "itens"
        ),
        codigo=codigo.upper(),
    )

    contexto = {
        "pedido": pedido,
    }

    return render(
        request,
        "loja/pedido_acompanhamento.html",
        contexto,
    )