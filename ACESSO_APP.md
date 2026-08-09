# 🔗 Como Acessar o App

## ✅ Status: APP RODANDO!

O Analisador de Possibilidades Construtivas está rodando na **porta 8501**.

---

## 🎯 Link de Acesso

### Opção 1: Seu Codespace (Recomendado)

Abra o terminal do seu Codespace e execute:

```bash
# Ver a URL do Codespace
echo "Acesse em:"
echo "http://localhost:8501"
```

Ou clique em **"Ports"** na aba inferior do VS Code e procure pela porta **8501**.

### Opção 2: Link Direto

Se você tem a URL do seu Codespace, adicione `:8501`:

```
https://seu-codespace.github.dev:8501
```

### Opção 3: Localhost Local

```
http://localhost:8501
```

---

## 🖥️ Via VS Code Codespace

1. Abra seu Codespace
2. Vá para a aba **"Ports"** (parte inferior)
3. Procure por porta **8501**
4. Clique para abrir (ou `Ctrl+Clique` para nova aba)

---

## 🧪 Teste Rápido

1. Acesse o link acima
2. Veja o formulário aparecer
3. Use os dados padrão
4. Clique em "🚀 ANALISAR AGORA"
5. Veja os resultados aparecerem

---

## ⚡ Comandos Úteis

```bash
# Ver se app está rodando
ps aux | grep streamlit

# Ver logs
tail -50 /tmp/streamlit.log

# Reiniciar app
pkill -f streamlit
streamlit run app_constructive.py --server.port 8501 --server.headless true
```

---

## 📱 Funcionalidades Disponíveis

✅ Análise de terrenos
✅ 4 tipos de construção
✅ Scores de viabilidade
✅ Estimativas de receita
✅ Download JSON/CSV
✅ Interface responsiva

---

**App está PRONTO PARA USAR!** 🎊
