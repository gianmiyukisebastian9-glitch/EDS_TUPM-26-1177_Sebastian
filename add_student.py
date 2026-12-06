from app import app
from models import db, Student

with app.app_context():
    # Add a new student
    sample_student = Student(full_name="Maria Santos", email="maria@example.com")
    db.session.add(sample_student)
    db.session.commit()
    
    # Fetch and display students
    all_students = Student.query.all()
    for s in all_students:
        print(f"{s.id}: {s.full_name} ({s.email})")
    s