#!/usr/bin/env python3
"""Gera a base fictícia de vendas (12 meses, semente fixa) e confere
os principais números citados no README, espelhando as consultas
de sql/03_analises.sql. Dados 100% fictícios."""
import csv, os, random
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
random.seed(42)

CIDADES = [("Barra Bonita", "SP"), ("Jaú", "SP"), ("Bauru", "SP"),
           ("Botucatu", "SP"), ("São Paulo", "SP"), ("Campinas", "SP"),
           ("Araraquara", "SP"), ("Pederneiras", "SP")]
NOMES = ["Maria", "João", "Fernanda", "Carlos", "Juliana", "Rafael",
         "Camila", "Thiago", "Ana", "Pedro", "Larissa", "Bruno",
         "Aline", "Diego", "Vanessa", "Renata", "Felipe", "Tatiane",
         "Gustavo", "Priscila"]
SOBRENOMES = ["Silva", "Pereira", "Oliveira", "Lima", "Almeida", "Souza",
              "Rodrigues", "Ribeiro", "Costa", "Santos", "Mendes",
              "Cardoso", "Teixeira", "Moreira", "Freitas"]

# categoria, produto, preço base
PRODUTOS = [
    ("Vestuário", "Camiseta estampada", 59.90),
    ("Vestuário", "Boné bordado", 49.90),
    ("Vestuário", "Moletom canguru", 129.90),
    ("Vestuário", "Meia cano alto", 19.90),
    ("Vestuário", "Ecobag de algodão", 29.90),
    ("Vestuário", "Jaqueta jeans", 189.90),
    ("Presentes", "Caneca personalizada", 34.90),
    ("Presentes", "Chaveiro acrílico", 12.90),
    ("Presentes", "Kit velas aromáticas", 69.90),
    ("Presentes", "Caixa presenteável", 24.90),
    ("Presentes", "Garrafa térmica 500ml", 89.90),
    ("Presentes", "Porta-retrato madeira", 44.90),
    ("Papelaria", "Caderno pautado", 24.90),
    ("Papelaria", "Adesivos pack 10un", 14.90),
    ("Papelaria", "Caneta gel kit 6 cores", 32.90),
    ("Papelaria", "Planner anual", 79.90),
    ("Papelaria", "Bloco de notas adesivas", 9.90),
    ("Papelaria", "Estojo de tecido", 27.90),
    ("Decoração", "Quadro decorativo A4", 79.90),
    ("Decoração", "Vela aromática", 39.90),
    ("Decoração", "Vaso de cerâmica", 54.90),
    ("Decoração", "Luminária de mesa", 119.90),
    ("Decoração", "Almofada estampada", 64.90),
    ("Decoração", "Espelho redondo", 99.90),
]

# Peso de vendas por mês: crescimento ao longo do ano + pico de novembro/dezembro
PESO_MES = [0.70, 0.72, 0.80, 0.85, 0.95, 0.90, 0.88, 0.92, 1.00, 1.10, 1.45, 1.60]


def gerar():
    clientes = []
    for i in range(1, 181):
        nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)}"
        cidade, uf = random.choice(CIDADES)
        clientes.append((i, nome, cidade, uf))

    produtos = [(i, nome, cat, preco)
                for i, (cat, nome, preco) in enumerate(PRODUTOS, start=1)]

    vendas = []
    vid = 1
    # ~20% dos clientes são "fiéis" e compram muito mais
    fieis = set(random.sample(range(1, 181), 15))
    for mes in range(1, 13):
        n = int(62 * PESO_MES[mes - 1])
        for _ in range(n):
            if random.random() < 0.60:
                cliente = random.choice(sorted(fieis))
            else:
                cliente = random.randint(1, 180)
            prod = random.choices(produtos,
                                  weights=[1 / p[3] ** 0.4 for p in produtos])[0]
            qtd = random.choices([1, 2, 3, 4], weights=[62, 24, 9, 5])[0]
            dia = random.randint(1, 28)
            vendas.append((vid, cliente, prod[0],
                           f"2025-{mes:02d}-{dia:02d}", qtd, prod[3]))
            vid += 1
    return clientes, produtos, vendas


def salvar(clientes, produtos, vendas):
    def csv_out(nome, cab, linhas):
        with open(f"{BASE}/dados/{nome}", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh); w.writerow(cab); w.writerows(linhas)
    csv_out("clientes.csv", ["id", "nome", "cidade", "uf"], clientes)
    csv_out("produtos.csv", ["id", "nome", "categoria", "preco"], produtos)
    csv_out("vendas.csv",
            ["id", "cliente_id", "produto_id", "data_venda", "quantidade", "valor_unit"],
            vendas)

    def q(v): return "'" + str(v).replace("'", "''") + "'"
    lines = ["-- 02_carga.sql — dados fictícios gerados por gerar_dados.py (semente 42)",
             f"-- {len(clientes)} clientes, {len(produtos)} produtos, {len(vendas)} vendas em 2025", ""]
    for c in clientes:
        lines.append(f"INSERT INTO clientes VALUES ({c[0]}, {q(c[1])}, {q(c[2])}, {q(c[3])});")
    lines.append("")
    for p in produtos:
        lines.append(f"INSERT INTO produtos VALUES ({p[0]}, {q(p[1])}, {q(p[2])}, {p[3]:.2f});")
    lines.append("")
    for v in vendas:
        lines.append(
            f"INSERT INTO vendas VALUES ({v[0]}, {v[1]}, {v[2]}, "
            f"DATE '{v[3]}', {v[4]}, {v[5]:.2f});")
    lines.append("\nCOMMIT;")
    open(f"{BASE}/sql/02_carga.sql", "w", encoding="utf-8").write("\n".join(lines) + "\n")


def conferir(clientes, produtos, vendas):
    nome_cli = {c[0]: c[1] for c in clientes}
    prod = {p[0]: p for p in produtos}
    total = lambda v: v[4] * v[5]

    por_mes = defaultdict(float); qtd_mes = Counter()
    por_cliente = defaultdict(float); compras_cliente = Counter()
    por_produto = defaultdict(float); unidades_produto = Counter()
    por_cat_mes = defaultdict(float); por_categoria = defaultdict(float)
    for v in vendas:
        mes = int(v[3][5:7]); t = total(v)
        por_mes[mes] += t; qtd_mes[mes] += 1
        por_cliente[v[1]] += t; compras_cliente[v[1]] += 1
        por_produto[v[2]] += t; unidades_produto[v[2]] += v[4]
        por_cat_mes[(prod[v[2]][2], mes)] += t
        por_categoria[prod[v[2]][2]] += t

    print(f"Vendas: {len(vendas)} | Faturamento 2025: R$ {sum(por_mes.values()):,.2f}")
    print("\nFaturamento por mês (MoM):")
    anterior = None; acumulado = 0
    for mes in range(1, 13):
        mom = "" if anterior is None else f" ({(por_mes[mes]/anterior-1)*100:+.1f}%)"
        acumulado += por_mes[mes]
        print(f"  2025-{mes:02d}: R$ {por_mes[mes]:>9,.2f}{mom}  "
              f"ticket R$ {por_mes[mes]/qtd_mes[mes]:.2f}  acumulado R$ {acumulado:,.2f}")
        anterior = por_mes[mes]

    print("\nTop 5 clientes:")
    for cid, t in sorted(por_cliente.items(), key=lambda x: -x[1])[:5]:
        print(f"  {nome_cli[cid]}: R$ {t:,.2f} em {compras_cliente[cid]} compras")

    print("\nTop produto por categoria (receita):")
    for cat in sorted(por_categoria):
        pid = max((p for p in produtos if p[2] == cat), key=lambda p: por_produto[p[0]])[0]
        print(f"  {cat}: {prod[pid][1]} — R$ {por_produto[pid]:,.2f} "
              f"({unidades_produto[pid]} un) | categoria total R$ {por_categoria[cat]:,.2f}")

    uma_vez = [c for c in range(1, 181) if compras_cliente[c] == 1]
    recorrentes = [c for c in range(1, 181) if compras_cliente[c] > 1]
    nunca = [c for c in range(1, 181) if compras_cliente[c] == 0]
    print(f"\nClientes: {len(recorrentes)} recorrentes, {len(uma_vez)} compraram 1 vez, "
          f"{len(nunca)} nunca compraram")
    print(f"Receita de recorrentes: R$ {sum(por_cliente[c] for c in recorrentes):,.2f} "
          f"({sum(por_cliente[c] for c in recorrentes)/sum(por_mes.values())*100:.1f}% do total)")

    print("\nMelhor mês por categoria:")
    for cat in sorted(por_categoria):
        mes = max(range(1, 13), key=lambda m: por_cat_mes[(cat, m)])
        print(f"  {cat}: 2025-{mes:02d} — R$ {por_cat_mes[(cat, mes)]:,.2f}")


if __name__ == "__main__":
    c, p, v = gerar()
    salvar(c, p, v)
    conferir(c, p, v)
