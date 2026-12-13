# VerifyAI — Test Accounts

## 1. Test Account Overview

VerifyAI does not include pre-created demo credentials. Test accounts must be registered through the application's registration endpoint or registration page.

For security reasons, users should create dedicated test accounts with unique passwords. Do not use personal account credentials or sensitive information during testing.

## 2. Create a Normal User Account

### Using the Registration Page

1. Start the backend and frontend using the instructions in `docs/SETUP.md`.
2. Open `http://localhost:3000/register`.
3. Enter a valid email address, full name, and password.
4. Submit the registration form.
5. Sign in at `http://localhost:3000/login`.

Newly registered accounts are assigned the `user` role by default.

### Using the Backend API

A normal user account can also be created through the API.

**Endpoint:** `POST /api/auth/register`

Example request:

```json
{
  "email": "verifyai.demo@example.com",
  "full_name": "VerifyAI Demo User",
  "password": "YourUniqueTestPassword"
}
```

The backend hashes the password before storing it in the database and returns an access token upon successful registration.

To sign in:

**Endpoint:** `POST /api/auth/login`

Example request:

```json
{
  "email": "verifyai.demo@example.com",
  "password": "YourUniqueTestPassword"
}
```

A successful login returns an access token and the authenticated user's information.

## 3. Create a Reviewer Test Account

Reviewer role assignment is controlled by the backend environment variable `BOOTSTRAP_REVIEWER_EMAIL`.

### Configuration

1. Stop the backend server.
2. Open `backend/.env`.
3. Set the following environment variable to the email address intended for the reviewer account:

```dotenv
BOOTSTRAP_REVIEWER_EMAIL=reviewer-demo@example.com
```

4. Restart the backend server.
5. Register a new account using the exact email address configured in `BOOTSTRAP_REVIEWER_EMAIL`.
6. The registration endpoint assigns the `reviewer` role to the account.
7. Verify the assigned role using the authenticated user endpoint:

**Endpoint:** `GET /api/auth/me`

The response should include the user's email, full name, and role.

### Security Considerations

- The reviewer account must be registered after configuring `BOOTSTRAP_REVIEWER_EMAIL`.
- Existing accounts are not automatically promoted to reviewer when the environment variable is changed.
- Remove or disable the reviewer bootstrap configuration after creating the reviewer account.
- Do not expose reviewer credentials or environment variables in a public repository.
- Reviewer permissions should be protected by backend authorization checks.

## 4. Test Account Acceptance Scenarios

| Test Scenario | Account Role | Expected Result |
|---|---|---|
| Register a new account | User | Account is created successfully |
| Sign in with valid credentials | User | Access token is returned |
| Sign in with invalid credentials | User | Authentication fails |
| Retrieve authenticated user information | User | User details and role are returned |
| Submit an answer for verification | User | Verification result is generated |
| View verification history | User | User's verification records are displayed |
| Access reviewer-only functionality | Reviewer | Access is granted if reviewer authorization is implemented |
| Attempt reviewer functionality as a normal user | User | Access is denied if reviewer authorization is implemented |

## 5. Submission Guidelines

For project evaluation, the following screenshots may be included:

- Registration page
- Login page
- Normal user dashboard
- Successful verification result
- Verification history
- Reviewer dashboard, if implemented

Use fictional or public sample content during testing. Do not include confidential information or actual user credentials in screenshots or public documentation.

Test account credentials should be provided separately and securely when required by the evaluator.