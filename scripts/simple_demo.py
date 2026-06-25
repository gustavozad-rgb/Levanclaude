#!/usr/bin/env python3
"""Simple demo - funciona sem Docker, sem BD complexo."""
import json
from datetime import datetime
from uuid import uuid4

# Simulação de dados (sem precisar de banco de dados)
auctions_db = []


class Auction:
    """Leilão simples"""
    def __init__(self, title, price, city, date, address):
        self.id = str(uuid4())[:8]
        self.title = title
        self.price = price
        self.city = city
        self.date = date
        self.address = address

    def __repr__(self):
        return f"{self.title} - R$ {self.price:,.0f}"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "price": self.price,
            "city": self.city,
            "date": self.date,
            "address": self.address,
        }


def add_auctions():
    """Adiciona alguns leilões de exemplo"""
    auctions_db.append(Auction(
        "Apartamento 2 Quartos - Consolação",
        195000.00,
        "São Paulo",
        "2024-07-15",
        "Rua Augusta, 1234"
    ))
    auctions_db.append(Auction(
        "Casa 3 Quartos - Tatuapé",
        220000.00,
        "São Paulo",
        "2024-07-18",
        "Rua Tabapuã, 5678"
    ))
    auctions_db.append(Auction(
        "Sobrado 4 Quartos - Jaguaré",
        168000.00,
        "São Paulo",
        "2024-07-20",
        "Rua das Acácias, 999"
    ))
    auctions_db.append(Auction(
        "Apartamento 1 Quarto - Centro",
        120000.00,
        "Rio de Janeiro",
        "2024-07-22",
        "Avenida Rio Branco, 500"
    ))
    auctions_db.append(Auction(
        "Casa 2 Quartos - Lapa",
        150000.00,
        "Rio de Janeiro",
        "2024-07-25",
        "Rua da Lapa, 200"
    ))
    auctions_db.append(Auction(
        "Comercial 100m² - Centro",
        280000.00,
        "Belo Horizonte",
        "2024-07-28",
        "Avenida Getúlio Vargas, 1500"
    ))


def listar_todos():
    """Mostra todos os leilões"""
    print("\n" + "="*60)
    print("📋 TODOS OS LEILÕES")
    print("="*60)
    for i, a in enumerate(auctions_db, 1):
        print(f"\n{i}. {a.title}")
        print(f"   Preço: R$ {a.price:,.2f}")
        print(f"   Cidade: {a.city}")
        print(f"   Endereço: {a.address}")
        print(f"   Data: {a.date}")


def buscar_por_cidade(cidade):
    """Busca leilões em uma cidade"""
    print(f"\n" + "="*60)
    print(f"🔍 BUSCANDO EM: {cidade.upper()}")
    print("="*60)

    resultados = [a for a in auctions_db if a.city.lower() == cidade.lower()]

    if not resultados:
        print(f"❌ Nenhum leilão encontrado em {cidade}")
        return

    print(f"\n✅ Encontrados {len(resultados)} leilão(s):\n")
    for a in resultados:
        print(f"📍 {a.title}")
        print(f"   R$ {a.price:,.2f}")
        print(f"   {a.address}\n")


def buscar_por_preco(min_price, max_price):
    """Busca leilões por faixa de preço"""
    print(f"\n" + "="*60)
    print(f"💰 BUSCANDO: R$ {min_price:,.0f} a R$ {max_price:,.0f}")
    print("="*60)

    resultados = [a for a in auctions_db
                  if min_price <= a.price <= max_price]

    if not resultados:
        print(f"❌ Nenhum leilão nesta faixa")
        return

    print(f"\n✅ Encontrados {len(resultados)} leilão(s):\n")
    for a in resultados:
        print(f"🏠 {a.title}")
        print(f"   R$ {a.price:,.2f}")
        print(f"   {a.city}\n")


def buscar_texto(texto):
    """Busca por texto"""
    print(f"\n" + "="*60)
    print(f"🔎 BUSCANDO: '{texto.upper()}'")
    print("="*60)

    texto_lower = texto.lower()
    resultados = [a for a in auctions_db
                  if texto_lower in a.title.lower() or
                     texto_lower in a.address.lower()]

    if not resultados:
        print(f"❌ Nenhum resultado para '{texto}'")
        return

    print(f"\n✅ Encontrados {len(resultados)} resultado(s):\n")
    for a in resultados:
        print(f"🏘️  {a.title}")
        print(f"   R$ {a.price:,.2f}")
        print(f"   {a.address}\n")


def estatisticas():
    """Mostra estatísticas"""
    print("\n" + "="*60)
    print("📊 ESTATÍSTICAS")
    print("="*60)

    cidades = {}
    for a in auctions_db:
        cidades[a.city] = cidades.get(a.city, 0) + 1

    print(f"\n📈 Total de Leilões: {len(auctions_db)}")
    print(f"\n📍 Por Cidade:")
    for cidade, count in sorted(cidades.items(), key=lambda x: x[1], reverse=True):
        print(f"   {cidade}: {count} leilão(ns)")

    precos = [a.price for a in auctions_db]
    print(f"\n💰 Preços:")
    print(f"   Menor: R$ {min(precos):,.2f}")
    print(f"   Maior: R$ {max(precos):,.2f}")
    print(f"   Média: R$ {sum(precos)/len(precos):,.2f}")


def main():
    """Menu principal"""
    add_auctions()

    while True:
        print("\n" + "╔" + "="*58 + "╗")
        print("║" + " "*10 + "BUSCA DE LEILÕES IMOBILIÁRIOS" + " "*20 + "║")
        print("╚" + "="*58 + "╝")
        print("""
1️⃣  Ver todos os leilões
2️⃣  Buscar por cidade
3️⃣  Buscar por preço
4️⃣  Buscar por texto
5️⃣  Ver estatísticas
6️⃣  Sair

Digite o número:""", end=" ")

        opcao = input().strip()

        if opcao == "1":
            listar_todos()

        elif opcao == "2":
            cidade = input("Digite a cidade: ").strip()
            if cidade:
                buscar_por_cidade(cidade)

        elif opcao == "3":
            try:
                min_p = float(input("Preço mínimo (ex: 100000): "))
                max_p = float(input("Preço máximo (ex: 250000): "))
                buscar_por_preco(min_p, max_p)
            except:
                print("❌ Valores inválidos")

        elif opcao == "4":
            texto = input("Buscar por: ").strip()
            if texto:
                buscar_texto(texto)

        elif opcao == "5":
            estatisticas()

        elif opcao == "6":
            print("\n👋 Até logo!")
            break

        else:
            print("❌ Opção inválida!")

        input("\n▶️  Pressione ENTER para continuar...")


if __name__ == "__main__":
    main()
