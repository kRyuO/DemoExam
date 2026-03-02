from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import User, Request
from app import db, login_manager
from datetime import datetime


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def init_routes(app):
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            login = request.form.get('login')
            password = request.form.get('password')
            user = User.query.filter_by(login=login).first()

            if user and user.password == password:
                login_user(user)
                return redirect(url_for('dashboard'))
            else:
                flash('Неверный логин или пароль')

        return render_template('login.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        if current_user.type == 'Заказчик':
            requests = Request.query.filter_by(client_id=current_user.id).all()
        elif current_user.type == 'Специалист':
            requests = Request.query.filter_by(master_id=current_user.id).all()
        else:
            requests = Request.query.all()

        return render_template('dashboard.html', requests=requests)

    @app.route('/requests')
    @login_required
    def requests_list():
        requests = Request.query.all()
        return render_template('requests.html', requests=requests)

    @app.route('/request/<int:id>')
    @login_required
    def request_detail(id):
        request_item = Request.query.get_or_404(id)
        specialists = User.query.filter_by(type='Специалист').all()
        return render_template('request_detail.html', request=request_item, specialists=specialists)

    @app.route('/statistics')
    @login_required
    def statistics():
        total = Request.query.count()
        completed = Request.query.filter_by(request_status='Готова к выдаче').count()
        in_progress = Request.query.filter_by(request_status='В процессе ремонта').count()
        new = Request.query.filter_by(request_status='Новая заявка').count()

        return render_template('statistics.html', total=total, completed=completed, in_progress=in_progress, new=new)

    @app.route('/create_request', methods=['GET', 'POST'])
    @login_required
    def create_request():
        if request.method == 'POST':
            try:
                client_name = request.form.get('client_name')
                client_phone = request.form.get('client_phone')
                equipment_type = request.form.get('equipment_type')
                equipment_model = request.form.get('equipment_model')
                problem_description = request.form.get('problem_description')
                start_date = request.form.get('start_date')
                status = request.form.get('status')
                specialist_id = request.form.get('specialist')

                last_request = Request.query.order_by(Request.id.desc()).first()
                if last_request:
                    new_id = last_request.id + 1
                else:
                    new_id = 1

                number = f"REQ-{new_id:04d}"

                if start_date:
                    start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                else:
                    start_date_obj = datetime.now().date()

                client = User.query.filter_by(fio=client_name).first()
                if not client:
                    flash('Клиент не найден в системе')
                    return render_template('create_request.html')

                new_request = Request(
                    request_id=new_id,
                    number=number,
                    start_date=start_date_obj,
                    climate_tech_type=equipment_type,
                    climate_tech_model=equipment_model,
                    problem_description=problem_description,
                    request_status=status,
                    client_id=client.id
                )

                if specialist_id and specialist_id != '':
                    new_request.master_id = int(specialist_id)

                db.session.add(new_request)
                db.session.commit()

                flash(f'Заявка {number} успешно создана')
                return redirect(url_for('requests_list'))

            except Exception as e:
                db.session.rollback()
                flash(f'Ошибка при создании заявки: {str(e)}')
                return render_template('create_request.html')

        return render_template('create_request.html')

    @app.route('/edit_request/<int:id>', methods=['GET', 'POST'])
    @login_required
    def edit_request(id):
        request_item = Request.query.get_or_404(id)

        if request.method == 'POST':
            try:
                request_item.climate_tech_type = request.form.get('equipment_type')
                request_item.climate_tech_model = request.form.get('equipment_model')
                request_item.problem_description = request.form.get('problem_description')

                start_date = request.form.get('start_date')
                if start_date:
                    request_item.start_date = datetime.strptime(start_date, '%Y-%m-%d').date()

                completion_date = request.form.get('completion_date')
                if completion_date:
                    request_item.completion_date = datetime.strptime(completion_date, '%Y-%m-%d').date()

                request_item.request_status = request.form.get('status')

                specialist_id = request.form.get('specialist')
                if specialist_id and specialist_id != '':
                    request_item.master_id = int(specialist_id)
                else:
                    request_item.master_id = None

                request_item.repair_parts = request.form.get('repair_parts')

                client = User.query.filter_by(fio=request.form.get('client_name')).first()
                if client:
                    request_item.client_id = client.id

                db.session.commit()

                flash('Заявка успешно обновлена')
                return redirect(url_for('request_detail', id=request_item.id))

            except Exception as e:
                db.session.rollback()
                flash(f'Ошибка при обновлении заявки: {str(e)}')
                return render_template('edit_request.html', request=request_item)

        return render_template('edit_request.html', request=request_item)

    @app.route('/delete_request/<int:id>', methods=['POST'])
    @login_required
    def delete_request(id):
        if current_user.type not in ['Менеджер', 'Оператор']:
            flash('У вас нет прав для удаления заявок')
            return redirect(url_for('requests_list'))

        request_item = Request.query.get_or_404(id)

        try:
            db.session.delete(request_item)
            db.session.commit()
            flash(f'Заявка {request_item.number} успешно удалена')
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при удалении заявки: {str(e)}')

        return redirect(url_for('requests_list'))

    @app.route('/assign_specialist/<int:id>', methods=['POST'])
    @login_required
    def assign_specialist(id):
        if current_user.type not in ['Менеджер', 'Оператор']:
            flash('У вас нет прав для назначения специалистов')
            return redirect(url_for('request_detail', id=id))

        request_item = Request.query.get_or_404(id)
        specialist_id = request.form.get('specialist_id')

        if specialist_id:
            request_item.master_id = int(specialist_id)
            request_item.request_status = 'В процессе ремонта'
            db.session.commit()
            flash(f'Специалист назначен на заявку {request_item.number}')

        return redirect(url_for('request_detail', id=id))

    @app.route('/complete_request/<int:id>', methods=['POST'])
    @login_required
    def complete_request(id):
        request_item = Request.query.get_or_404(id)

        if current_user.type == 'Специалист' and request_item.master_id != current_user.id:
            flash('Вы не можете завершить чужую заявку')
            return redirect(url_for('request_detail', id=id))

        request_item.request_status = 'Готова к выдаче'
        request_item.completion_date = datetime.now().date()
        db.session.commit()

        flash(f'Заявка {request_item.number} отмечена как выполненная')
        return redirect(url_for('request_detail', id=id))