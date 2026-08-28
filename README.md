# SecureCorp Employee Portal — Cookie Poisoning CTF

A beginner-friendly web exploitation challenge focused on **Cookie Poisoning** and **Session Tampering**.

## Challenge Overview

SecureCorp has implemented an employee portal with role-based access control.
Your task is to:
1. Log in as a regular employee
2. Analyze the session cookie
3. Escalate your privileges to admin
4. Access the admin panel
5. Capture the flag

## Default Credentials

| Username | Password |
|----------|----------|
| employee | employee123 |

## Flag Format

Custom format: `msg{XXXXX-XXX-XXXXX}`

## Setup

```bash
# Install dependencies
pip install flask

# Run the application
python app.py
```

Access the application at: http://127.0.0.1:5000

## Vulnerability

The session cookie is Base64-encoded JSON but **not signed or encrypted**.
Any user can decode the cookie, modify the role, and re-encode it to
escalate privileges.

## How to Solve

1. Log in as employee to receive a `user_session` cookie.
2. Decode it: `echo <cookie> | base64 -d`
3. Change `"role": "employee"` to `"role": "admin"`.
4. Re-encode: `echo -n '<json>' | base64`
5. Send the tampered cookie to `/admin` to retrieve the flag.

## Skills Learned

- Cookie analysis
- Base64 encoding/decoding
- Session tampering
- Privilege escalation
- Client-side security vulnerabilities

## Disclaimer

This application is intentionally vulnerable for educational purposes only.
Do not deploy in production.