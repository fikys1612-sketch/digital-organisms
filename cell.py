"""
Класс клетки и система координат
"""

import uuid
from enum import Enum
from config import (
    INITIAL_CELL_ENERGY,
    ENERGY_COST_PER_STEP,
    MAX_ENERGY_PER_CELL,
    DIRECTIONS,
)


class CellType(Enum):
    """Типы клеток"""
    GREEN = 'green'        # Фотосинтез (зелёная)
    TRANSPORT = 'transport'  # Транспортная (узел сети)
    BRANCH = 'branch'      # Отросток (разрастание)
    SEED = 'seed'          # Семя (размножение)
    SINGLE = 'single'      # Одиночная (паразит/охотник)


class Cell:
    """Клетка в организме"""

    def __init__(
        self,
        cell_type,
        genome_id=0,
        position=(0, 0),
        parent_direction=-1,
        energy=INITIAL_CELL_ENERGY,
    ):
        """
        Создание клетки.
        
        Args:
            cell_type: CellType (тип клетки)
            genome_id: ID активного гена (0-31)
            position: Кортеж (x, y)
            parent_direction: Направление к родителю (-1 если нет)
            energy: Начальная энергия
        """
        self.id = str(uuid.uuid4())[:8]  # Уникальный ID
        self.cell_type = cell_type
        self.position = position
        self.genome_id = genome_id  # Начальный ген
        self.active_gene = genome_id  # Текущий активный ген
        self.energy = energy
        self.parent_direction = parent_direction  # -1 = нет родителя
        self.is_alive = True
        
        # Массив из 4 элементов для передачи энергии
        # [верх, низ, влево, вправо]
        # 1 = передавать энергию, 0 = не передавать
        self.energy_transfer_directions = [0, 0, 0, 0]
        
        # Двухфазный буфер энергии
        self.buffer_a = 0
        self.buffer_b = 0
        
        # Соседние клетки
        self.neighbors = {}  # {направление: Cell}
        self.children = {}   # {направление: [Cell, ...]}
        
        # Счётчик жизни (для проверки смерти от отсутствия энергии)
        self.steps_alive = 0

    def get_neighbor_position(self, direction):
        """
        Получить позицию соседней клетки в направлении.
        
        Args:
            direction: 0-3 (вверх, вниз, влево, вправо)
            
        Returns:
            Кортеж (x, y) для соседней позиции
        """
        dx, dy = DIRECTIONS[direction]
        x, y = self.position
        return (x + dx, y + dy)

    def consume_energy(self, amount):
        """
        Потребить энергию.
        
        Args:
            amount: Количество энергии
            
        Returns:
            True если хватило энергии, False если нет
        """
        if self.energy >= amount:
            self.energy -= amount
            return True
        return False

    def add_energy(self, amount):
        """
        Добавить энергию (с ограничением максимума).
        
        Args:
            amount: Количество энергии
        """
        self.energy = min(self.energy + amount, MAX_ENERGY_PER_CELL)

    def transfer_energy_to_buffer_b(self, amount):
        """
        Передать энергию в буфер B для отправки соседям.
        
        Args:
            amount: Количество энергии
            
        Returns:
            True если успешно, False если не хватило энергии
        """
        if self.consume_energy(amount):
            self.buffer_b += amount
            return True
        return False

    def receive_energy_from_buffer_a(self, amount):
        """
        Получить энергию из буфера A соседа.
        
        Args:
            amount: Количество энергии
        """
        self.buffer_a += amount

    def process_energy_phase(self, phase):
        """
        Обработать одну фазу энергии (A или B).
        
        Args:
            phase: 'A' или 'B'
            
        Returns:
            Словарь с информацией о передачах энергии
        """
        transfers = {}
        
        if phase == 'A':
            # На фазе A: берём энергию из buffer_a и передаём в buffer_b
            if self.buffer_a > 0:
                # Распределяем энергию по направлениям передачи
                active_directions = [
                    i for i in range(4)
                    if self.energy_transfer_directions[i] == 1
                ]
                
                if active_directions:
                    energy_per_direction = self.buffer_a // len(active_directions)
                    for direction in active_directions:
                        if energy_per_direction > 0:
                            transfers[direction] = energy_per_direction
                    
                    self.buffer_a = 0
        
        elif phase == 'B':
            # На фазе B: buffer_b становится buffer_a для соседа
            if self.buffer_b > 0:
                active_directions = [
                    i for i in range(4)
                    if self.energy_transfer_directions[i] == 1
                ]
                
                if active_directions:
                    energy_per_direction = self.buffer_b // len(active_directions)
                    for direction in active_directions:
                        if energy_per_direction > 0:
                            transfers[direction] = energy_per_direction
                    
                    self.buffer_b = 0
        
        return transfers

    def step(self):
        """
        Один шаг жизни клетки (потребление энергии).
        """
        self.consume_energy(ENERGY_COST_PER_STEP)
        self.steps_alive += 1
        
        if self.energy <= 0:
            self.is_alive = False

    def die(self):
        """
        Клетка погибает.
        """
        self.is_alive = False
        # Отменяем передачу энергии
        self.energy_transfer_directions = [0, 0, 0, 0]

    def __repr__(self):
        return (
            f"Cell(type={self.cell_type.value}, gene={self.active_gene}, "
            f"energy={self.energy:.1f}, pos={self.position}, id={self.id})"
        )
