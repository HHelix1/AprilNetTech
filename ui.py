# ui.py
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db, EducationalProgram, Employee, TrainingAssignment, TrainingStatus
import os

router = APIRouter(prefix="/ui", tags=["UI"])

# Создаем директорию для шаблонов
TEMPLATES_DIR = "templates"
os.makedirs(TEMPLATES_DIR, exist_ok=True)

templates = Jinja2Templates(directory=TEMPLATES_DIR)


# Создаем HTML шаблоны
def create_templates():
    # Главная страница
    index_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Система учета обучения сотрудников</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="row">
            <div class="col-md-4 mb-4">
                <div class="card text-white bg-primary">
                    <div class="card-body">
                        <h5 class="card-title">Сотрудники</h5>
                        <p class="card-text display-4">{{ employee_count }}</p>
                        <a href="/ui/employees" class="btn btn-light">Управление</a>
                    </div>
                </div>
            </div>
            <div class="col-md-4 mb-4">
                <div class="card text-white bg-success">
                    <div class="card-body">
                        <h5 class="card-title">Программы</h5>
                        <p class="card-text display-4">{{ program_count }}</p>
                        <a href="/ui/programs" class="btn btn-light">Управление</a>
                    </div>
                </div>
            </div>
            <div class="col-md-4 mb-4">
                <div class="card text-white bg-info">
                    <div class="card-body">
                        <h5 class="card-title">Назначения</h5>
                        <p class="card-text display-4">{{ training_count }}</p>
                        <a href="/ui/training" class="btn btn-light">Управление</a>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Список сотрудников
    employees_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Сотрудники</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link active" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>Список сотрудников</h2>
            <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addEmployeeModal">Добавить сотрудника</button>
        </div>
        <div class="table-responsive">
            <table class="table table-striped table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>ID</th>
                        <th>ФИО</th>
                        <th>Должность</th>
                        <th>Email</th>
                        <th>Телефон</th>
                        <th>Дата рождения</th>
                        <th>Дата найма</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
                    {% for employee in employees %}
                    <tr>
                        <td>{{ employee.id }}</td>
                        <td>{{ employee.full_name }}</td>
                        <td>{{ employee.position }}</td>
                        <td>{{ employee.email }}</td>
                        <td>{{ employee.phone_number }}</td>
                        <td>{{ employee.birth_date }}</td>
                        <td>{{ employee.hire_date }}</td>
                        <td>
                            <button class="btn btn-sm btn-warning" onclick="editEmployee({{ employee.id }})">✏️</button>
                            <button class="btn btn-sm btn-danger" onclick="deleteEmployee({{ employee.id }})">🗑️</button>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

    <!-- Модальное окно добавления сотрудника -->
    <div class="modal fade" id="addEmployeeModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Добавить сотрудника</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <form id="addEmployeeForm">
                        <div class="mb-3">
                            <label class="form-label">ФИО</label>
                            <input type="text" name="full_name" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Должность</label>
                            <input type="text" name="position" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Email</label>
                            <input type="email" name="email" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Телефон</label>
                            <input type="text" name="phone_number" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Дата рождения</label>
                            <input type="date" name="birth_date" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Дата найма</label>
                            <input type="date" name="hire_date" class="form-control" required>
                        </div>
                    </form>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
                    <button type="button" class="btn btn-primary" onclick="submitEmployee()">Сохранить</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function submitEmployee() {
            const form = document.getElementById('addEmployeeForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const response = await fetch('/employees/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                location.reload();
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }

        async function deleteEmployee(id) {
            if (confirm('Удалить сотрудника?')) {
                const response = await fetch(`/employees/${id}`, {method: 'DELETE'});
                if (response.ok) {
                    location.reload();
                } else {
                    alert('Ошибка при удалении');
                }
            }
        }

        function editEmployee(id) {
            window.location.href = `/ui/employee/${id}/edit`;
        }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Страница редактирования сотрудника
    edit_employee_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Редактирование сотрудника</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="row mb-4">
            <div class="col">
                <nav aria-label="breadcrumb">
                    <ol class="breadcrumb">
                        <li class="breadcrumb-item"><a href="/ui">Главная</a></li>
                        <li class="breadcrumb-item"><a href="/ui/employees">Сотрудники</a></li>
                        <li class="breadcrumb-item active">Редактирование</li>
                    </ol>
                </nav>
                <h1>Редактирование сотрудника</h1>
            </div>
        </div>
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h5 class="mb-0">Редактировать данные</h5>
                    </div>
                    <div class="card-body">
                        <form id="editEmployeeForm">
                            <div class="mb-3">
                                <label class="form-label">ФИО</label>
                                <input type="text" name="full_name" class="form-control" value="{{ employee.full_name }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Должность</label>
                                <input type="text" name="position" class="form-control" value="{{ employee.position }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Email</label>
                                <input type="email" name="email" class="form-control" value="{{ employee.email }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Телефон</label>
                                <input type="text" name="phone_number" class="form-control" value="{{ employee.phone_number }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Дата рождения</label>
                                <input type="date" name="birth_date" class="form-control" value="{{ employee.birth_date }}">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Дата найма</label>
                                <input type="date" name="hire_date" class="form-control" value="{{ employee.hire_date }}">
                            </div>
                            <div class="d-flex justify-content-between">
                                <a href="/ui/employees" class="btn btn-secondary">Отмена</a>
                                <button type="button" class="btn btn-primary" onclick="saveEmployee({{ employee.id }})">Сохранить</button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        async function saveEmployee(id) {
            const form = document.getElementById('editEmployeeForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const response = await fetch(`/employees/${id}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                window.location.href = '/ui/employees';
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Список программ
    programs_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Образовательные программы</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link active" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>Образовательные программы</h2>
            <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addProgramModal">Добавить программу</button>
        </div>
        <div class="table-responsive">
            <table class="table table-striped table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>ID</th>
                        <th>Название</th>
                        <th>Номер протокола</th>
                        <th>Описание</th>
                        <th>Дата создания</th>
                        <th>Активна</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
                    {% for program in programs %}
                    <tr>
                        <td>{{ program.id }}</td>
                        <td>{{ program.name }}</td>
                        <td>{{ program.protocol_number }}</td>
                        <td>{{ program.description or '-' }}</td>
                        <td>{{ program.created_at }}</td>
                        <td>{{ 'Да' if program.is_active else 'Нет' }}</td>
                        <td>
                            <button class="btn btn-sm btn-warning" onclick="editProgram({{ program.id }})">✏️</button>
                            <button class="btn btn-sm btn-danger" onclick="deleteProgram({{ program.id }})">🗑️</button>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

    <div class="modal fade" id="addProgramModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Добавить программу</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <form id="addProgramForm">
                        <div class="mb-3">
                            <label class="form-label">Название</label>
                            <input type="text" name="name" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Номер протокола</label>
                            <input type="number" name="protocol_number" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Описание</label>
                            <textarea name="description" class="form-control" rows="3"></textarea>
                        </div>
                    </form>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
                    <button type="button" class="btn btn-primary" onclick="submitProgram()">Сохранить</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function submitProgram() {
            const form = document.getElementById('addProgramForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const response = await fetch('/educational-programs/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                location.reload();
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }

        async function deleteProgram(id) {
            if (confirm('Удалить программу?')) {
                const response = await fetch(`/educational-programs/${id}`, {method: 'DELETE'});
                if (response.ok) {
                    location.reload();
                } else {
                    alert('Ошибка при удалении');
                }
            }
        }

        function editProgram(id) {
            window.location.href = `/ui/program/${id}/edit`;
        }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Страница редактирования программы
    edit_program_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Редактирование программы</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="row mb-4">
            <div class="col">
                <nav aria-label="breadcrumb">
                    <ol class="breadcrumb">
                        <li class="breadcrumb-item"><a href="/ui">Главная</a></li>
                        <li class="breadcrumb-item"><a href="/ui/programs">Программы</a></li>
                        <li class="breadcrumb-item active">Редактирование</li>
                    </ol>
                </nav>
                <h1>Редактирование программы</h1>
            </div>
        </div>
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h5 class="mb-0">Редактировать программу</h5>
                    </div>
                    <div class="card-body">
                        <form id="editProgramForm">
                            <div class="mb-3">
                                <label class="form-label">Название</label>
                                <input type="text" name="name" class="form-control" value="{{ program.name }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Номер протокола</label>
                                <input type="number" name="protocol_number" class="form-control" value="{{ program.protocol_number }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Описание</label>
                                <textarea name="description" class="form-control" rows="3">{{ program.description or '' }}</textarea>
                            </div>
                            <div class="mb-3">
                                <div class="form-check">
                                    <input class="form-check-input" type="checkbox" name="is_active" id="isActive" {% if program.is_active %}checked{% endif %}>
                                    <label class="form-check-label" for="isActive">Активна</label>
                                </div>
                            </div>
                            <div class="d-flex justify-content-between">
                                <a href="/ui/programs" class="btn btn-secondary">Отмена</a>
                                <button type="button" class="btn btn-primary" onclick="saveProgram({{ program.id }})">Сохранить</button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        async function saveProgram(id) {
            const form = document.getElementById('editProgramForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());
            data.is_active = document.getElementById('isActive').checked;

            const response = await fetch(`/educational-programs/${id}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                window.location.href = '/ui/programs';
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Назначения на обучение
    training_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Назначения на обучение</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link active" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>Назначения на обучение</h2>
            <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addTrainingModal">Назначить обучение</button>
        </div>
        <div class="table-responsive">
            <table class="table table-striped table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>ID</th>
                        <th>Сотрудник</th>
                        <th>Программа</th>
                        <th>Дата начала</th>
                        <th>Дата окончания</th>
                        <th>Статус</th>
                        <th>Обновлено</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
                    {% for training in trainings %}
                    <tr>
                        <td>{{ training.id }}</td>
                        <td>{{ training.employee.full_name }}</td>
                        <td>{{ training.educational_program.name }}</td>
                        <td>{{ training.start_date }}</td>
                        <td>{{ training.end_date }}</td>
                        <td>
                            <select class="form-select form-select-sm status-select" data-id="{{ training.id }}" style="width: 120px;">
                                <option value="planned" {% if training.status.value == 'planned' %}selected{% endif %}>Запланировано</option>
                                <option value="in_progress" {% if training.status.value == 'in_progress' %}selected{% endif %}>В процессе</option>
                                <option value="completed" {% if training.status.value == 'completed' %}selected{% endif %}>Завершено</option>
                                <option value="cancelled" {% if training.status.value == 'cancelled' %}selected{% endif %}>Отменено</option>
                            </select>
                        </td>
                        <td>{{ training.updated_at }}</td>
                        <td>
                            <button class="btn btn-sm btn-warning" onclick="editTraining({{ training.id }})">✏️</button>
                            <button class="btn btn-sm btn-danger" onclick="deleteTraining({{ training.id }})">🗑️</button>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

    <div class="modal fade" id="addTrainingModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">Назначить обучение</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <form id="addTrainingForm">
                        <div class="mb-3">
                            <label class="form-label">Сотрудник</label>
                            <select name="employee_id" class="form-select" required>
                                <option value="">Выберите сотрудника</option>
                                {% for employee in employees %}
                                <option value="{{ employee.id }}">{{ employee.full_name }}</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Программа обучения</label>
                            <select name="education_id" class="form-select" required>
                                <option value="">Выберите программу</option>
                                {% for program in programs %}
                                <option value="{{ program.id }}">{{ program.name }}</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Дата начала</label>
                            <input type="date" name="start_date" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Дата окончания</label>
                            <input type="date" name="end_date" class="form-control" required>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Статус</label>
                            <select name="status" class="form-select">
                                <option value="planned">Запланировано</option>
                                <option value="in_progress">В процессе</option>
                                <option value="completed">Завершено</option>
                                <option value="cancelled">Отменено</option>
                            </select>
                        </div>
                    </form>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Отмена</button>
                    <button type="button" class="btn btn-primary" onclick="submitTraining()">Сохранить</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function submitTraining() {
            const form = document.getElementById('addTrainingForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const response = await fetch('/training-assignments/', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                location.reload();
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }

        async function deleteTraining(id) {
            if (confirm('Удалить назначение?')) {
                const response = await fetch(`/training-assignments/${id}`, {method: 'DELETE'});
                if (response.ok) {
                    location.reload();
                } else {
                    alert('Ошибка при удалении');
                }
            }
        }

        function editTraining(id) {
            window.location.href = `/ui/training/${id}/edit`;
        }

        document.querySelectorAll('.status-select').forEach(select => {
            select.addEventListener('change', async function() {
                const id = this.dataset.id;
                const status = this.value;
                const response = await fetch(`/training-assignments/${id}`, {
                    method: 'PUT',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({status: status})
                });
                if (!response.ok) {
                    alert('Ошибка при обновлении статуса');
                    location.reload();
                }
            });
        });
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    # Страница редактирования назначения
    edit_training_html = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Редактирование назначения</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/ui">Система обучения</a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/employees">Сотрудники</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/programs">Программы</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/ui/training">Назначения</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        <div class="row mb-4">
            <div class="col">
                <nav aria-label="breadcrumb">
                    <ol class="breadcrumb">
                        <li class="breadcrumb-item"><a href="/ui">Главная</a></li>
                        <li class="breadcrumb-item"><a href="/ui/training">Назначения</a></li>
                        <li class="breadcrumb-item active">Редактирование</li>
                    </ol>
                </nav>
                <h1>Редактирование назначения</h1>
            </div>
        </div>
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header bg-primary text-white">
                        <h5 class="mb-0">Редактировать назначение</h5>
                    </div>
                    <div class="card-body">
                        <form id="editTrainingForm">
                            <div class="mb-3">
                                <label class="form-label">Дата начала</label>
                                <input type="date" name="start_date" class="form-control" value="{{ training.start_date }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Дата окончания</label>
                                <input type="date" name="end_date" class="form-control" value="{{ training.end_date }}" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Статус</label>
                                <select name="status" class="form-select">
                                    <option value="planned" {% if training.status.value == 'planned' %}selected{% endif %}>Запланировано</option>
                                    <option value="in_progress" {% if training.status.value == 'in_progress' %}selected{% endif %}>В процессе</option>
                                    <option value="completed" {% if training.status.value == 'completed' %}selected{% endif %}>Завершено</option>
                                    <option value="cancelled" {% if training.status.value == 'cancelled' %}selected{% endif %}>Отменено</option>
                                </select>
                            </div>
                            <div class="d-flex justify-content-between">
                                <a href="/ui/training" class="btn btn-secondary">Отмена</a>
                                <button type="button" class="btn btn-primary" onclick="saveTraining({{ training.id }})">Сохранить</button>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        async function saveTraining(id) {
            const form = document.getElementById('editTrainingForm');
            const formData = new FormData(form);
            const data = Object.fromEntries(formData.entries());

            const response = await fetch(`/training-assignments/${id}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                window.location.href = '/ui/training';
            } else {
                const error = await response.json();
                alert('Ошибка: ' + JSON.stringify(error));
            }
        }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
    """

    with open(os.path.join(TEMPLATES_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_html)
    with open(os.path.join(TEMPLATES_DIR, "employees.html"), "w", encoding="utf-8") as f:
        f.write(employees_html)
    with open(os.path.join(TEMPLATES_DIR, "edit_employee.html"), "w", encoding="utf-8") as f:
        f.write(edit_employee_html)
    with open(os.path.join(TEMPLATES_DIR, "programs.html"), "w", encoding="utf-8") as f:
        f.write(programs_html)
    with open(os.path.join(TEMPLATES_DIR, "edit_program.html"), "w", encoding="utf-8") as f:
        f.write(edit_program_html)
    with open(os.path.join(TEMPLATES_DIR, "training.html"), "w", encoding="utf-8") as f:
        f.write(training_html)
    with open(os.path.join(TEMPLATES_DIR, "edit_training.html"), "w", encoding="utf-8") as f:
        f.write(edit_training_html)


create_templates()


@router.get("/", response_class=HTMLResponse)
async def ui_index(request: Request, db: Session = Depends(get_db)):
    employee_count = db.query(Employee).count()
    program_count = db.query(EducationalProgram).count()
    training_count = db.query(TrainingAssignment).count()
    return templates.TemplateResponse("index.html", {
        "request": request,
        "employee_count": employee_count,
        "program_count": program_count,
        "training_count": training_count
    })


@router.get("/employees", response_class=HTMLResponse)
async def ui_employees(request: Request, db: Session = Depends(get_db)):
    employees = db.query(Employee).all()
    return templates.TemplateResponse("employees.html", {
        "request": request,
        "employees": employees
    })


@router.get("/employee/{employee_id}/edit", response_class=HTMLResponse)
async def ui_edit_employee(request: Request, employee_id: int, db: Session = Depends(get_db)):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Сотрудник не найден")
    return templates.TemplateResponse("edit_employee.html", {
        "request": request,
        "employee": employee
    })


@router.get("/programs", response_class=HTMLResponse)
async def ui_programs(request: Request, db: Session = Depends(get_db)):
    programs = db.query(EducationalProgram).all()
    return templates.TemplateResponse("programs.html", {
        "request": request,
        "programs": programs
    })


@router.get("/program/{program_id}/edit", response_class=HTMLResponse)
async def ui_edit_program(request: Request, program_id: int, db: Session = Depends(get_db)):
    program = db.query(EducationalProgram).filter(EducationalProgram.id == program_id).first()
    if not program:
        raise HTTPException(status_code=404, detail="Программа не найдена")
    return templates.TemplateResponse("edit_program.html", {
        "request": request,
        "program": program
    })


@router.get("/training", response_class=HTMLResponse)
async def ui_training(request: Request, db: Session = Depends(get_db)):
    trainings = db.query(TrainingAssignment).all()
    employees = db.query(Employee).all()
    programs = db.query(EducationalProgram).all()
    return templates.TemplateResponse("training.html", {
        "request": request,
        "trainings": trainings,
        "employees": employees,
        "programs": programs
    })


@router.get("/training/{training_id}/edit", response_class=HTMLResponse)
async def ui_edit_training(request: Request, training_id: int, db: Session = Depends(get_db)):
    training = db.query(TrainingAssignment).filter(TrainingAssignment.id == training_id).first()
    if not training:
        raise HTTPException(status_code=404, detail="Назначение не найдено")
    return templates.TemplateResponse("edit_training.html", {
        "request": request,
        "training": training
    })