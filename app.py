#!/usr/bin/env python3
"""
SecureCorp Employee Portal - Intentionally Vulnerable
Cookie Poisoning CTF Challenge
Flag: msg{Naazoh-The-Alien}
"""

import base64
import json
import uuid
from flask import Flask, request, make_response, render_template_string, redirect

app = Flask(__name__)
app.secret_key = "super_secret_key_12345"  # Not used for signing (vulnerable!)

# Hidden flag
FLAG = "msg{Naazoh-The-Alien}"

# HTML template
TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SecureCorp Employee Portal</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        .container { margin-top: 50px; }
        .sidebar { background: #f8f9fa; padding: 20px; border-radius: 5px; }
        .logo { width: 30px; height: 30px; background: #007bff; border-radius: 5px;
                display: flex; align-items: center; justify-content: center;
                font-weight: bold; color: white; }
        .admin-badge { background: #dc3545; color: white; padding: 2px 8px; border-radius: 3px; }
        .employee-badge { background: #28a745; color: white; padding: 2px 8px; border-radius: 3px; }
        .flag-display { font-size: 1.2em; font-weight: bold; color: #dc3545; }
    </style>
</head>
<body>
    <nav class="navbar navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">
                <div class="logo d-inline-block align-text-top me-2">SC</div>
                SecureCorp Employee Portal
            </a>
            {% if user %}
            <span class="navbar-text">
                {{ user['email'] }}
                <span class="{{ 'admin-badge' if user['role'] == 'admin' else 'employee-badge' }}">
                    {{ user['role'] }}
                </span>
                <a href="/logout" class="btn btn-outline-light btn-sm ms-2">Logout</a>
            </span>
            {% endif %}
        </div>
    </nav>

    <div class="container">
        {% if not user %}
            <!-- Login Form -->
            <div class="row justify-content-center">
                <div class="col-md-6">
                    <div class="text-center mb-4">
                        <div style="font-size: 2em; font-weight: bold; color: #333;">SecureCorp</div>
                        <p class="text-muted">Employee Authentication System</p>
                    </div>
                    <div class="card">
                        <div class="card-header">Employee Login</div>
                        <div class="card-body">
                            {% if error %}
                            <div class="alert alert-danger">{{ error }}</div>
                            {% endif %}
                            <form method="POST" action="/">
                                <div class="mb-3">
                                    <label for="username" class="form-label">Username</label>
                                    <input type="text" class="form-control" id="username"
                                           name="username" value="employee" required>
                                </div>
                                <div class="mb-3">
                                    <label for="password" class="form-label">Password</label>
                                    <input type="password" class="form-control"
                                           id="password" name="password" value="employee123" required>
                                </div>
                                <button type="submit" class="btn btn-primary w-100">Login</button>
                            </form>
                            <hr>
                            <div class="text-center">
                                <small class="text-muted">Default credentials: employee / employee123</small>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        {% else %}
            <!-- Dashboard -->
            <div class="row">
                <div class="col-md-3">
                    <div class="sidebar">
                        <h5>Navigation</h5>
                        <div class="list-group">
                            <a href="/" class="list-group-item list-group-item-action active">Dashboard</a>
                            <a href="/documents" class="list-group-item list-group-item-action">Documents</a>
                            <a href="/profile" class="list-group-item list-group-item-action">My Profile</a>
                            {% if user['role'] == 'admin' %}
                            <a href="/admin" class="list-group-item list-group-item-action text-danger">
                                Admin Panel
                            </a>
                            {% endif %}
                        </div>
                    </div>
                </div>
                <div class="col-md-9">
                    {% if user['role'] == 'admin' %}
                        <!-- Admin View -->
                        <div class="alert alert-success">
                            <h4>Administrator Access Granted</h4>
                            <p>Welcome to the SecureCorp admin panel.</p>
                        </div>
                        <div class="card">
                            <div class="card-header bg-danger text-white">
                                Sensitive Information
                            </div>
                            <div class="card-body">
                                <div class="alert alert-danger">
                                    <strong>FLAG:</strong><br>
                                    <span class="flag-display">{{ flag }}</span>
                                </div>
                            </div>
                        </div>
                    {% else %}
                        <!-- Employee View -->
                        <div class="alert alert-info">
                            <h4>Welcome, {{ user['username'] }}!</h4>
                            <p>Your access level is restricted to employee resources only.</p>
                        </div>
                        <div class="card">
                            <div class="card-header">Employee Resources</div>
                            <div class="card-body">
                                <ul class="list-group">
                                    <li class="list-group-item">Company Handbook 2026</li>
                                    <li class="list-group-item">IT Support Request Form</li>
                                    <li class="list-group-item">Health Benefits Information</li>
                                    <li class="list-group-item">Parking Permit Application</li>
                                </ul>
                                <div class="alert alert-warning mt-3">
                                    <small>
                                        <strong>Note:</strong> Admin resources are restricted
                                        to authorized personnel only.
                                    </small>
                                </div>
                            </div>
                        </div>
                    {% endif %}
                </div>
            </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

# ============================================
# VULNERABLE: Cookie encoding/decoding functions
# ============================================

def create_cookie(user_id, username, role, email):
    """Create a Base64-encoded session cookie (VULNERABLE - not signed)"""
    user_data = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "email": email
    }
    json_str = json.dumps(user_data)
    encoded = base64.b64encode(json_str.encode()).decode()
    return encoded


def decode_cookie(cookie_value):
    """Decode the Base64 session cookie (VULNERABLE - no signature verification)"""
    try:
        # Add padding if needed
        padding = "=" * ((4 - len(cookie_value) % 4) % 4)
        cookie_value += padding

        # Decode Base64
        decoded_bytes = base64.b64decode(cookie_value)
        decoded_str = decoded_bytes.decode('utf-8')

        # Parse JSON
        user_data = json.loads(decoded_str)
        return user_data
    except Exception as e:
        return None


# ============================================
# ROUTES
# ============================================

@app.route('/', methods=['GET', 'POST'])
def index():
    user = None

    # Check if user is already logged in via cookie
    user_session = request.cookies.get('user_session')
    if user_session:
        user = decode_cookie(user_session)

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        # Simple authentication (intentionally basic)
        if username == 'employee' and password == 'employee123':
            # Create cookie for employee
            cookie_value = create_cookie(1001, username, 'employee',
                                         f'{username}@securecorp.local')

            response = make_response(redirect('/'))
            response.set_cookie('user_session', cookie_value, max_age=3600)
            return response
        else:
            return render_template_string(TEMPLATE, user=None,
                                         error="Invalid credentials", flag=FLAG)

    return render_template_string(TEMPLATE, user=user, error=None, flag=FLAG)


@app.route('/logout')
def logout():
    response = make_response(redirect('/'))
    response.delete_cookie('user_session')
    return response


@app.route('/documents')
def documents():
    user_session = request.cookies.get('user_session')
    user = decode_cookie(user_session) if user_session else None

    if not user:
        return redirect('/')

    # Both employees and admins can access documents
    return render_template_string(TEMPLATE.replace(
        'Employee Resources', 'Company Documents'
    ), user=user, error=None, flag=FLAG)


@app.route('/profile')
def profile():
    user_session = request.cookies.get('user_session')
    user = decode_cookie(user_session) if user_session else None

    if not user:
        return redirect('/')

    return render_template_string(TEMPLATE.replace(
        'Employee Resources', 'My Profile'
    ), user=user, error=None, flag=FLAG)


@app.route('/admin')
def admin():
    user_session = request.cookies.get('user_session')
    user = decode_cookie(user_session) if user_session else None

    if not user:
        return redirect('/')

    # Check if user is admin
    if user.get('role') == 'admin':
        return render_template_string(TEMPLATE, user=user, error=None, flag=FLAG)
    else:
        # Access denied
        return render_template_string(TEMPLATE.replace(
            'Employee Resources', 'Access Denied - Admin Only'
        ), user=user, error=None, flag=FLAG)


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("  SecureCorp Employee Portal - CTF Challenge")
    print("  Vulnerability: Cookie Poisoning")
    print("  Default Credentials: employee / employee123")
    print("  Target: http://127.0.0.1:5000")
    print("  Flag Format: msg{XXXXX-XXX-XXXXX}")
    print("=" * 60 + "\n")
    app.run(debug=False, host='0.0.0.0', port=5000)