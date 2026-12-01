"""URLs públicas do aplicativo loja."""

from django.urls import path

from loja import views


app_name = "loja"


urlpatterns = [
    path(
        "",
        views.inicio,
        name="inicio",
    ),
    path(
        "produtos/",
        views.catalogo,
        name="catalogo",
    ),
    path(
        "produto/<slug:slug>/",
        views.detalhe_produto,
        name="detalhe_produto",
    ),
    path(
        "carrinho/",
        views.carrinho_detalhe,
        name="carrinho_detalhe",
    ),
    path(
        "carrinho/adicionar/<int:produto_id>/",
        views.carrinho_adicionar,
        name="carrinho_adicionar",
    ),
    path(
        "carrinho/remover/<int:produto_id>/",
        views.carrinho_remover,
        name="carrinho_remover",
    ),
    path(
        "pedido/",
        views.pedido_criar,
        name="pedido_criar",
    ),
    path(
        "pedido/<str:codigo>/sucesso/",
        views.pedido_sucesso,
        name="pedido_sucesso",
    ),
    path(
        "meu-pedido/",
        views.pedido_consulta,
        name="pedido_consulta",
    ),
    path(
        "meu-pedido/<str:codigo>/",
        views.pedido_acompanhamento,
        name="pedido_acompanhamento",
    ),
]