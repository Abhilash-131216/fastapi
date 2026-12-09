# FastAPI Authentication API

A learning project that builds a user signup and login API with FastAPI, MySQL, SQLAlchemy, password hashing, JWT access tokens, and role-protected routes.

## Setup on Windows

1. Install Python and MySQL Server. Create the database in MySQL:

   ```sql
   CREATE DATABASE fastapi_db;
   ```

2. Open Command Prompt or PowerShell in this project folder and create a virtual environment:

   ```powershell
   python -m venv myenv
   .\myenv\Scripts\activate
   python -m pip install -r requirements.txt
   ```

3. Create your local environment file and edit it with your MySQL password and a private random JWT secret:

   ```powershell
   Copy-Item .env.example .env
   ```

   Keep `.env` private; it is excluded from Git. Generate a JWT secret with:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

4. Create the tables and run the API:

   ```powershell
   python -m auth.auth_table
   python -m uvicorn auth.main:app --reload
   ```

5. Open <http://127.0.0.1:8000/docs> to try the endpoints.

## Main endpoints

- `POST /signup` creates a user account. New accounts receive the `user` role.
- `POST /login` checks the credentials and returns a JWT access token.
- `GET /protected` requires a valid bearer token.
- `GET /profile` is available to authenticated users.
- `GET /users/dashboard` requires the `admin` role.

Use a unique email address for each signup. Admin roles should be assigned by a trusted administrator, not through public signup.
