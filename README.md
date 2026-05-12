# HostelFinder

This is the HostelFinder project.

## Prerequisitespip install -r requirements.txt
- **Python 3.x** installed on your system.
- **VS Code** (recommended) or any other code editor.

## How to Run Manually in VS Code

1.  **Open the Project**:
    - Open VS Code.
    - Go to **File > Open Folder**.
    - Select this folder (`HostelFinderNew`).

2.  **Open Terminal**:
    - Press `Ctrl + ~` (tilde) or go to **Terminal > New Terminal**.

3.  **Install Dependencies**:
    - Run the following command to install required packages (Django, Pillow, etc.):
      ```bash
      pip install -r requirements.txt
      ```

4.  **Run Migrations (Optional but Recommended)**:
    - This ensures your database is set up correctly.
      ```bash
      python manage.py migrate
      ```

5.  **Start the Server**:
    - Run the command:
      ```bash
      python manage.py runserver
      ```

6.  **Access the Website**:
    - Hold `Ctrl` and click the link `http://127.0.0.1:8000/` shown in the terminal, or copy-paste it into your browser.

## Features
- **User Side**: Search hostels, book with referral codes (`WELCOME500`, `INVITE10`), view bookings.
- **Admin Side**: Log in as owner, manage hostels, approve/reject bookings (`Pending` -> `Confirmed`).
- **Dashboard**: Live statistics and earnings overview.

## Admin Credentials
- **Login URL**: `/ownerlogin` (or click "Login" -> "Owner")
- **Credentials**: (Use the ones you created during Signup or check the database)
