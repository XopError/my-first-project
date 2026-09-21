# Проект симуляции покупки билета с использованием ООП и лучших практик

# Вариант 7

from abc import ABC, abstractmethod
from typing import List, Optional

class BaseTicket(ABC):
    """Базовый проездной билет."""

    def __init__(self, cost: float) -> None:
        self.cost = cost

    @property
    def cost(self) -> float:
        return self.__cost

    @cost.setter
    def cost(self, value: float) -> None:
        if not isinstance(value, (int, float)) or isinstance(value, bool): raise ValueError("Стоимость должна быть числом.")
        if value <= 0: raise ValueError("Стоимость должна быть положительным числом.")
        self.__cost = float(value)

    @abstractmethod
    def info(self) -> str:
        """Строковое описание билета."""
        raise NotImplementedError

    def __str__(self) -> str:
        return self.info()

class RidesTicket(BaseTicket):
    """Билет на фиксированное количество поездок."""

    def __init__(self, cost: float, rides: int) -> None:
        super().__init__(cost)
        self.rides = rides

    @property
    def rides(self) -> int:
        return self.__rides

    @rides.setter
    def rides(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError("Количество поездок должно быть целым положительным числом.")
        self.__rides = value

    def info(self) -> str:
        return f"Билет на {self.rides} поездок, стоимость: {self.cost:.2f} руб."

class UnlimitedTicket(BaseTicket):
    """Билет с безлимитным количеством поездок на ограниченный срок."""

    ALLOWED_DURATIONS = {
        "1 день",
        "5 дней",
        "10 дней",
        "15 дней",
        "1 месяц",
        "3 месяца",
        "6 месяцев",
        "1 год",
    }

    def __init__(self, cost: float, duration: str) -> None:
        super().__init__(cost)
        self.duration = duration

    @property
    def duration(self) -> str:
        return self.__duration

    @duration.setter
    def duration(self, value: str) -> None:
        if not isinstance(value, str):
            raise ValueError("Срок действия должен быть строкой.")

        value = value.strip().lower()

        if value not in self.ALLOWED_DURATIONS:
            allowed = ", ".join(sorted(self.ALLOWED_DURATIONS))
            raise ValueError(f"Недопустимый срок действия. Допустимо: {allowed}")

        self.__duration = value

    def info(self) -> str:
        return (f"Билет на неограниченное количество поездок, срок действия: {self.duration}; стоимость: {self.cost:.2f} руб.")

class TicketOffice:
    """Касса, хранящая билеты."""

    def __init__(self, tickets: Optional[List[BaseTicket]] = None) -> None:
        self.__tickets: List[BaseTicket] = tickets if tickets is not None else []

    def add_ticket(self, ticket: BaseTicket) -> None:
        if not isinstance(ticket, BaseTicket):
            raise TypeError("Можно добавлять объекты только типа BaseTicket.")
        self.__tickets.append(ticket)

    def filter_tickets(self) -> None:
        """Выводит билеты стоимостью меньше 300 руб."""
        found = False

        for ticket in self.__tickets:
            if ticket.cost < 300:
                print(ticket)
                found = True

        if not found:
            print("Нет билетов стоимостью меньше 300 руб.")

    """
    # Более универсальная реализация

    def filter_tickets(self, max_cost: float = 300) -> list[BaseTicket]:
        return [ticket for ticket in self.__tickets if ticket.cost < max_cost]
    """

class InputTicket:
    """Ввод билетов с клавиатуры."""

    @staticmethod
    def input(ticket_office: TicketOffice) -> None:
        if not isinstance(ticket_office, TicketOffice):
            raise TypeError("Необходимо использовать объекты только типа TicketOffice.")

        while True:
            print("\nТип билета:")
            print("1 - на фиксированное количество поездок")
            print("2 - безлимитный на срок")
            print("-1 - завершить ввод")

            choice = input("Введите тип билета: ").strip()

            if choice == "-1":
                print("Ввод завершён.")
                break

            if choice == "1":
                try:
                    cost = float(input("Введите стоимость билета: ").strip())
                    rides = int(input("Введите количество поездок: ").strip())

                    ticket = RidesTicket(cost, rides)
                    ticket_office.add_ticket(ticket)
                    print("Билет добавлен.")

                except ValueError as error:
                    print(f"Ошибка: {error}")
                except TypeError as error:
                    print(f"Ошибка: {error}")

            elif choice == "2":
                try:
                    cost = float(input("Введите стоимость билета: ").strip())
                    duration = input("Введите срок действия билета: ").strip()

                    ticket = UnlimitedTicket(cost, duration)
                    ticket_office.add_ticket(ticket)
                    print("Билет добавлен.")

                except ValueError as error:
                    print(f"Ошибка: {error}")
                except TypeError as error:
                    print(f"Ошибка: {error}")

            else:
                print("Неверный тип билета. Повторите ввод.")

class Task:
    """Запуск задания."""

    def run(self) -> None:
        ticket_office = TicketOffice()
        InputTicket.input(ticket_office)

        print("\nБилеты стоимостью меньше 300 руб.:")
        ticket_office.filter_tickets()

if __name__ == "__main__":
    Task().run()
