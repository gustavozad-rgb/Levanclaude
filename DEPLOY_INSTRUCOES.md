# 🚀 Deploy do App - Instruções

## Opção 1: Streamlit Cloud (RECOMENDADO - GRATUITO)

### Passo 1: Criar conta no Streamlit Cloud
1. Acesse: https://streamlit.io/cloud
2. Clique em "Sign up"
3. Use sua conta GitHub (mais fácil)

### Passo 2: Deploy em 1 minuto
1. Na dashboard do Streamlit Cloud, clique em "New app"
2. Selecione seu repositório GitHub: `gustavozad-rgb/Levanclaude`
3. Branch: `claude/possibilidades-construtivas-terreno-lddpse`
4. Main file: `app_constructive.py`
5. Clique em "Deploy"

**Pronto! Seu app estará online em minutos!**

### Link do App (depois de deploy)
```
https://levanclaude-app.streamlit.app
```
(Será gerado automaticamente após o deploy)

---

## Opção 2: Render.com (Alternativa gratuita)

1. Acesse: https://render.com
2. Crie nova "Web Service"
3. Conecte seu GitHub
4. Configure:
   - Build command: `pip install -r requirements.txt`
   - Start command: `streamlit run app_constructive.py`
   - Port: 8501

---

## Opção 3: Railway (Rápido)

1. Acesse: https://railway.app
2. Conecte GitHub
3. Selecione o repositório
4. Railway auto-detecta e faz deploy

---

## Opção 4: Rodar Localmente

```bash
# Terminal
pip install streamlit
streamlit run app_constructive.py

# Acesse: http://localhost:8501
```

---

## Verificar se está funcionando

Após deploy, teste:
```
1. Preencha os dados
2. Clique em "ANALISAR AGORA"
3. Veja os resultados
4. Baixe JSON/CSV
```

---

## Troubleshooting

### App não carrega?
- Verifique se `requirements.txt` está no root
- Verifique se `app_constructive.py` está no root

### Erro de importação?
- Adicione ao topo do `app_constructive.py`:
```python
import sys
sys.path.insert(0, '/app')
```

### Banco de dados?
- O app não precisa de banco de dados
- Funciona 100% standalone

---

## Tempo Estimado

- Streamlit Cloud: 2-5 minutos
- Render: 5-10 minutos
- Railway: 3-7 minutos
- Local: Imediato

---

**Recomendação**: Use Streamlit Cloud - é o mais rápido e gratuito!
