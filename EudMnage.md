# EduManage

A command-line school management system written in Python to practise object-oriented programming. It registers students and teachers, records grades and stores everything in a JSON file.

## Features

- Register a student (name, age, roll number, email)
- Register a teacher (name, age, employee ID, subject, email)
- Add a student's marks for a subject
- View a student's grades and average
- View a teacher's details
- Basic email check and duplicate roll number / employee ID check

## OOP concepts used

| Concept | Where |
|---|---|
| Abstraction | `person` is an abstract base class with `get_role`, `register` and `details` |
| Inheritance | `student` and `teacher` inherit from `person` |
| Polymorphism | Each subclass has its own `register` and `details` |
| Static method | `person.validate()` checks the email |

## Requirements

Python 3. No external libraries are needed.

## How to run

```bash
git clone https://github.com/atharvnaik-29/-EduManage.git
cd ./-EduManage
python code.py
```

## Usage

The program shows a menu, performs one action and then exits.

| Choice | Action |
|---|---|
| 1 | Register a student |
| 2 | Register a teacher |
| 3 | Add a student's grade |
| 4 | View a student's details |
| 5 | View a teacher's details |

## Data storage

Data is saved in `school_data.json`, which is created on the first successful registration.

```json
{
    "student": [
        {
            "name": "Sample Student",
            "age": 18,
            "roll_no": 1,
            "email": "student@example.com",
            "grade": { "maths": 85.0 }
        }
    ],
    "teacher": []
}
```

## Limitations

- Entering text where a number is expected stops the program with an error.
- Searching for a student or teacher that does not exist shows no message.
- The email check only looks for `@` and `.`.

## Future improvements

- Keep the menu running until the user chooses to exit
- Handle invalid input
- Add options to update and delete records
- Build a web interface
