"""
Exemplo de DAG Simples - Penna Data Platform

Este DAG demonstra um pipeline básico com tarefas simples.
Pode ser usado como template para criar novos DAGs.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

# ============================================================================
# Argumentos padrão do DAG
# ============================================================================

default_args = {
    'owner': 'penna_data_platform',
    'depends_on_past': False,
    'email': ['admin@penna.local'],
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# ============================================================================
# Definição do DAG
# ============================================================================

dag = DAG(
    'example_simple_pipeline',
    default_args=default_args,
    description='Exemplo de pipeline simples para a Penna Data Platform',
    schedule_interval='@daily',  # Executar diariamente
    start_date=days_ago(1),
    catchup=False,
    tags=['example', 'simple', 'penna'],
)

# ============================================================================
# Função Python de Exemplo
# ============================================================================


def print_hello():
    """Função simples que imprime uma mensagem."""
    print("Olá! Esta é uma tarefa de exemplo.")
    return "Hello Task Completed"


def print_context(**context):
    """Função que acessa contexto da execução."""
    execution_date = context['execution_date']
    print(f"Executando DAG em: {execution_date}")
    return f"Context task completed at {execution_date}"


# ============================================================================
# Definição das Tarefas
# ============================================================================

# Tarefa 1: Tarefa Bash simples
task_start = BashOperator(
    task_id='start_pipeline',
    bash_command='echo "Iniciando pipeline de exemplo em $(date)"',
    dag=dag,
)

# Tarefa 2: Tarefa Python simples
task_hello = PythonOperator(
    task_id='hello_task',
    python_callable=print_hello,
    dag=dag,
)

# Tarefa 3: Tarefa Python com contexto
task_context = PythonOperator(
    task_id='context_task',
    python_callable=print_context,
    provide_context=True,
    dag=dag,
)

# Tarefa 4: Tarefa Bash com verificação
task_check = BashOperator(
    task_id='check_database',
    bash_command='echo "Verificando conectividade com banco de dados..." && sleep 2 && echo "Banco de dados está disponível"',
    dag=dag,
)

# Tarefa 5: Tarefa final
task_end = BashOperator(
    task_id='end_pipeline',
    bash_command='echo "Pipeline finalizado com sucesso!"',
    dag=dag,
)

# ============================================================================
# Definição das Dependências (DAG Flow)
# ============================================================================

task_start >> [task_hello, task_context]
task_hello >> task_check
task_context >> task_check
task_check >> task_end

# ============================================================================
# Notas de Uso
# ============================================================================

"""
Este DAG de exemplo demonstra:

1. Definição básica de um DAG
2. Uso de operadores Bash e Python
3. Passagem de contexto entre tarefas
4. Definição de dependências entre tarefas
5. Tratamento de erros e retry

Para criar um novo DAG:
1. Copie este arquivo
2. Renomeie a função dag e altere o dag_id
3. Modifique as tarefas conforme necessário
4. Coloque o arquivo em airflow/dags/
5. Airflow detectará automaticamente em alguns minutos

Próximas etapas:
- Adicionar operadores customizados da plataforma
- Implementar tarefas de extração (ExtractOperator)
- Implementar tarefas de validação (ValidateOperator)
- Implementar tarefas de carga (LoadOperator)
"""
