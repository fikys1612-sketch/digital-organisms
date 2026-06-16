"""
Система команд для клеток
"""


class CommandExecutor:
    """Выполняет команды, закодированные в генах"""

    COMMANDS = {
        0: 'transfer_energy_up',
        1: 'transfer_energy_down',
        2: 'transfer_energy_left',
        3: 'transfer_energy_right',
        4: 'stop_transfer',
        5: 'increase_buffer',
        6: 'decrease_buffer',
        7: 'split_cell',
        8: 'create_seed',
        9: 'hibernate',
        10: 'activate_transfer',
        11: 'redirect_energy',
        12: 'absorb_neighbor',
        13: 'parasitize',
        14: 'self_destruct',
    }

    @staticmethod
    def execute_command(cell, command_id, parameter):
        """
        Выполнить команду для клетки.
        
        Args:
            cell: Клетка
            command_id: ID команды (0-14)
            parameter: Параметр команды
            
        Returns:
            Словарь с результатом выполнения команды
        """
        result = {
            'success': False,
            'action': None,
            'data': {}
        }

        if command_id == 0:  # transfer_energy_up
            if cell.energy > 10:
                cell.energy_transfer_directions[0] = 1
                result['success'] = True
                result['action'] = 'transfer_energy'
                result['data'] = {'direction': 0}
        
        elif command_id == 1:  # transfer_energy_down
            if cell.energy > 10:
                cell.energy_transfer_directions[1] = 1
                result['success'] = True
                result['action'] = 'transfer_energy'
                result['data'] = {'direction': 1}
        
        elif command_id == 2:  # transfer_energy_left
            if cell.energy > 10:
                cell.energy_transfer_directions[2] = 1
                result['success'] = True
                result['action'] = 'transfer_energy'
                result['data'] = {'direction': 2}
        
        elif command_id == 3:  # transfer_energy_right
            if cell.energy > 10:
                cell.energy_transfer_directions[3] = 1
                result['success'] = True
                result['action'] = 'transfer_energy'
                result['data'] = {'direction': 3}
        
        elif command_id == 4:  # stop_transfer
            # Отменить передачу энергии
            cell.energy_transfer_directions = [0, 0, 0, 0]
            result['success'] = True
            result['action'] = 'stop_transfer'
        
        elif command_id == 5:  # increase_buffer
            # Добавить энергию в буфер
            transfer_amount = min(parameter, cell.energy // 2)
            if cell.transfer_energy_to_buffer_b(transfer_amount):
                result['success'] = True
                result['action'] = 'buffer_increase'
                result['data'] = {'amount': transfer_amount}
        
        elif command_id == 6:  # decrease_buffer
            # Забрать энергию из буфера
            amount = min(parameter, cell.buffer_a + cell.buffer_b)
            cell.buffer_a = max(0, cell.buffer_a - amount // 2)
            cell.buffer_b = max(0, cell.buffer_b - amount // 2)
            result['success'] = True
            result['action'] = 'buffer_decrease'
            result['data'] = {'amount': amount}
        
        elif command_id == 7:  # split_cell
            # Попытка разделиться (возвращает информацию, сама клетка это не сделает)
            from config import ENERGY_COST_CREATE_BRANCH
            if cell.energy >= ENERGY_COST_CREATE_BRANCH * 2:
                result['success'] = True
                result['action'] = 'split_requested'
                result['data'] = {'branches': parameter % 4}
        
        elif command_id == 8:  # create_seed
            # Попытка создать семя
            from config import ENERGY_COST_CREATE_SEED
            if cell.energy >= ENERGY_COST_CREATE_SEED:
                result['success'] = True
                result['action'] = 'seed_requested'
                result['data'] = {'genome_id': parameter % 32}
        
        elif command_id == 9:  # hibernate
            # Клетка входит в режим гибернации (остановить потребление энергии)
            result['success'] = True
            result['action'] = 'hibernate'
            result['data'] = {'energy_cost_reduced': True}
        
        elif command_id == 10:  # activate_transfer
            # Активировать все направления передачи
            cell.energy_transfer_directions = [1, 1, 1, 1]
            result['success'] = True
            result['action'] = 'activate_all_transfer'
        
        elif command_id == 11:  # redirect_energy
            # Перенаправить энергию в конкретное направление
            direction = parameter % 4
            cell.energy_transfer_directions = [0, 0, 0, 0]
            cell.energy_transfer_directions[direction] = 1
            result['success'] = True
            result['action'] = 'redirect_energy'
            result['data'] = {'direction': direction}
        
        elif command_id == 12:  # absorb_neighbor
            # Поглотить энергию соседа (только для одиночных клеток)
            from cell import CellType
            if cell.cell_type == CellType.SINGLE:
                result['success'] = True
                result['action'] = 'absorb_requested'
                result['data'] = {'direction': parameter % 4}
        
        elif command_id == 13:  # parasitize
            # Паразитировать на соседе (добавить себя в его передачу энергии)
            from cell import CellType
            if cell.cell_type == CellType.SINGLE:
                result['success'] = True
                result['action'] = 'parasitize_requested'
                result['data'] = {'direction': parameter % 4}
        
        elif command_id == 14:  # self_destruct
            # Самоуничтожение (возвращает запрос, сам вызовет die)
            result['success'] = True
            result['action'] = 'self_destruct'
        
        return result
