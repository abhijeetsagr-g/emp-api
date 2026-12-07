# Employee CRUD API

_Flask, MongoDB, JWT, Swagger._

A simple CRUD REST API that simulates an employee management system.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # sh (activate.fish for fish)
pip install -r requirements.txt
cp .env.example .env      # then set JWT_SECRET_KEY
python seed.py            # to fill with dummy accounts for testing
python run.py
```

Swagger: <http://127.0.0.1:5000/docs>

## Test logins (password: Pass@123)

admin@ / manager@ / team_lead@ / developer@ / intern@ example.com

Log in via /auth/login, copy the access_token, click Authorize and paste it.
Tokens expire after 15 minutes.

## Endpoints

| Method | Route | Access |
| --- | --- | --- |
| POST | /auth/login | anyone |
| GET | /auth/me | logged in |
| POST | /employees/create | admin, hr |
| PATCH | /employees/{emp_id} | admin, hr (only admin can edit an admin) |
| DELETE | /employees/{emp_id} | admin (not self) |
| PATCH | /employees/{emp_id}/role | admin (not self) |
| GET | /employees/{emp_id}/salary | admin, hr, self |

## Design decisions

- Soft delete, so that records stays in database
- New employees start as intern, so that both HR and admin can create an employee but only an admin can assign a role
- Passwords are hashed
- User is re-checked in the database on every request

## Assumptions and limitations

- Role names and salary numbers are made up
- Level shows rank; pay comes from the role's base and allowance
- Deleted employees' emails can't be reused
- No change-password or refresh token yet
