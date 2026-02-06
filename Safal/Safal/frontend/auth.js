/**
 * Authentication JavaScript Module
 * Handles user authentication with Django REST Framework backend
 */

// API Base URL - Configure this to match your Django backend
const API_URL = 'http://127.0.0.1:8000/api/auth/';

/**
 * Get the authentication token from storage
 * @returns {string|null} The token or null
 */
function getToken() {
    return localStorage.getItem('token') || sessionStorage.getItem('token');
}

/**
 * Get the current user from storage
 * @returns {object|null} The user object or null
 */
function getCurrentUser() {
    const user = localStorage.getItem('user') || sessionStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

/**
 * Check if user is authenticated
 * @returns {boolean}
 */
function isAuthenticated() {
    return !!getToken();
}

/**
 * Logout user
 */
function logout() {
    const token = getToken();
    
    // Call logout API if token exists
    if (token) {
        fetch(`${API_URL}logout/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ refresh_token: localStorage.getItem('refresh_token') || sessionStorage.getItem('refresh_token') })
        }).catch(console.error);
    }
    
    // Clear storage
    localStorage.removeItem('user');
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    sessionStorage.removeItem('user');
    sessionStorage.removeItem('token');
    sessionStorage.removeItem('refresh_token');
    
    // Redirect to login
    window.location.href = 'login.html';
}

/**
 * Update user info in storage
 * @param {object} userData - Updated user data
 */
function updateUser(userData) {
    const currentUser = getCurrentUser();
    if (currentUser) {
        const updatedUser = { ...currentUser, ...userData };
        if (localStorage.getItem('user')) {
            localStorage.setItem('user', JSON.stringify(updatedUser));
        } else {
            sessionStorage.setItem('user', JSON.stringify(updatedUser));
        }
    }
}

// ==================== SIGNUP FORM ====================
const signupForm = document.getElementById('signupForm');
if (signupForm) {
    signupForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const fullName = document.getElementById('fullName').value.trim();
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        const role = document.getElementById('role').value;

        const errorMessage = document.getElementById('errorMessage');
        const successMessage = document.getElementById('successMessage');

        errorMessage.style.display = 'none';
        successMessage.style.display = 'none';

        // Validate passwords match
        if (password !== confirmPassword) {
            errorMessage.textContent = 'Passwords do not match!';
            errorMessage.style.display = 'block';
            return;
        }

        // Validate password length
        if (password.length < 6) {
            errorMessage.textContent = 'Password must be at least 6 characters!';
            errorMessage.style.display = 'block';
            return;
        }

        const submitBtn = signupForm.querySelector('button[type="submit"]');
        const originalBtnText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Creating Account...';
        submitBtn.disabled = true;

        try {
            const response = await fetch(`${API_URL}signup/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    full_name: fullName,
                    email,
                    password,
                    password_confirm: confirmPassword,
                    role
                })
            });

            const data = await response.json();

            if (response.ok) {
                successMessage.textContent = 'Account created successfully! Redirecting to login...';
                successMessage.style.display = 'block';
                setTimeout(() => window.location.href = 'login.html', 2000);
            } else {
                const message = data.detail || Object.values(data).flat().join(', ');
                errorMessage.textContent = message;
                errorMessage.style.display = 'block';
            }
        } catch (error) {
            console.error('Signup Error:', error);
            errorMessage.textContent = 'Cannot connect to server. Make sure Django backend is running!';
            errorMessage.style.display = 'block';
        } finally {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    });
}

// ==================== LOGIN FORM ====================
const loginForm = document.getElementById('loginForm');
if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const rememberMe = document.getElementById('rememberMe') ? document.getElementById('rememberMe').checked : false;
        const errorMessage = document.getElementById('errorMessage');

        errorMessage.style.display = 'none';

        const submitBtn = loginForm.querySelector('button[type="submit"]');
        const originalBtnText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';
        submitBtn.disabled = true;

        try {
            const response = await fetch(`${API_URL}login/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });

            const data = await response.json();

            if (response.ok) {
                const userData = {
                    id: data.id,
                    email: data.email,
                    full_name: data.full_name || '',
                    username: data.username || email.split('@')[0],
                    role: data.role || 'recruiter'
                };

                if (rememberMe) {
                    localStorage.setItem('user', JSON.stringify(userData));
                    if (data.token) localStorage.setItem('token', data.token);
                    if (data.refresh_token) localStorage.setItem('refresh_token', data.refresh_token);
                } else {
                    sessionStorage.setItem('user', JSON.stringify(userData));
                    if (data.token) sessionStorage.setItem('token', data.token);
                    if (data.refresh_token) sessionStorage.setItem('refresh_token', data.refresh_token);
                }

                window.location.href = 'index.html';
            } else {
                const message = data.detail || 'Login failed. Please try again.';
                errorMessage.textContent = message;
                errorMessage.style.display = 'block';
            }
        } catch (error) {
            console.error('Login Error:', error);
            errorMessage.textContent = 'Cannot connect to server. Make sure Django backend is running!';
            errorMessage.style.display = 'block';
        } finally {
            submitBtn.innerHTML = originalBtnText;
            submitBtn.disabled = false;
        }
    });
}

// Export functions for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        getToken,
        getCurrentUser,
        isAuthenticated,
        logout,
        updateUser,
        API_URL
    };
}
