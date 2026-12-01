"""Testes automatizados da Padoca da Yas Galeno."""

from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from loja.forms import ConsultaPedidoForm, PedidoForm
from loja.models import Categoria, ItemPedido, Pedido, Produto


class PadocaBaseTestCase(TestCase):
    """Cria dados reutilizados pelos testes da aplicação."""

    @classmethod
    def setUpTestData(cls):
        cls.categoria = Categoria.objects.create(
            nome="Pães",
            slug="paes",
            ativa=True,
        )

        cls.produto = Produto.objects.create(
            categoria=cls.categoria,
            nome="Croissant Artesanal",
            slug="croissant-artesanal",
            descricao="Croissant artesanal de teste.",
            preco=Decimal("9.90"),
            disponivel=True,
            destaque=True,
        )


class PaginasPublicasTests(PadocaBaseTestCase):
    """Testa as principais páginas públicas."""

    def test_home_retorna_200(self):
        resposta = self.client.get(
            reverse("loja:inicio")
        )

        self.assertEqual(
            resposta.status_code,
            200,
        )

        self.assertContains(
            resposta,
            "Croissant Artesanal",
        )

    def test_catalogo_retorna_200(self):
        resposta = self.client.get(
            reverse("loja:catalogo")
        )

        self.assertEqual(
            resposta.status_code,
            200,
        )

        self.assertContains(
            resposta,
            "Croissant Artesanal",
        )

    def test_filtro_por_categoria(self):
        outra_categoria = Categoria.objects.create(
            nome="Bebidas",
            slug="bebidas",
            ativa=True,
        )

        Produto.objects.create(
            categoria=outra_categoria,
            nome="Café Coado",
            slug="cafe-coado",
            preco=Decimal("5.00"),
            disponivel=True,
        )

        resposta = self.client.get(
            reverse("loja:catalogo"),
            {
                "categoria": "paes",
            },
        )

        self.assertContains(
            resposta,
            "Croissant Artesanal",
        )

        self.assertNotContains(
            resposta,
            "Café Coado",
        )

    def test_detalhe_produto_retorna_200(self):
        resposta = self.client.get(
            reverse(
                "loja:detalhe_produto",
                kwargs={
                    "slug": self.produto.slug,
                },
            )
        )

        self.assertEqual(
            resposta.status_code,
            200,
        )

        self.assertContains(
            resposta,
            "Croissant Artesanal",
        )

    def test_produto_indisponivel_retorna_404(self):
        self.produto.disponivel = False
        self.produto.save()

        resposta = self.client.get(
            reverse(
                "loja:detalhe_produto",
                kwargs={
                    "slug": self.produto.slug,
                },
            )
        )

        self.assertEqual(
            resposta.status_code,
            404,
        )


class CarrinhoTests(PadocaBaseTestCase):
    """Testa as operações principais do carrinho."""

    def test_adicionar_produto_ao_carrinho(self):
        resposta = self.client.post(
            reverse(
                "loja:carrinho_adicionar",
                kwargs={
                    "produto_id": self.produto.id,
                },
            ),
            follow=True,
        )

        self.assertEqual(
            resposta.status_code,
            200,
        )

        self.assertContains(
            resposta,
            "Croissant Artesanal",
        )

        self.assertContains(
            resposta,
            "R$ 9,90",
        )

    def test_adicionar_mesmo_produto_incrementa_quantidade(self):
        url = reverse(
            "loja:carrinho_adicionar",
            kwargs={
                "produto_id": self.produto.id,
            },
        )

        self.client.post(url)
        resposta = self.client.post(
            url,
            follow=True,
        )

        self.assertContains(
            resposta,
            "2",
        )

        self.assertContains(
            resposta,
            "R$ 19,80",
        )

    def test_remover_produto_esvazia_carrinho(self):
        adicionar_url = reverse(
            "loja:carrinho_adicionar",
            kwargs={
                "produto_id": self.produto.id,
            },
        )

        remover_url = reverse(
            "loja:carrinho_remover",
            kwargs={
                "produto_id": self.produto.id,
            },
        )

        self.client.post(adicionar_url)

        resposta = self.client.post(
            remover_url,
            follow=True,
        )

        self.assertContains(
            resposta,
            "Seu carrinho está vazio",
        )


class PedidoFormTests(TestCase):
    """Testa as validações do formulário de pedido."""

    def test_data_passada_e_rejeitada(self):
        ontem = (
            timezone.localdate()
            - timedelta(days=1)
        )

        formulario = PedidoForm(
            data={
                "nome_cliente": "Cliente Teste",
                "telefone": "61999999999",
                "data_retirada": ontem,
                "horario_retirada": "15:00",
                "observacoes": "",
            }
        )

        self.assertFalse(
            formulario.is_valid()
        )

        self.assertIn(
            "data_retirada",
            formulario.errors,
        )


class PedidoTests(PadocaBaseTestCase):
    """Testa a criação persistente do pedido."""

    def setUp(self):
        self.client.post(
            reverse(
                "loja:carrinho_adicionar",
                kwargs={
                    "produto_id": self.produto.id,
                },
            )
        )

    def test_criar_pedido_e_item(self):
        amanha = (
            timezone.localdate()
            + timedelta(days=1)
        )

        resposta = self.client.post(
            reverse("loja:pedido_criar"),
            data={
                "nome_cliente": "Cliente Teste",
                "telefone": "61999999999",
                "data_retirada": amanha,
                "horario_retirada": "10:30",
                "observacoes": "Pedido automatizado.",
            },
        )

        self.assertEqual(
            Pedido.objects.count(),
            1,
        )

        self.assertEqual(
            ItemPedido.objects.count(),
            1,
        )

        pedido = Pedido.objects.first()

        self.assertEqual(
            pedido.valor_total,
            Decimal("9.90"),
        )

        item = ItemPedido.objects.first()

        self.assertEqual(
            item.nome_produto,
            "Croissant Artesanal",
        )

        self.assertEqual(
            item.subtotal,
            Decimal("9.90"),
        )

        self.assertRedirects(
            resposta,
            reverse(
                "loja:pedido_sucesso",
                kwargs={
                    "codigo": pedido.codigo,
                },
            ),
        )

    def test_carrinho_e_limpo_apos_pedido(self):
        amanha = (
            timezone.localdate()
            + timedelta(days=1)
        )

        self.client.post(
            reverse("loja:pedido_criar"),
            data={
                "nome_cliente": "Cliente Teste",
                "telefone": "61999999999",
                "data_retirada": amanha,
                "horario_retirada": "10:30",
                "observacoes": "",
            },
        )

        sessao = self.client.session

        self.assertNotIn(
            "carrinho",
            sessao,
        )


class ConsultaPedidoTests(PadocaBaseTestCase):
    """Testa a consulta pública do pedido."""

    def setUp(self):
        self.pedido = Pedido.objects.create(
            nome_cliente="Cliente Teste",
            telefone="61999999999",
            data_retirada=(
                timezone.localdate()
                + timedelta(days=1)
            ),
            horario_retirada="10:30",
            valor_total=Decimal("9.90"),
            status=Pedido.Status.PREPARANDO,
        )

        ItemPedido.objects.create(
            pedido=self.pedido,
            produto=self.produto,
            nome_produto=self.produto.nome,
            preco_unitario=self.produto.preco,
            quantidade=1,
            subtotal=self.produto.preco,
        )

    def test_codigo_e_normalizado_para_maiusculas(self):
        formulario = ConsultaPedidoForm(
            data={
                "codigo": self.pedido.codigo.lower(),
            }
        )

        self.assertTrue(
            formulario.is_valid()
        )

        self.assertEqual(
            formulario.cleaned_data["codigo"],
            self.pedido.codigo,
        )

    def test_acompanhamento_mostra_status_real(self):
        resposta = self.client.get(
            reverse(
                "loja:pedido_acompanhamento",
                kwargs={
                    "codigo": self.pedido.codigo,
                },
            )
        )

        self.assertEqual(
            resposta.status_code,
            200,
        )

        self.assertContains(
            resposta,
            "Em preparação",
        )

        self.assertContains(
            resposta,
            self.pedido.codigo,
        )