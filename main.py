from auth import register_user, login_user, view_logs

def main():
    while True:
        print("\n=== Secure Login System ===")
        print("1. Register")
        print("2. Login")
        print("3. View Logs")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            username = input("Enter username: ")
            password = input("Enter password: ")
            register_user(username, password)

        elif choice == "2":
            username = input("Enter username: ")
            password = input("Enter password: ")
            login_user(username, password)

        elif choice == "3":
            view_logs()

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("Invalid choice!")

main()
