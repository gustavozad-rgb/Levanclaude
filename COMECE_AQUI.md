# 🚀 COMECE AQUI - Versão Simples

Esquece tudo complicado. Isso aqui **funciona de verdade**, sem Docker, sem configuração.

---

## ⚡ Use AGORA em 1 minuto

```bash
cd /home/user/Levanclaude

# Execute este comando:
python scripts/simple_demo.py
```

**Pronto!** Você tem um menu interativo para buscar leilões.

---

## 📋 O Que Você Pode Fazer

```
1️⃣  Ver todos os leilões
2️⃣  Buscar por cidade
3️⃣  Buscar por preço
4️⃣  Buscar por texto
5️⃣  Ver estatísticas
6️⃣  Sair
```

---

## 💡 Exemplos

### **Buscar casas em São Paulo**
```
1. Digite: 1 (Ver todos)
   Resultado: Mostra 6 leilões de exemplo

2. Digite: 2 (Buscar por cidade)
   Digite: São Paulo
   Resultado: Mostra 3 leilões em SP
```

### **Buscar por preço**
```
1. Digite: 3 (Buscar por preço)
   Preço mínimo: 100000
   Preço máximo: 250000
   Resultado: Mostra leilões nesta faixa
```

### **Buscar por texto**
```
1. Digite: 4 (Buscar por texto)
   Digite: casa
   Resultado: Mostra casas encontradas
```

### **Ver estatísticas**
```
1. Digite: 5
   Resultado: Total de leilões, por cidade, preços
```

---

## 🎯 Próximos Passos (Opcionais)

Se quiser a **versão profissional com API** (mais complexa):

```bash
# Instale as dependências
poetry install

# Rode a API (precisa de Python)
poetry run uvicorn src.app.main:app --reload

# Abra no navegador
http://localhost:8000/docs
```

Mas a versão simples (`simple_demo.py`) **já funciona perfeito** para buscar leilões!

---

## 📁 Arquivos Principais

- `scripts/simple_demo.py` ← **USE ESTE**
- `CLAUDE.md` - Documentação técnica (avançado)
- `PROGRESS.md` - O que foi feito
- `src/` - Código da API (avançado)

---

## ✨ Resumo

**Você tem:**
- ✅ Script que funciona
- ✅ Base de 6 leilões de exemplo
- ✅ Busca por cidade
- ✅ Busca por preço
- ✅ Busca por texto
- ✅ Estatísticas

**Para adicionar seus próprios dados:**

Edite `scripts/simple_demo.py` e adicione mais no lugar:
```python
def add_auctions():
    """Adiciona alguns leilões de exemplo"""
    auctions_db.append(Auction(
        "TÍTULO DO LEILÃO",
        PREÇO,
        "CIDADE",
        "DATA",
        "ENDEREÇO"
    ))
```

---

**É só isso! Execute `python scripts/simple_demo.py` e divirta-se!** 🎉
