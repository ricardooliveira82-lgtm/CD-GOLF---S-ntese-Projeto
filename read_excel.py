import pandas as pd
import os

filename = "26082025_Mapa Sintese - Projecto (Alterações).xlsx"

if os.path.exists(filename):
    try:
        # Pular as primeiras linhas se for comum em relatórios, mas aqui vamos tentar ler direto
        # Ajuste para a linha correta do cabeçalho (linha 7, índice 7)
        df = pd.read_excel(filename, engine='openpyxl', header=7)
        print("Ficheiro carregado e limpo com sucesso!")
        print(f"Dimensões: {df.shape}")
        
        # Limpar colunas totalmente vazias (se houver)
        df = df.dropna(how='all', axis=1)
        # Limpar linhas totalmente vazias
        df = df.dropna(how='all', axis=0)
        
        # Guardar como JSON para usar na Web App
        output_json = "project_data.json"
        df.to_json(output_json, orient='records', force_ascii=False, indent=2)
        print(f"\nDados exportados com sucesso para: {output_json}")
    except Exception as e:
        print(f"Erro ao ler o ficheiro: {e}")
else:
    print(f"Ficheiro não encontrado: {filename}")
