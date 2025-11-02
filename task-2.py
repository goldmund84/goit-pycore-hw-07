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
            raise ValueError("Invalid phone number format. Use 10 digits.")
        super().__init__(value)

    @staticmethod
    def validate(value):
        """
        Перевіряє коректність номера телефону (10 цифр).
        """
        return value.isdigit() and len(value) == 10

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

    def remove_phone(self, phone):
        """
        Видаляє номер телефону із запису контакту.
        """
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone, new_phone):
        """
        Редагує номер телефону для запису контакту.
        """
        found = False
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                found = True
                break
        if not found:
            raise ValueError("Old phone number not found.")

    def find_phone(self, phone):
        """
        Знаходить номер телефону в записі контакту.
        """
        for p in self.phones:
            if p.value == phone:
                return p
        return None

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

def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Invalid number of arguments."
    return wrapper

def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Contact updated."
    else:
        raise KeyError

@input_error
def show_phone(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record:
        return f"Phones for {name}: {'; '.join(p.value for p in record.phones)}"
    else:
        raise KeyError

@input_error
def show_all(book: AddressBook):
    if not book.records:
        return "No contacts saved."
    result = "All contacts:\n"
    for record in book.records.values():
        result += str(record) + "\n"
    return result.strip()

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday, *_ = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return "Birthday added."
    else:
        raise KeyError

@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record and record.birthday:
        return f"Birthday for {name}: {record.birthday.value}"
    elif record and not record.birthday:
        return f"Birthday not set for {name}."
    else:
        raise KeyError

@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No upcoming birthdays in the next week."
    result = "Upcoming birthdays:\n"
    for item in upcoming:
        result += f"Name: {item['name']}, Congratulation Date: {item['congratulation_date']}\n"
    return result.strip()

def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()
