from pymongo import MongoClient
import re

client = MongoClient("mongodb://localhost:27017/")
db = client['banksystem']
accounts = db['allaccounts']


class Account:
    def __init__(self, name, password, email):
        self.name = name
        self.password = password
        self.email = email
        self.balance = 0
        self.transactions = []
    
    def deposit(self):
        try:
            amount = int(input("Enter the amount to deposit: "))
            if amount > 0:
                self.balance += amount
                self.transactions.append(f"Deposited amount {amount}")
                self.store_db()
                print(f"{amount} credited successfully. \nYour current balance: {self.balance}")
            else:
                print("Amount must be greater than 0.")
        except ValueError:
            print("Invalid input. Please enter a number.")
        
    def withdraw(self):
        try:
            amount = int(input("Enter withdrawal amount: "))
            if amount <= 0:
                print("Amount must be greater than 0.")
            elif amount > self.balance:
                print("Insufficient balance.")
            else:
                self.balance -= amount
                self.transactions.append(f"Withdrawn amount {amount}")
                self.store_db()
                print(f"{amount} debited successfully. \nYour current balance: {self.balance}")
        except ValueError:
            print("Invalid input. Please enter a number.")

    def transfer(self):
        receiver_name = input("Enter receiver name: ")
        receiver_detail = accounts.find_one({"name": receiver_name})

        if receiver_name == self.name:
            print("You cannot transfer money to your own account.")
            return

        if receiver_detail is None:
            print("Receiver account not found. Please give a valid receiver username.")
            return
        
        try:
            amount = int(input("Enter amount to transfer: "))
            if amount <= 0:
                print("Amount must be greater than 0.")
            elif amount > self.balance:
                print("Insufficient balance.")
            else:
                self.balance -= amount
                self.transactions.append(f"Transferred successfully Rs. {amount} to {receiver_name}")
                self.store_db()

                receiver_bal = receiver_detail.get("balance", 0) + amount
                receiver_trans = receiver_detail.get("transactions", [])
                receiver_trans.append(f"Received Rs. {amount} from {self.name}")

                accounts.update_one(
                    {"name": receiver_name},
                    {"$set": {
                        "balance": receiver_bal,
                        "transactions": receiver_trans
                    }}
                )
                print(f"Successfully transferred Rs. {amount} to {receiver_name}.")

        except ValueError:
            print("Invalid input. Please enter a number.")
    
    def view_transactions(self):
        if not self.transactions:
            print("No transactions found.")
        else:
            print("Your Transaction History: \n")
            for txn in self.transactions:
                print(txn)
    
    def store_db(self):
        accounts.update_one(
            {"name": self.name},
            {"$set": {
                "balance": self.balance,
                "transactions": self.transactions
            }}
        )
    
    def view_balance(self):
        print(f"Hi {self.name}, your account balance is {self.balance}")
        

class Bank:

    def signup(self):
        name = input("Enter the username: ")
        if accounts.find_one({"name": name}):
            print("Username already exists. Please choose a new name.")
            return
        password = input("Enter your password: ")

        while True:
            email = input("Enter your valid email: ")
            if re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
                break
            else:
                print("Invalid email. Please enter a valid email.")

        new_account = {
            "name": name,
            "password": password,
            "email": email,
            "balance": 0,
            "transactions": []
        }
        accounts.insert_one(new_account)
        print(f"Account created successfully\nUsername: {name}\nEmail: {email}\nPassword: {password}")

    def login(self):
        checkname = input("Enter username: ")
        checkpass = input("Enter password: ")
        account_detail = accounts.find_one({"name": checkname, "password": checkpass})
        if account_detail:
            print(f"Welcome {account_detail['name']}")
            account = Account(
                name=account_detail['name'],
                password=account_detail['password'],
                email=account_detail['email']
            )
            account.balance = account_detail.get("balance", 0)
            account.transactions = account_detail.get("transactions", [])
            self.login_menu(account)
        else:
            print("Invalid username or password. Please try again.")
    
    def login_menu(self, account):
        while True:
            print("=== Login Menu ===\n1. View Balance\n2. Deposit\n3. Withdraw\n4. Transfer\n5. View Transactions\n6. Logout")
            try:
                option = int(input("Enter your option [1 - 6]: "))
            except ValueError:
                print("Please enter a valid number.")
                continue
            if option == 1:
                account.view_balance()
            elif option == 2:
                account.deposit()
            elif option == 3:
                account.withdraw()
            elif option == 4:
                account.transfer()
            elif option == 5:
                account.view_transactions()
            elif option == 6:
                print("Logging out")
                break
            else:
                print("Invalid choice. Please select option [1 - 6]")

bank = Bank()

while True:
    print("=== Welcome to DCKAP Bank ===\n1. Login\n2. Signup\n3. Exit")
    try:
        userinp = int(input("Enter your option: "))
    except ValueError:
        print("Invalid input.")
        continue

    if userinp == 1:
        print("Welcome to the login page")
        bank.login()
    elif userinp == 2:
        print("Welcome to the signup page")
        bank.signup()
    elif userinp == 3:
        print("Exiting. Goodbye")
        break
    else:
        print("Please select a valid option [1 - 3]")

