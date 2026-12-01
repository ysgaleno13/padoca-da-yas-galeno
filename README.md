# Padoca da Yas Galeno

Aplicação web desenvolvida em Django para pedidos antecipados e retirada agendada em uma padaria.

![Página inicial da Padoca da Yas Galeno](docs/images/home-padoca.png)

## Sobre o projeto

A Padoca da Yas Galeno foi desenvolvida como uma solução para reduzir filas e organizar a retirada de pedidos em uma padaria.

A aplicação permite antecipar digitalmente etapas que normalmente seriam realizadas no atendimento presencial.

O cliente pode:

1. consultar o catálogo;
2. filtrar produtos por categoria;
3. visualizar detalhes de cada produto;
4. adicionar produtos ao carrinho;
5. confirmar o pedido;
6. escolher data e horário de retirada;
7. receber um código de identificação;
8. consultar posteriormente o andamento do pedido.

A operação da padaria é administrada pelo Django Admin.

---

## Problema

Em horários de maior movimento, padarias podem concentrar clientes no atendimento presencial para atividades que poderiam ser realizadas antecipadamente.

Esse cenário pode causar:

- formação de filas;
- maior tempo de espera;
- concentração de clientes no estabelecimento;
- dificuldade na organização das retiradas;
- sobrecarga do atendimento.

---

## Solução proposta

A solução antecipa digitalmente a escolha e organização do pedido.

Fluxo principal:

```text
Produtos
   ↓
Carrinho
   ↓
Finalização do pedido
   ↓
Data e horário de retirada
   ↓
Pedido confirmado
   ↓
Código do pedido
   ↓
Acompanhamento do status
   ↓
Retirada