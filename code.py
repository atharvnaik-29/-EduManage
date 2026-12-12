import json
from pathlib import Path
from abc import ABC, abstractmethod

database="school_data.json"
data={"student":[],"teacher":[]}

if Path(database).exists():
    with open(database,"r") as f:
        content=f.read()
        if content:
            data= json.loads(content)



def save():
    with open (database,"w") as f:
        json.dump(data,f,indent=4)

class person(ABC):

    @abstractmethod
    def get_role(self):
        pass

    @abstractmethod
    def register(self):
        pass

    @abstractmethod
    def details(self):
        pass
   

    @staticmethod
    def validate(email):
        if "@" in email and "."in email:
            return True

        else:
            return False



class student(person):


    def get_role(self):
        return "student"

    def register(self):
        name=input("enter your name:")
        age=int(input("enter your agea:"))
        roll_no=int(input("enter your roll no.:"))
        email=input("enter your mail:")

        if not person.validate(email) :
            print("invalid email")
            return 
        

        for i in data["student"]:
            if i['roll_no']==roll_no:
                print("student already registered")
                return


        data['student'].append({
            "name" :name,
            "age":age,
            "roll_no":roll_no,
            "email":email,
            "grade":{}
            
        })

        save()
        print("the student registered succesfully")

    def add_grades(self):
        roll_no= int(input("enter your roll no.:"))
        subject=input("enter the subject: ")
        marks=float(input("enter your marks:"))

        for i in data['student']:
            if i['roll_no']==roll_no:
                i['grade'][subject]=marks
                save()
                print("grades entered sucessfully")
                return
        print("student not found")

    def details(self):
        roll_no=int(input("enter your roll no. :"))

        for i in data['student']:
            if i['roll_no']==roll_no:
                grade=i['grade']
                avg= sum(grade.values())/len(grade) if grade else 0

                print(f"\n name| : {i['name']}")
                print(f"roll_no: {i['roll_no']}")
                print(f"grades:{grade}")
                print(f"average:{avg}")
                return




class teacher(person):

    def get_role(self):
            return "teacher"

    def register(self):
            name=input("enter your name:")
            age=int(input("enter your agea:"))
            emp_id=int(input("enter your emp no.:"))
            subject=input("enter your subject:")
            email=input("enter your mail:")
    
            if  not person.validate(email) :
                print("invalid email")
                return 
             
    
            for i in data["teacher"]:
                if i['emp_id']==emp_id:
                    print("teacher already registered")
                    return


            data['teacher'].append({
                        "name" :name,
                        "age":age,
                        "emp_id":emp_id,
                        "email":email,
                        "subject":subject
                        
                    })
            save()
            print("teachr registered succesfully")

    def details(self):
        emp_id=int(input("enter your emp id  :"))
        
        for i in data['teacher']:
                    if i['emp_id']==emp_id:
                       
        
                        print(f"\n name| : {i['name']}")
                        print(f"emp_id: {i['emp_id']}")
                        print(f"age: {i['age']}")
                        print(f"subject :{i['subject']}")
                        return
        
        
stu=student()
tech=teacher()   



print("press 1 to resigester a student:")
print("press 2 to resigester a teacher:")
print("press 3 to resigester a student's grades:")
print("press 4 to get a student's details :")
print("press 5 to get a teacher's details: ")

choice=int(input("enter your choice:"))

if choice==1:
    stu.register()

elif choice==2:
    tech.register()

elif choice==3:
    stu.add_grades()

elif choice==4:
    stu.details()

elif choice==5:
    tech.details()