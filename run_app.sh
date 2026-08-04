#!/bin/bash
echo "🚀 Iniciando Analisador de Possibilidades Construtivas..."
streamlit run app_constructive.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --logger.level=error
