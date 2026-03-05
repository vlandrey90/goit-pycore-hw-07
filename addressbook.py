from datetime import datetime, timedelta
from collections import UserDict
import re

class PhoneValidationException(Exception):
    pass

class NameValidationException(Exception):
    pass

class BirthdayValidationException(Exception):
    pass

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    
    def __init__(self, value):
        self._value = None
        super().__init__(value)

    @property
    def value(self):
        return self._value
            
    @value.setter
    def value(self, value):
        if not value.strip():
            raise NameValidationException("Name can't be empty.")
        self._value = value

class Phone(Field):
    
    def __init__(self, value):
        self._value = None
        super().__init__(value)

    @property
    def value(self):
        return self._value
            
    @value.setter
    def value(self, value):
        self.validate_phone(value)
        self._value = value
    
    @staticmethod        
    def validate_phone(phone):
        if not re.fullmatch(r'\d{10}',phone): 
            raise PhoneValidationException('Please, enter correct phone number (10 digits length).')

class Birthday(Field):
    date_format = '%d.%m.%Y'
    
    def __init__(self, value):
        self._value = None
        super().__init__(value)

    @property        
    def value(self):
        return self._value.strftime(Birthday.date_format)
    
    @value.setter
    def value(self, value):
        try:
            date = datetime.strptime(value,Birthday.date_format).date()
            if date > datetime.today().date():
                raise BirthdayValidationException("Date of birth in the future. Please enter a valid date.")        
            self._value = date  
        except ValueError:
            raise BirthdayValidationException("Invalid date format. Use DD.MM.YYYY")
        
class Record:
    
    def __init__(self, name:str):
        self.name = Name(name)
        self.phones = []
        self.birthday = None
        
    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"    
    
    def add_phone(self, phone_number: str) -> None:
        if self.find_phone(phone_number):
            raise PhoneValidationException('Phone has already added to contact.')
        self.phones.append(Phone(phone_number))
    
    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        if self.find_phone(new_phone):
            raise PhoneValidationException('Phone has already been added to the contact.')
        for idx, phone in enumerate(self.phones):
            if phone.value == old_phone:
                self.phones[idx] = Phone(new_phone)
                return None
        raise PhoneValidationException('Phone to change not found.')
    
    def find_phone(self, phone_number: str) -> Phone | None:
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None
            
    def remove_phone(self, phone_number: str) -> bool:
        before = len(self.phones)
        self.phones = [phone for phone in self.phones if phone.value != phone_number]
        return len(self.phones) != before
    
    def add_birthday(self, birthday: str) -> None:
        self.birthday = Birthday(birthday)          
    
class AddressBook(UserDict):
    
    def add_record(self,record:Record):
        self.data[record.name.value] = record
        
    def find(self, name: str) -> Record | None:
        return self.data.get(name)
    
    def delete(self, name: str) -> bool:
        return self.data.pop(name, None) is not None
    
    def get_upcoming_birthdays(self):
        upcoming_birthdays_list = []
        today = datetime.today().date()
        for record in self.data.values():
            if record.birthday:
                birth_date = datetime.strptime(record.birthday.value,Birthday.date_format).date()
                # birth_date = record.birthday.value
                birthday_this_year = birth_date.replace(year=today.year)
                if birthday_this_year < today:
                    birthday_this_year = birth_date.replace(year=today.year+1)
                
                if birthday_this_year <= today + timedelta(days=7):
                    congratulation_date = birthday_this_year
                    if birthday_this_year.isoweekday() == 6:
                        congratulation_date += timedelta(days=2)
                    elif birthday_this_year.isoweekday() == 7:    
                        congratulation_date += timedelta(days=1)
                        
                    upcoming_birthdays_list.append({
                        'name': record.name.value,
                        'congratulation_date': congratulation_date.strftime(Birthday.date_format)
                    })
                        
        return upcoming_birthdays_list