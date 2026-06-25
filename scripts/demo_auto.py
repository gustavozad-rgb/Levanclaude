#!/usr/bin/env python3
"""Demo automático - mostra tudo funcionando sem input"""
import time
from datetime import datetime
from uuid import uuid4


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


# Criar banco de dados
auctions_db = []


def add_auctions():
    """Adiciona leilões de exemplo"""
    print("📥 Carregando leilões...")
    time.sleep(0.5)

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

    print(f"✅ {len(auctions_db)} leilões carregados!\n")


def demo_todos():
    """Demo 1: Ver todos"""
    print("="*60)
    print("1️⃣  VER TODOS OS LEILÕES")
    print("="*60)
    print()

    for i, a in enumerate(auctions_db, 1):
        print(f"{i}. {a.title}")
        print(f"   💰 Preço: R$ {a.price:,.2f}")
        print(f"   📍 Cidade: {a.city}")
        print(f"   🏠 Endereço: {a.address}")
        print(f"   📅 Data: {a.date}")
        print()

    print(f"✅ Total: {len(auctions_db)} leilões\n")
    time.sleep(1)


def demo_buscar_cidade():
    """Demo 2: Buscar por cidade"""
    print("="*60)
    print("2️⃣  BUSCAR POR CIDADE - Exemplo: São Paulo")
    print("="*60)
    print()

    cidade = "São Paulo"
    resultados = [a for a in auctions_db if a.city.lower() == cidade.lower()]

    print(f"🔍 Procurando em {cidade}...\n")
    time.sleep(0.5)

    for a in resultados:
        print(f"📌 {a.title}")
        print(f"   💰 R$ {a.price:,.2f}")
        print(f"   🏠 {a.address}")
        print()

    print(f"✅ Encontrados: {len(resultados)} leilão(ns)\n")
    time.sleep(1)


def demo_buscar_preco():
    """Demo 3: Buscar por preço"""
    print("="*60)
    print("3️⃣  BUSCAR POR PREÇO - Exemplo: R$ 100mil a R$ 250mil")
    print("="*60)
    print()

    min_price = 100000
    max_price = 250000

    print(f"💰 Procurando entre R$ {min_price:,.0f} e R$ {max_price:,.0f}...\n")
    time.sleep(0.5)

    resultados = [a for a in auctions_db
                  if min_price <= a.price <= max_price]

    for a in resultados:
        print(f"🏘️  {a.title}")
        print(f"   💰 R$ {a.price:,.2f}")
        print(f"   📍 {a.city}")
        print()

    print(f"✅ Encontrados: {len(resultados)} leilão(ns)\n")
    time.sleep(1)


def demo_buscar_texto():
    """Demo 4: Buscar por texto"""
    print("="*60)
    print("4️⃣  BUSCAR POR TEXTO - Exemplo: 'casa'")
    print("="*60)
    print()

    texto = "casa"
    print(f"🔎 Procurando por '{texto.upper()}'...\n")
    time.sleep(0.5)

    texto_lower = texto.lower()
    resultados = [a for a in auctions_db
                  if texto_lower in a.title.lower() or
                     texto_lower in a.address.lower()]

    for a in resultados:
        print(f"🏘️  {a.title}")
        print(f"   💰 R$ {a.price:,.2f}")
        print(f"   📍 {a.city} - {a.address}")
        print()

    print(f"✅ Encontrados: {len(resultados)} resultado(s)\n")
    time.sleep(1)


def demo_estatisticas():
    """Demo 5: Estatísticas"""
    print("="*60)
    print("5️⃣  ESTATÍSTICAS")
    print("="*60)
    print()

    # Por cidade
    cidades = {}
    for a in auctions_db:
        cidades[a.city] = cidades.get(a.city, 0) + 1

    print(f"📊 Total de Leilões: {len(auctions_db)}")
    print()
    print("📍 Distribuição por Cidade:")
    for cidade, count in sorted(cidades.items(), key=lambda x: x[1], reverse=True):
        print(f"   {cidade}: {count} leilão(ns)")

    # Preços
    precos = [a.price for a in auctions_db]
    print()
    print("💰 Análise de Preços:")
    print(f"   Menor preço:  R$ {min(precos):>12,.2f}")
    print(f"   Maior preço:  R$ {max(precos):>12,.2f}")
    print(f"   Preço médio:  R$ {sum(precos)/len(precos):>12,.2f}")
    print()

    time.sleep(1)


def main():
    """Execute todas as demos"""
    print("\n" + "╔" + "="*58 + "╗")
    print("║" + " "*8 + "SISTEMA DE BUSCA DE LEILÕES IMOBILIÁRIOS" + " "*10 + "║")
    print("╚" + "="*58 + "╝\n")

    # Carregar dados
    add_auctions()
    time.sleep(1)

    # Executar demos
    demo_todos()
    demo_buscar_cidade()
    demo_buscar_preco()
    demo_buscar_texto()
    demo_estatisticas()

    # Resumo final
    print("="*60)
    print("🎉 RESUMO")
    print("="*60)
    print()
    print("✅ Sistema funcionando!")
    print()
    print("Recursos disponíveis:")
    print("  1️⃣  Ver todos os leilões")
    print("  2️⃣  Buscar por cidade")
    print("  3️⃣  Buscar por faixa de preço")
    print("  4️⃣  Buscar por texto")
    print("  5️⃣  Ver estatísticas")
    print()
    print("Para usar a versão interativa, execute:")
    print("  python scripts/simple_demo.py")
    print()
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
