from worker.tasks import collect_ads_task, analyze_and_group_task, calculate_scores_task

print("🚀 Iniciando coleta de dados...")

# Lista de termos para coletar
terms = [
    "emagrecer",
    "perder peso",
    "ganhar dinheiro",
    "curso online",
    "bíblia",
    "atividades professores"
]

print(f"\n📊 Coletando anúncios para {len(terms)} termos...")
total = collect_ads_task(terms)
print(f"✅ Coletados {total} anúncios novos")

print("\n🔍 Analisando e agrupando em ofertas...")
analyze_and_group_task()
print("✅ Ofertas agrupadas")

print("\n📈 Calculando scores...")
calculate_scores_task()
print("✅ Scores calculados")

print("\n🎉 Banco de dados populado com sucesso!")
print("Acesse http://localhost:8000/docs para testar os endpoints")