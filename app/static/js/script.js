
// =====================================
// REYNE — ОСНОВНЫЕ JAVASCRIPT ФУНКЦИИ
// =====================================

// Адрес Backend
const API_URL = "";

// Получение токена авторизации
function getToken() {
    return sessionStorage.getItem("access_token");
}

// Сохранение токена
function saveToken(token) {
    sessionStorage.setItem("access_token", token);
}

// Удаление токена (выход)
function logoutUser() {
    sessionStorage.removeItem("access_token");
    window.location.href = "/";
}

// Универсальный запрос к Backend
async function apiRequest(url, options = {}) {
    const headers = {
        ...(options.headers || {})
    };

    const token = getToken();

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const response = await fetch(API_URL + url, {
        ...options,
        headers
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.detail || "Произошла ошибка"
        );
    }

    return data;
}


// =====================================
// РЕГИСТРАЦИЯ
// =====================================

async function registerUser(name, email, password) {
    return await apiRequest("/auth/register", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            name: name,
            email: email,
            password: password
        })
    });
}


// =====================================
// АВТОРИЗАЦИЯ
// =====================================

async function loginUser(email, password) {

    const formData = new URLSearchParams();

    // FastAPI OAuth2 ожидает поле username
    formData.append("username", email);
    formData.append("password", password);

    const data = await apiRequest("/auth/login", {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: formData
    });

    saveToken(data.access_token);

    return data;
}


// =====================================
// ПОЛУЧЕНИЕ ДАННЫХ ПОЛЬЗОВАТЕЛЯ
// =====================================

async function getCurrentUser() {
    return await apiRequest("/auth/me");
}


// =====================================
// ПОЛУЧЕНИЕ УСЛУГ
// =====================================

async function getServices() {
    return await apiRequest("/services/");
}


// =====================================
// СОЗДАНИЕ ЗАПИСИ
// =====================================

async function createAppointment(
    serviceId,
    appointmentDate,
    comment = ""
) {
    return await apiRequest("/appointments/", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            service_id: Number(serviceId),
            appointment_date: appointmentDate,
            comment: comment
        })
    });
}


// =====================================
// МОИ ЗАПИСИ
// =====================================

async function getMyAppointments() {
    return await apiRequest("/appointments/my");
}


// =====================================
// ОТМЕНА ЗАПИСИ
// =====================================

async function cancelAppointment(appointmentId) {
    return await apiRequest(
        `/appointments/${appointmentId}`,
        {
            method: "DELETE"
        }
    );
}
