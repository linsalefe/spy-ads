from worker.tasks import analyze_and_group_task, calculate_scores_task

print('🔍 Analisando anúncios...')
analyze_and_group_task()
print('✅ Ofertas agrupadas')

print('📈 Calculando scores...')
calculate_scores_task()
print('✅ Scores calculados')

print('🎉 Processamento concluído!')