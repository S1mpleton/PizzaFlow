from getpass import getpass

from pydantic import ValidationError
from sqlmodel import Session

from domain.users import CreateUserData
from infrastructure.database.config import engine
from services.users import create_admin


def input_password() -> str:
    while True:
        password = getpass("Password: ")

        if len(password) < 6:
            print("Password must contain at least 6 characters")
            continue

        confirm_password = getpass("Confirm password: ")

        if password != confirm_password:
            print("Passwords do not match")
            continue

        return password


def main():
    data: dict[str, str] = {}

    while True:
        if "email" not in data:
            data["email"] = input("Email: ").strip()

        if "nickname" not in data:
            data["nickname"] = input("Nickname [Guest]: ").strip() or "Guest"

        if "password" not in data:
            data["password"] = input_password()

        try:
            user_data = CreateUserData.model_validate(data)

        except ValidationError as error:
            for field_error in error.errors():
                field = str(field_error["loc"][0])

                print(f"{field}: {field_error['msg']}")

                data.pop(field, None)

            continue

        with Session(engine) as session:
            try:
                admin = create_admin(
                    session=session,
                    email=user_data.email,
                    nickname=user_data.nickname,
                    password=user_data.password,
                )

            except ValueError as error:
                print(error)

                data.pop("email", None)
                continue

            print(f"Administrator created: {admin.email}")
            break


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nAdministrator creation cancelled")
