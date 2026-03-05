from functools import wraps
from typing import Callable
from addressbook import AddressBook, Record, NameValidationException, PhoneValidationException, BirthdayValidationException


    
def input_error(func: Callable) -> Callable:
    @wraps(func)
    def inner(*args, **kwargs) -> str:
        try:
            return func(*args, **kwargs)

        except (NameValidationException, PhoneValidationException, BirthdayValidationException) as e:
            return str(e)
        
        except ValueError as e:
            # wrong number of args for add/change (unpacking error)
            if func.__name__ == "add_contact":
                return "Give me name and phone please."
            if func.__name__ == "add_birthday":
                return "Give me name and birth date please."
            if func.__name__ == "change_contact":
                return "Give me name, old and new phone numbers please."
            return "Enter the argument for the command"

        except IndexError as e:
            # missing name for phone command (args[0])
            if func.__name__ in ("show_phone", "show_birthday"):
                return "Enter user name."
            return "Enter the argument for the command."

        except KeyError:
            return "Contact not found"

        except Exception as e:
            return f"Unexpected error: {e}"

    return inner


def parse_input(user_input: str) -> tuple[str, list[str]]:    
    parts = user_input.strip().split()
    if not parts:
        return "", []
    cmd, *args = parts
    return cmd.lower(), args

@input_error
def hello(args: list[str], book: AddressBook) -> str:
    return "How can I help you?"

@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    name, phone = args  # may raise ValueError
    record = book.find(name)
    if not record:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
        return 'Contact added.'    
    record.add_phone(phone)
    return "Phone added to existing contact."


@input_error
def change_contact(args: list[str], book: AddressBook) -> str:
    name, old_phone, new_phone = args  # may raise ValueError
    record = book.find(name)
    if not record:
        raise KeyError
    record.edit_phone(old_phone, new_phone)    
    return "Contact updated."


@input_error
def show_phone(args: list[str], book: AddressBook) -> str:
    name = args[0]          # may raise IndexError
    record = book.find(name)
    if not record:
        raise KeyError
    return str(record)

@input_error
def show_all(args: list[str], book: AddressBook) -> str:
    if len(book.data) == 0:
        return "No contacts saved."
    return "\n".join([str(record) for record in book.data.values()])

@input_error
def show_birthday(args: list[str], book: AddressBook) -> str:
    name = args[0]          # may raise IndexError
    record = book.find(name)
    if not record:
        raise KeyError
    if not record.birthday:
        return "Birthday not set."
    return record.birthday.value

@input_error
def add_birthday(args: list[str], book: AddressBook) -> str:
    name, birthday = args  # may raise ValueError
    record = book.find(name)
    if not record:
        raise KeyError
    record.add_birthday(birthday)
    return "Birthday added."

@input_error
def birthdays(args: list[str], book: AddressBook) -> str:
    birthdays = book.get_upcoming_birthdays()
    if len(birthdays) == 0:
        return 'Upcoming birthdays not found.'
    
    return "\n".join([f"{item['name']}: {item['congratulation_date']}" for item in birthdays])

def build_handlers() -> dict[str, Callable[[list[str], dict[str, str]], str]]:
    return {
        "hello": hello,
        "add": add_contact,
        "change": change_contact,
        "phone": show_phone,
        "all": show_all,
        "add-birthday": add_birthday,
        "show-birthday": show_birthday,
        "birthdays": birthdays
    }

def main():
    book = AddressBook()
    handlers = build_handlers()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)
        if command in ["close", "exit"]:
            print("Good bye!")
            break
        
        handler = handlers.get(command)
        if handler is None:
            print("Invalid command.")
            continue
        
        result = handler(args, book)
        print(result)    
        
            
if __name__ == '__main__':
    main()