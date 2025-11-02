from datetime import datetime, timedelta

class Field:
    """
    Базовий клас для полів запису.
    """
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    """
    Клас для зберігання імені контакту.
    """
    pass

class Phone(Field):
    """
    Клас для зберігання номера телефону з валідацією.
    """
    def __init__(self, value):
        if not self.validate(value):
            raise ValueError("Invalid phone number format. Use 10-15 digits.")
        super().__init__(value)

    @staticmethod
    def validate(value):
        """
        Перевіряє коректність номера телефону (10-15 цифр).
        """
        return value.isdigit() and 10 <= len(value) <= 15

class Birthday(Field):
    """
    Клас для зберігання дня народження з валідацією формату.
    """
    def __init__(self, value):
        try:
            # Перевірка коректності даних та перетворення рядка на об'єкт datetime
            self.date = datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

class Record:
    """
    Клас для зберігання інформації про контакт, включаючи ім'я, телефони та день народження.
    """
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None # Поле для дня народження, не обов'язкове

    def add_phone(self, phone):
        """
        Додає номер телефону до запису контакту.
        """
        self.phones.append(Phone(phone))

    def add_birthday(self, birthday):
        """
        Додає день народження до контакту. Може бути тільки один.
        """
        if self.birthday is not None:
            raise ValueError("Birthday already set.")
        self.birthday = Birthday(birthday)

    def __str__(self):
        """
        Повертає строкове представлення запису контакту.
        """
        birthday_str = f", birthday: {self.birthday.value}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}{birthday_str}"

class AddressBook:
    """
    Клас для зберігання та управління записами контактів.
    """
    def __init__(self):
        self.records = {} # Словник для зберігання записів контактів

    def add_record(self, record):
        """
        Додає запис (Record) до адресної книги.
        """
        self.records[record.name.value] = record

    def find(self, name):
        """
        Знаходить запис контакту за ім'ям.
        """
        return self.records.get(name)

    def delete(self, name):
        """
        Видаляє запис контакту за ім'ям.
        """
        if name in self.records:
            del self.records[name]

    def get_upcoming_birthdays(self):
        """
        Повертає список користувачів, яких потрібно привітати по днях на наступному тижні.
        """
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.records.values():
            if record.birthday:
                birthday_date = record.birthday.date.date()
                birthday_this_year = birthday_date.replace(year=today.year)

                # Якщо день народження вже минув цього року, переносимо на наступний рік
                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)

                # Визначаємо різницю в днях
                delta_days = (birthday_this_year - today).days

                # Якщо день народження протягом наступних 7 днів
                if 0 <= delta_days < 7:
                    # Переносимо день народження на понеділок, якщо він припадає на вихідний
                    if birthday_this_year.weekday() >= 5:  # 5 - субота, 6 - неділя
                        if birthday_this_year.weekday() == 5: # Субота
                            birthday_this_year += timedelta(days=2)
                        else: # Неділя
                            birthday_this_year += timedelta(days=1)
                    
                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "congratulation_date": birthday_this_year.strftime("%d.%m.%Y")
                    })
        return upcoming_birthdays

# Приклад використання:
if __name__ == "__main__":
    # Створення нової адресної книги
    book = AddressBook()

    # Створення запису для John
    john_record = Record("John")
    john_record.add_phone("1234567890")
    john_record.add_birthday("15.06.1990")
    book.add_record(john_record)

    # Створення та додавання нового запису для Jane
    jane_record = Record("Jane")
    jane_record.add_phone("9876543210")
    jane_record.add_birthday("20.06.1985")
    book.add_record(jane_record)

    # Виведення всіх записів у книзі
    print("Всі записи в адресній книзі:")
    for name, record in book.records.items():
        print(record)

    # Знаходження та редагування телефону для John (якщо потрібно)
    # john = book.find("John")
    # john.edit_phone("1234567890", "1112223333")
    # print(john)

    # Пошук конкретного телефону у записі John (якщо потрібно)
    # found_phone = john.find_phone("5555555555")
    # print(f"{john.name}: {found_phone}")

    # Видалення запису Jane (якщо потрібно)
    # book.delete("Jane")

    # Отримання списку майбутніх днів народжень
    print("\nМайбутні дні народження:")
    upcoming = book.get_upcoming_birthdays()
    for item in upcoming:
        print(f"Name: {item['name']}, Congratulation Date: {item['congratulation_date']}")
