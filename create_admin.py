
import re
from getpass import getpass

from app import create_app
from app.extensions import db
from app.models import User


def promote_existing_account():

    app = create_app()

    with app.app_context():

        print("\n================================")
        print("   KINORA MASTER ADMIN SETUP")
        print("================================\n")

        mobile = input(
            "Enter your registered 10-digit mobile number: "
        ).strip()

        if not re.fullmatch(r"[6-9][0-9]{9}", mobile):
            print("Invalid mobile number.")
            return

        phone_number = "+91" + mobile

        user = User.query.filter_by(
            phone_number=phone_number
        ).first()

        if not user:
            print("No account found with this mobile number.")
            return

        if user.role == "master_admin":
            print("This account is already a Master Admin.")
            return

        if user.role != "user":
            print("This account cannot be promoted.")
            return

        if user.account_status != "active":
            print("This account is not active.")
            return

        existing_admin = User.query.filter_by(
            role="master_admin"
        ).first()

        if existing_admin:
            print("A Master Admin account already exists.")
            return

        password = getpass(
            "Enter your existing account password: "
        )

        if not user.check_password(password):
            print("Incorrect password. No changes were made.")
            return

        confirmation = input(
            "\nPromote this account to Master Admin? (yes/no): "
        ).strip().lower()

        if confirmation != "yes":
            print("Operation cancelled.")
            return

        try:

            user.role = "master_admin"

            db.session.commit()

            print("\nMaster Admin role assigned successfully.")
            print("Your existing account details are preserved.")

        except Exception:

            db.session.rollback()

            print("Unable to update account.")
            raise


if __name__ == "__main__":
    promote_existing_account()
