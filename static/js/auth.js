(function () {
    "use strict";

    var NAME_RE = /^[A-Za-z][A-Za-z .'\-]{1,79}$/;
    var EMAIL_RE = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/;
    var SPECIAL_RE = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/;

    function setError(field, message) {
        var node = document.querySelector('[data-error-for="' + field + '"]');
        if (node) {
            node.textContent = message || "";
        }
    }

    function getInput(id) {
        return document.getElementById(id);
    }

    function validateName(value) {
        if (!value.trim()) return "Full name is required.";
        if (!NAME_RE.test(value.trim())) {
            return "Use 2-80 characters: letters, spaces, apostrophes, hyphens, periods.";
        }
        return "";
    }

    function validateEmail(value) {
        if (!value.trim()) return "Email address is required.";
        if (!EMAIL_RE.test(value.trim())) return "Enter a valid email address.";
        return "";
    }

    function passwordChecks(value) {
        return {
            length: value.length >= 8 && value.length <= 64,
            upper: /[A-Z]/.test(value),
            lower: /[a-z]/.test(value),
            digit: /\d/.test(value),
            special: SPECIAL_RE.test(value)
        };
    }

    function validatePassword(value, email, name) {
        var checks = passwordChecks(value);
        var failed = Object.keys(checks).filter(function (key) { return !checks[key]; });
        if (failed.length) return "Password does not meet all requirements.";
        if (/\s/.test(value)) return "Password must not contain whitespace.";
        if (email && value.toLowerCase().indexOf(email.split("@")[0].toLowerCase()) !== -1) {
            return "Password must not contain your email name.";
        }
        if (name) {
            var parts = name.split(/\s+/);
            for (var i = 0; i < parts.length; i += 1) {
                if (parts[i].length >= 3 &&
                    value.toLowerCase().indexOf(parts[i].toLowerCase()) !== -1) {
                    return "Password must not contain your name.";
                }
            }
        }
        return "";
    }

    function paintRules(value) {
        var checks = passwordChecks(value);
        document.querySelectorAll("#password-rules li").forEach(function (item) {
            var key = item.getAttribute("data-rule");
            item.classList.toggle("ok", Boolean(checks[key]));
        });
    }

    var registerForm = document.getElementById("register-form");
    if (registerForm) {
        var passwordField = getInput("password");
        var nameField = getInput("full_name");
        var emailField = getInput("email");
        var confirmField = getInput("confirm_password");

        passwordField.addEventListener("input", function () {
            paintRules(passwordField.value);
        });

        registerForm.addEventListener("submit", function (event) {
            var errors = 0;
            var nameError = validateName(nameField.value);
            var emailError = validateEmail(emailField.value);
            var passwordError = validatePassword(
                passwordField.value, emailField.value, nameField.value);

            setError("full_name", nameError);
            setError("email", emailError);
            setError("password", passwordError);

            if (nameError) errors += 1;
            if (emailError) errors += 1;
            if (passwordError) errors += 1;

            if (confirmField.value !== passwordField.value || !confirmField.value) {
                setError("confirm_password", "Passwords do not match.");
                errors += 1;
            } else {
                setError("confirm_password", "");
            }

            if (errors > 0) {
                event.preventDefault();
            }
        });
    }

    var loginForm = document.getElementById("login-form");
    if (loginForm) {
        loginForm.addEventListener("submit", function (event) {
            var errors = 0;
            var emailError = validateEmail(getInput("email").value);
            var passwordValue = getInput("password").value;

            setError("email", emailError);
            if (emailError) errors += 1;

            if (!passwordValue) {
                setError("password", "Password is required.");
                errors += 1;
            } else {
                setError("password", "");
            }

            if (errors > 0) {
                event.preventDefault();
            }
        });
    }
})();