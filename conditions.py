"""
Система условий для генов
"""


class ConditionChecker:
    """Проверяет условия, закодированные в генах"""

    # Словарь всех доступных условий
    CONDITIONS = {
        0: 'energy_high',          # Энергия выше порога
        1: 'energy_low',           # Энергия ниже порога
        2: 'has_neighbors',        # Есть соседние клетки
        3: 'has_no_neighbors',     # Нет соседних клеток
        4: 'age_above',            # Возраст выше порога
        5: 'age_below',            # Возраст ниже порога
        6: 'energy_in_range',      # Энергия в диапазоне
        7: 'buffer_a_high',        # Buffer A высокий
        8: 'buffer_b_high',        # Buffer B высокий
        9: 'has_parent',           # Есть родитель
        10: 'has_no_parent',       # Нет родителя
        11: 'is_leaf',             # Листовая клетка (нет детей)
        12: 'has_children',        # Есть дочерние клетки
        13: 'random_chance',       # Случайный шанс
        14: 'nutrient_available',  # Питательные вещества доступны
        15: 'energy_max',          # Энергия на максимуме
    }

    @staticmethod
    def check_condition(cell, condition_id, parameter):
        """
        Проверить условие для клетки.
        
        Args:
            cell: Клетка для проверки
            condition_id: ID условия (0-15)
            parameter: Параметр для условия
            
        Returns:
            True если условие выполнено, False если нет
        """
        if condition_id == 0:  # energy_high
            return cell.energy > parameter
        
        elif condition_id == 1:  # energy_low
            return cell.energy < parameter
        
        elif condition_id == 2:  # has_neighbors
            return len(cell.neighbors) > 0
        
        elif condition_id == 3:  # has_no_neighbors
            return len(cell.neighbors) == 0
        
        elif condition_id == 4:  # age_above
            return cell.steps_alive > parameter
        
        elif condition_id == 5:  # age_below
            return cell.steps_alive < parameter
        
        elif condition_id == 6:  # energy_in_range
            # parameter это середина диапазона, диапазон ±50
            return parameter - 50 < cell.energy < parameter + 50
        
        elif condition_id == 7:  # buffer_a_high
            return cell.buffer_a > parameter
        
        elif condition_id == 8:  # buffer_b_high
            return cell.buffer_b > parameter
        
        elif condition_id == 9:  # has_parent
            return cell.parent_direction != -1
        
        elif condition_id == 10:  # has_no_parent
            return cell.parent_direction == -1
        
        elif condition_id == 11:  # is_leaf
            return len(cell.children) == 0
        
        elif condition_id == 12:  # has_children
            return len(cell.children) > 0
        
        elif condition_id == 13:  # random_chance
            import random
            # parameter от 0-255, интерпретируем как вероятность (0=0%, 255=100%)
            probability = parameter / 255.0
            return random.random() < probability
        
        elif condition_id == 14:  # nutrient_available
            # Условие зависит от типа клетки и окружения
            # Упрощённо: зелёные клетки могут получать энергию
            from cell import CellType
            return cell.cell_type == CellType.GREEN
        
        elif condition_id == 15:  # energy_max
            from config import MAX_ENERGY_PER_CELL
            return cell.energy >= MAX_ENERGY_PER_CELL * 0.9
        
        return False

    @staticmethod
    def check_all_conditions(cell, conditions):
        """
        Проверить все условия (логика AND).
        
        Args:
            cell: Клетка для проверки
            conditions: Список из 2 условий (могут быть None)
            
        Returns:
            True если все условия выполнены, False если хотя бы одно нет
        """
        for condition in conditions:
            if condition is not None:
                if not ConditionChecker.check_condition(
                    cell, condition['id'], condition['param']
                ):
                    return False
        
        return True
