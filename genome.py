"""
Система генома и обработка генов
"""

import random
from config import (
    GENOME_TABLE_SIZE,
    GENE_LENGTH,
    GENE_VALUE_MAX,
    CONDITION_THRESHOLD,
    COMMAND_THRESHOLD,
)


class Genome:
    """Таблица генов для организма"""

    def __init__(self, table=None):
        """
        Инициализация генома.
        
        Args:
            table: 2D список (32 x 21) или None для генерации случайного
        """
        if table is None:
            # Генерируем случайный геном
            self.table = [
                [random.randint(0, GENE_VALUE_MAX) for _ in range(GENE_LENGTH)]
                for _ in range(GENOME_TABLE_SIZE)
            ]
        else:
            self.table = table

    def get_gene(self, gene_id):
        """
        Получить ген по ID.
        
        Args:
            gene_id: ID гена (0-31 или больше, будет взят остаток)
            
        Returns:
            Список из 21 значения
        """
        return self.table[gene_id % GENOME_TABLE_SIZE]

    def parse_gene(self, gene_id):
        """
        Распарсить ген и вернуть структурированную информацию.
        
        Args:
            gene_id: ID гена для обработки
            
        Returns:
            Словарь с распарсенной информацией
        """
        gene = self.get_gene(gene_id)

        # Ячейки 1-3: параметры ответвлений (влево, вперед, вправо)
        # Берём остаток от деления на 32
        branch_left_gene = gene[0] % GENOME_TABLE_SIZE
        branch_forward_gene = gene[1] % GENOME_TABLE_SIZE
        branch_right_gene = gene[2] % GENOME_TABLE_SIZE

        # Ячейки 3,5: номера условий
        condition_1_id = gene[3] if gene[3] < CONDITION_THRESHOLD else None
        condition_2_id = gene[5] if gene[5] < CONDITION_THRESHOLD else None

        # Ячейки 4,6: параметры для условий
        condition_1_param = gene[4]
        condition_2_param = gene[6]

        # Ячейки 7-8: альтернативные гены при условиях
        next_gene_if_true = gene[7] % GENOME_TABLE_SIZE
        next_gene_if_false = gene[8] % GENOME_TABLE_SIZE

        # Ячейки 9,12: команды
        command_if_true = gene[9] if gene[9] < COMMAND_THRESHOLD else None
        command_if_false = gene[12] if gene[12] < COMMAND_THRESHOLD else None

        # Ячейки 10-11, 13-14: параметры команд
        command_true_param = gene[10]
        command_false_param = gene[13]

        # Ячейки 15-20: параметры для одиночных клеток
        single_cell_params = gene[15:21]

        return {
            'gene_id': gene_id,
            'raw': gene,
            # Ответвления
            'branches': {
                'left': branch_left_gene,
                'forward': branch_forward_gene,
                'right': branch_right_gene,
            },
            # Условия
            'conditions': [
                {
                    'id': condition_1_id,
                    'param': condition_1_param,
                } if condition_1_id is not None else None,
                {
                    'id': condition_2_id,
                    'param': condition_2_param,
                } if condition_2_id is not None else None,
            ],
            # Команды и переходы
            'if_conditions_true': {
                'command': command_if_true,
                'command_param': command_true_param,
                'next_gene': next_gene_if_true,
            },
            'if_conditions_false': {
                'command': command_if_false,
                'command_param': command_false_param,
                'next_gene': next_gene_if_false,
            },
            # Параметры для одиночных клеток
            'single_cell_params': single_cell_params,
        }

    def mutate(self, mutation_rate=0.01):
        """
        Создать мутацию генома.
        
        Args:
            mutation_rate: Вероятность мутации для каждой ячейки (0.01 = 1%)
            
        Returns:
            Новый Genome с мутациями
        """
        new_table = [row[:] for row in self.table]  # Копируем

        for i in range(len(new_table)):
            for j in range(len(new_table[i])):
                if random.random() < mutation_rate:
                    new_table[i][j] = random.randint(0, GENE_VALUE_MAX)

        return Genome(new_table)

    def __repr__(self):
        return f"Genome(size={GENOME_TABLE_SIZE}x{GENE_LENGTH})"
