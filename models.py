from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()

class Users(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(50), nullable=False, default = 'student')
    password = db.Column(db.String(200), nullable=False)
    is_active = db.Column(db.Boolean, default = True)
    dt_created = db.Column(db.DateTime, default = datetime.utcnow)

    # I am defining relationships for easier access between company and student details and users 1:1
    student_details = db.relationship('StudentDetails', backref='user', uselist=False)
    company_details = db.relationship('CompanyDetails', backref='user', uselist=False)

class StudentDetails(db.Model):
    __tablename__ = 'student_details'
    studentid = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    education = db.Column(db.String(100), nullable=True)
    skills = db.Column(db.String(200), nullable=True)
    experience = db.Column(db.String(200), nullable=True)
    majorprojects = db.Column(db.String(200), nullable=True)
    resume = db.Column(db.String(255), nullable=False)

    ''' 
    one to-many relationship with Applications where one student can have multiple applications and
    M - one using backref where many applications belongs to one student
     
    '''
    applications = db.relationship('Applications', backref='student', lazy=True)

class CompanyDetails(db.Model):
    __tablename__ = 'company_details'
    companyid = db.Column(db.Integer, primary_key=True)
    userid = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    hr_contact = db.Column(db.String(100), nullable=True)
    company_description = db.Column(db.String(300), nullable=True)
    website = db.Column(db.String(100), nullable=True)
    industry = db.Column(db.String(100), nullable=True)
    location = db.Column(db.String(100), nullable=True)
    approval_status = db.Column(db.String(25), nullable=False, default='pending')

    '''
    one-to-many relationship with HiringDrives where one company can have multiple hiring drives
    and multiple hiring drives can have one company using backref

    '''
    hiring_drives = db.relationship('HiringDrives', backref='company', lazy=True)


class HiringDrives(db.Model):
    __tablename__ = 'hiring_drives'
    jobid = db.Column(db.Integer, primary_key=True)
    companyid = db.Column(db.Integer, db.ForeignKey('company_details.companyid'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.String(300), nullable=False)
    eligibility = db.Column(db.String(200), nullable=False)
    salary_range = db.Column(db.String(50), nullable=False)
    application_deadline = db.Column(db.Date, nullable=False)

    # adding skills and experience column field for placement drive
    skills = db.Column(db.String(200), nullable = False)
    experience = db.Column(db.String(150), nullable = False)

    status = db.Column(db.String(25), nullable=False, default='pending')

    # one-to-many relationship with Applications where one hiring drive can have multiple applications
    applications = db.relationship('Applications', backref='hiring_drive', lazy=True)

    

# Association table for many-to-many relationship between Students and Hiring Drives
class Applications(db.Model):
    __tablename__ = 'applications'
    applicationid = db.Column(db.Integer, primary_key=True)

    jobid = db.Column(db.Integer, db.ForeignKey('hiring_drives.jobid'), nullable=False)
    studentid = db.Column(db.Integer, db.ForeignKey('student_details.studentid'), nullable=False)
    application_date = db.Column(db.Date, default=date.today, nullable=False)
    application_status = db.Column(db.String(25), nullable=False, default='applied')