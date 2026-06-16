"""
Класс организма - сеть клеток
"""

from cell import Cell, CellType
from config import ENERGY_COST_CREATE_BRANCH, DIRECTIONS
from conditions import ConditionChecker
from commands import CommandExecutor


class Organism:
    """Многоклеточный организм"""

    def __init__(self, root_cell):
        """
        Создание организма с корневой клеткой.
        
        Args:
            root_cell: Корневая клетка (Cell)
        """
        self.root_cell = root_cell
        self.cells = {}  # {(x, y): Cell}
        self.cells[root_cell.position] = root_cell
        self.organism_id = root_cell.id
        self.total_energy = root_cell.energy
        self.step_count = 0
        self.dead_cells = []  # История погибших клеток

    def add_cell(self, cell, parent_cell=None, parent_direction=None):
        """
        Добавить клетку в организм.
        
        Args:
            cell: Новая клетка
            parent_cell: Родительская клетка
            parent_direction: Направление, в котором находится дочерняя клетка
        """
        if cell.position in self.cells:
            return False  # Позиция занята
        
        self.cells[cell.position] = cell
        
        if parent_cell:
            # Устанавливаем родительское направление
            cell.parent_direction = parent_direction
            
            # Определяем противоположное направление
            opposite_direction = (parent_direction + 1) % 4 if parent_direction < 2 else (parent_direction - 1)
            if parent_direction == 0:
                opposite_direction = 1
            elif parent_direction == 1:
                opposite_direction = 0
            elif parent_direction == 2:
                opposite_direction = 3
            else:  # 3
                opposite_direction = 2
            
            # Родитель отмечает, что энергию нужно передавать в этом направлении
            parent_cell.energy_transfer_directions[parent_direction] = 1
            
            # Регистрируем соседство
            parent_cell.neighbors[parent_direction] = cell
            cell.neighbors[opposite_direction] = parent_cell
            
            # Регистрируем дочерние клетки
            if parent_direction not in parent_cell.children:
                parent_cell.children[parent_direction] = []
            parent_cell.children[parent_direction].append(cell)
        
        return True

    def process_gene(self, cell, genome):
        """
        Обработать ген клетки согласно логике.
        
        Args:
            cell: Клетка
            genome: Объект Genome
            
        Returns:
            Словарь с информацией о действиях
        """
        gene_info = genome.parse_gene(cell.active_gene)
        
        # Проверяем условия
        conditions_result = ConditionChecker.check_all_conditions(
            cell,
            gene_info['conditions']
        )
        
        actions = []
        
        if conditions_result:
            # Условия выполнены
            action_dict = gene_info['if_conditions_true']
            
            # Выполняем команду если она есть
            if action_dict['command'] is not None:
                result = CommandExecutor.execute_command(
                    cell,
                    action_dict['command'],
                    action_dict['command_param']
                )
                actions.append(result)
                
                # После успешной команды меняем ген
                if result['success']:
                    cell.active_gene = action_dict['next_gene']
            else:
                # Команды нет, просто меняем ген
                cell.active_gene = action_dict['next_gene']
        else:
            # Условия не выполнены
            action_dict = gene_info['if_conditions_false']
            
            # Выполняем команду если она есть
            if action_dict['command'] is not None:
                result = CommandExecutor.execute_command(
                    cell,
                    action_dict['command'],
                    action_dict['command_param']
                )
                actions.append(result)
                
                # После успешной команды меняем ген
                if result['success']:
                    cell.active_gene = action_dict['next_gene']
            else:
                # Команды нет, просто меняем ген
                cell.active_gene = action_dict['next_gene']
        
        return actions

    def kill_cell(self, cell):
        """
        Убить клетку и пересчитать направления энергии.
        
        Args:
            cell: Клетка для уничтожения
        """
        if not cell.is_alive:
            return
        
        cell.die()
        self.dead_cells.append(cell)
        
        # Сообщаем всем соседям, что они не должны передавать энергию в эту сторону
        for direction, neighbor in list(cell.neighbors.items()):
            if neighbor.is_alive:
                # Определяем противоположное направление
                opposite_dir = (direction + 1) % 4 if direction < 2 else (direction - 1)
                if direction == 0:
                    opposite_dir = 1
                elif direction == 1:
                    opposite_dir = 0
                elif direction == 2:
                    opposite_dir = 3
                else:
                    opposite_dir = 2
                
                neighbor.energy_transfer_directions[opposite_dir] = 0
                del neighbor.neighbors[opposite_dir]
        
        # Сообщаем родителю, что мы мертвы
        if cell.parent_direction != -1 and cell.parent_direction in cell.neighbors:
            parent = cell.neighbors[cell.parent_direction]
            # Противоположное направление для родителя
            opposite_dir = (cell.parent_direction + 1) % 4 if cell.parent_direction < 2 else (cell.parent_direction - 1)
            if cell.parent_direction == 0:
                opposite_dir = 1
            elif cell.parent_direction == 1:
                opposite_dir = 0
            elif cell.parent_direction == 2:
                opposite_dir = 3
            else:
                opposite_dir = 2
            
            if opposite_dir in parent.children:
                parent.children[opposite_dir] = [
                    c for c in parent.children[opposite_dir] if c != cell
                ]
        
        # Удаляем из словаря
        if cell.position in self.cells:
            del self.cells[cell.position]
    
    def check_cell_life(self):
        """
        Проверить живы ли клетки (если энергия <= 0, то убиваем).
        """
        cells_to_kill = [
            cell for cell in self.cells.values()
            if cell.energy <= 0
        ]
        
        for cell in cells_to_kill:
            self.kill_cell(cell)
    
    def check_organism_alive(self):
        """
        Проверить живой ли организм в целом.
        
        Returns:
            True если организм живой, False если мертв
        """
        if not self.root_cell.is_alive:
            return False
        
        # Организм мертв, если у него нет активных отростков/семян
        # и корень не может получить энергию
        has_leaves = any(
            cell.cell_type in [CellType.BRANCH, CellType.SEED]
            for cell in self.cells.values()
            if cell.is_alive
        )
        
        return has_leaves or self.root_cell.energy > 0

    def get_total_energy(self):
        """
        Получить общую энергию организма.
        
        Returns:
            Сумма энергии всех клеток
        """
        return sum(cell.energy for cell in self.cells.values() if cell.is_alive)

    def __repr__(self):
        alive_count = sum(1 for c in self.cells.values() if c.is_alive)
        return (
            f"Organism(id={self.organism_id[:8]}, cells={alive_count}, "
            f"energy={self.get_total_energy():.1f})"
        )
