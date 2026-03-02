import csv
import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import User, Request

app = create_app()

def import_users():
    filename = os.path.join('data', 'import_users.csv')
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            user = User(
                id=int(row['userID']),
                fio=row['fio'],
                phone=row['phone'],
                login=row['login'],
                password=row['password'],
                type=row['type']
            )
            db.session.add(user)
            count += 1
        db.session.commit()
    return count

def import_requests():
    filename = os.path.join('data', 'import_requests.csv')
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            number = f"REQ-{int(row['requestID']):04d}"
            start_date = datetime.strptime(row['startDate'], '%Y-%m-%d').date()
            completion_date = None
            if row['completionDate'] and row['completionDate'].lower() != 'null':
                completion_date = datetime.strptime(row['completionDate'], '%Y-%m-%d').date()
            master_id = int(row['masterID']) if row['masterID'] and row['masterID'].lower() != 'null' else None
            request = Request(
                request_id=int(row['requestID']),
                number=number,
                start_date=start_date,
                climate_tech_type=row['climateTechType'],
                climate_tech_model=row['climateTechModel'],
                problem_description=row['problemDescryption'],
                request_status=row['requestStatus'],
                completion_date=completion_date,
                repair_parts=row['repairParts'] if row['repairParts'] else None,
                master_id=master_id,
                client_id=int(row['clientID'])
            )
            db.session.add(request)
            count += 1
        db.session.commit()
    return count

if __name__ == '__main__':
    with app.app_context():
        db.drop_all()
        db.create_all()
        users = import_users()
        requests = import_requests()
        print(f"Imported: {users} users, {requests} requests")