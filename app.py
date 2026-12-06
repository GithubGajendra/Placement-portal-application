from flask import Flask, render_template, request, flash, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from models import db, Users, StudentDetails, CompanyDetails, HiringDrives, Applications
import os
from datetime import datetime, date

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ppdb.sqlite3'

# resume folder to store resumes of the stduents
resume_folder = 'static/resumes'

if not os.path.exists(resume_folder):
    os.makedirs(resume_folder)

# creating secret key to access and storing the session
app.config['SECRET_KEY'] = 'ppwebapp'


with app.app_context():
    db.init_app(app)
    db.create_all()

    if not Users.query.filter_by(role='admin').first():
        admin = Users(
            fullname='ABC College Admin',
            email='admin@abc.com',
            password='ppadmin',  
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()

@app.route('/')
def home():
    return render_template('index.html')

# route to register company
@app.route('/company/register', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        hr_contact = request.form.get('hr_contact')
        company_description = request.form.get('company_description')
        website = request.form.get('website')
        industry = request.form.get('industry')
        location = request.form.get('location')

        if Users.query.filter_by(email=email).first():
            flash("Email already registered. Please login or use a different email.", "danger")
            return render_template('auth/login.html')

        new_company_user = Users(fullname=name, email=email, password=password, role='company')
        db.session.add(new_company_user)
        db.session.commit()

        new_company_details = CompanyDetails(userid=new_company_user.id, hr_contact=hr_contact, company_description=company_description, website=website, industry=industry, location=location)
        db.session.add(new_company_details)
        db.session.commit()

        if new_company_details:
            flash("Registration successful! Admin approval pending.", "success")
        return render_template('auth/login.html')

    return render_template('company/auth/register.html')

@app.route('/student/register', methods = ['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        name = request.form.get('name')
        education = request.form.get('education')
        email = request.form.get('email')
        password = request.form.get('password')
        resume = request.files.get('resume')

        user_check = Users.query.filter_by(email=email).first()
        if user_check:
            flash("Email already registered. Please login or use a different email.", "danger")
            return render_template('auth/login.html')
        
        # resume file upload logic

        if resume and resume.filename != '':
            path = os.path.join(resume_folder, resume.filename)
            resume.save(path)
        
        new_student = Users(fullname = name, email = email, password = password)
        db.session.add(new_student)
        db.session.commit()

        new_student_details = StudentDetails(userid = new_student.id, education = education, resume = resume.filename)
        db.session.add(new_student_details)
        db.session.commit()
        if new_student_details:
            flash("Student registered successfully! you can now login", "success")
        return render_template('auth/login.html')
    
    return render_template('student/register.html')

# rote to login for all users
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = Users.query.filter_by(email=email).first()
        if not user:
            flash("Email not registered! Kindly register first.", "danger")
            return render_template('auth/login.html')
        if user.password != password:
            flash("Incorrect password! Please try again.", "danger")
            return render_template('auth/login.html')
        if user.is_active == False:
            flash("Your account has been blacklisted by administrator! You can't login", "danger")
            return render_template('auth/login.html')
        
        # storing the user details in current session
        if user:
            session['userid'] = user.id
            session['role'] = user.role
            session['username'] = user.fullname
            # check and store company session
            if user.role == 'company':
                company = CompanyDetails.query.filter_by(userid = user.id).first()
                if company:
                    session['companyid'] = company.companyid
            # check and store student session
            if user.role == 'student':
                student = StudentDetails.query.filter_by(userid = user.id).first()
                if student:
                    session['studentid'] = student.studentid


        # admin login
        if user.role == 'admin':
            flash("Admin login successful!", "success")
            return redirect(url_for('admin_dashboard'))
        
        # company login logic role based
        elif user.role == 'company':
            company = CompanyDetails.query.filter_by(userid=user.id).first()
            # condition to check if the status is approved , no login is permitted otherwise
            if company.approval_status != 'approved':
                flash("You can't login! because <br><small>Current approval status: " + company.approval_status + "</small>", "danger")
                
                return render_template('auth/login.html'), 400
            flash("Company login successful!", "success")
            return redirect(url_for('company_dashboard'))
        
        # student login
        elif user.role == 'student':
            flash("Student login successful!", "success")
            return redirect(url_for('student_dashboard'))
        
            
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out!", "danger")
    return redirect(url_for('login'))

# admin dashboard route
@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    # count of all four (bootstrap cards)
    student_count = StudentDetails.query.count()
    company_count = CompanyDetails.query.count()
    p_drives = HiringDrives.query.count()
    applications_count = Applications.query.count()

    # to see the pending companies and drives pending
    c_pending = CompanyDetails.query.filter_by(approval_status = 'pending').all()
    d_pending = HiringDrives.query.filter_by(status = 'pending').all()

    # to see ongoing approved placement drives
    ongoing_drives = HiringDrives.query.filter_by(status = 'active').all()
    # to see the past completed approved placement drives
    completed_drives = HiringDrives.query.filter_by(status = 'completed').all()

    applications = Applications.query.all()




    return render_template('admin/dashboard.html', fullname = session.get('username'), count_students = student_count, count_companies = company_count, pd_count = p_drives, job_count = applications_count, companies_pending = c_pending, drives_pending = d_pending, ongoing_drives = ongoing_drives, applications = applications, past_drives = completed_drives)

# route to historical data for admin
@app.route('/admin/dashboard/history')
def admin_history():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))

    count_approved_companies = CompanyDetails.query.filter_by(approval_status = 'approved').count()
    count_blacklisted_companies = CompanyDetails.query.filter_by(approval_status = 'blacklisted').count()

    count_total_drives = HiringDrives.query.count()
    count_completed_drives = HiringDrives.query.filter_by(status = 'completed').count()
    count_cancelled_drives = HiringDrives.query.filter_by(status = 'cancelled').count()

    total_applications = Applications.query.count()
    
    # displaying student count per drive for selected and rejected
    companies = CompanyDetails.query.all()

    # creating loops to display rejected students count only for approved companies with drive status as completed only
    total_rejected_students = 0
    total_selected_students = 0
    
    for company in companies:
        if company.approval_status == 'approved':
            for drive in company.hiring_drives:
                if drive.status == 'completed':
                    # to get the count of selected or rejected applications on specific completed drive
                    drive.selected = 0
                    drive.rejected = 0
                    for application in drive.applications:
                        if application.application_status == 'rejected':
                            total_rejected_students += 1
                            drive.rejected += 1
                        if application.application_status == 'selected':
                            total_selected_students += 1
                            drive.selected += 1

    selection_rate = round(((total_selected_students) / (total_selected_students + total_rejected_students)) * 100, 2)
    
    

    return render_template('admin/history.html', count_approved_companies=count_approved_companies,
    count_blacklisted_companies=count_blacklisted_companies,
    count_total_drives=count_total_drives,
    count_completed_drives=count_completed_drives,
    count_cancelled_drives=count_cancelled_drives,
    total_applications=total_applications,
    total_selected_students=total_selected_students,
    total_rejected_students=total_rejected_students, companies = companies, selection_rate = selection_rate)

# logic to approve or reject company registrations
@app.route('/approve/company/<int:companyid>')
def approvecompany(companyid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    company = CompanyDetails.query.filter_by(companyid=companyid).first()
    
    if not company:
        flash("Company not found", "danger")
        return redirect(url_for("admin_dashboard"))
    if company.approval_status == 'approved':
        flash("Company is already approved!", "warning")
        return redirect(url_for('admin_dashboard'))
    if company.approval_status != 'pending':
        flash("Company can not be approved! because <br><small>Current approval status:"+ " " + company.approval_status + "</small>", "danger")
        return redirect(url_for('admin_dashboard'))
    else:
        company.approval_status = 'approved'
        db.session.commit()
        flash("company approved successfully", "success")
        return redirect(url_for('admin_dashboard'))
    

@app.route('/reject/company/<int:companyid>')
def rejectcompany(companyid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    company = CompanyDetails.query.filter_by(companyid=companyid).first()

    if not company:
        flash("Company not found", "danger")
        return redirect(url_for("admin_dashboard"))
    if company.approval_status != 'pending':
        flash("Company can not be rejected! because <br><small>Current approval status:"+ " " + company.approval_status + "</small>", "danger")
        return redirect(url_for('admin_dashboard'))
    else:
        company.approval_status = 'rejected'
        db.session.commit()
        flash("Company registration request rejected successfully", "success")
        return redirect(url_for('admin_dashboard'))



# logic to approve or rejecr the company hiring drives
@app.route('/approve/drive/<int:jobid>')
def approve_drive(jobid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))

    drive = HiringDrives.query.filter_by(jobid=jobid).first()

    if not drive:
        flash("Placement drive not found!", "danger")
        return redirect(url_for("admin_dashboard"))

    if drive.status != 'pending':
        flash("Drive cannot be approved! because <br><small>Current approval status:"+ " " + drive.status + "</small>","warning")
        return redirect(url_for("admin_dashboard"))
    # Approve drive and mark it active in db
    else:
        drive.status = 'active'
        db.session.commit()
        flash("Hiring drive has been approved and is now active on portal.", "success")
        return redirect(url_for("admin_dashboard"))

@app.route('/cancel/drive/<int:jobid>')
def cancel_drive(jobid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))

    drive = HiringDrives.query.filter_by(jobid=jobid).first()

    if not drive:
        flash("Placement drive not found!", "danger")
        return redirect(url_for("admin_dashboard"))

    if drive.status != 'pending':
        flash("Drive cannot be cancelled! because <br><small>Current approval status:"+ " " + drive.status + "</small>","warning")
        return redirect(url_for("admin_dashboard"))
    # Reject drive and mark it cancelled in db
    else:
        drive.status = 'cancelled'
        db.session.commit()
        flash("Hiring drive has been cancelled.", "success")
        return redirect(url_for("admin_dashboard"))

# logic to mark completed a job drive
@app.route('/complete/drive/<int:jobid>')
def complete_drive(jobid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    drive = HiringDrives.query.filter_by(jobid=jobid).first()

    if not drive:
        flash ("Drive not found!", "danger")
        return redirect(url_for('admin_dashboard'))
    if drive.status == 'pending':
        flash("Drive cannot be marked as completed! as it's pending for approval.", "warning")
        return redirect(url_for('admin_dashboard'))
    if drive.status == "cancelled":
        flash("Drive cannot be marke as completed! as it was cancelled previously", "warning")
        return redirect(url_for('admin_dashboard'))
    if drive.status != "active":
        flash("Drive can not be marked as completed because <br><small>Current status:"+ " " + drive.status + "</small>","warning")
        return redirect(url_for('admin_dashboard'))
    else:
        drive.status = 'completed'
        db.session.commit()
        flash("Drive has been marked as completed in db", "success")
        return redirect(url_for('admin_dashboard'))
    
# search logic
@app.route('/admin/search')
def admin_search():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))

    query = request.args.get('search')
    search_type = request.args.get('type')
    

    if not query:
        flash("Please enter something to search", "warning")
        return redirect(url_for('admin_dashboard'))

    # Search companies
    if search_type == 'companies':
        companies = CompanyDetails.query.join(Users).filter((Users.fullname.contains(query)) | (CompanyDetails.industry.contains(query))).all()
        
        return render_template('admin/searched_companies.html', companies=companies, query = query)

    # Search students
    if search_type == 'students':

        digit_val = query.isdigit()
        if digit_val:
            students = StudentDetails.query.join(Users).filter(StudentDetails.studentid == int(query)).all()
        else:
            students = StudentDetails.query.join(Users).filter((Users.fullname.contains(query)) | (Users.email.contains(query))).all()

        return render_template('admin/searched_students.html',students=students, query = query, digit_val = digit_val)

    flash("Invalid search type", "danger")
    return redirect(url_for('admin_dashboard'))




# companies for admin dashboard route 
@app.route('/admin/dashboard/companies')
def admin_companies():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    companies = CompanyDetails.query.all()
    approved_companies = CompanyDetails.query.filter_by(approval_status = 'approved').all()
    rejected_companies = CompanyDetails.query.filter_by(approval_status = 'rejected').all()
    blacklisted_companies = CompanyDetails.query.filter_by(approval_status = 'blacklisted').all()

    hd_company = HiringDrives.query.all()


    return render_template('admin/companies.html', companies = companies, hiring_drives = hd_company, approved_companies = approved_companies, rejected_companies = rejected_companies, blacklisted_companies = blacklisted_companies)

# blacklist company logic
@app.route('/admin/blacklist/company/<int:companyid>')
def blacklist_company(companyid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))

    company = CompanyDetails.query.filter_by(companyid=companyid).first()

    if not company:
        flash("Company not found!", "danger")
        return redirect(url_for('admin_companies'))

    if company.approval_status == 'blacklisted':
        flash("Company is already blacklisted!", "warning")
        return redirect(url_for('admin_companies'))
    if company.approval_status == 'pending':
        flash("Company can not be blacklisted, it is pending for approval", "danger")
        return redirect(url_for('admin_companies'))

    # blacklist company
    else:
        company.approval_status = 'blacklisted'
        company.user.is_active = False

        # to cancel all its drives
        drives = HiringDrives.query.filter_by(companyid=company.companyid).all()
        for drive in drives:
            drive.status = 'cancelled'
        db.session.commit()

        flash("Company has been blacklisted and all its drives cancelled.", "success")
        return redirect(url_for('admin_companies'))

@app.route('/admin/dashboard/students')
def admin_students():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    students = StudentDetails.query.all()
    blacklisted_students = StudentDetails.query.join(Users).filter(Users.is_active == False).all()
    return render_template('admin/students.html', students = students, blacklisted_students = blacklisted_students)

@app.route('/admin/blacklist/student/<int:studentid>')
def admin_blacklist_student(studentid):
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    
    student = StudentDetails.query.filter_by(studentid=studentid).first()

    if not student:
        flash("Student not found!", "danger")
        return redirect(url_for('admin_students'))

    if not student.user.is_active:
        flash("Student is already blacklisted!", "warning")
        return redirect(url_for('admin_students'))
    
    else:
        student.user.is_active = False
        db.session.commit()
        flash (f"Student {student.user.fullname} has been blacklisted!", "success")
        return redirect(url_for('admin_students'))

# route to see job applications of students
@app.route('/admin/dashboard/jobapps')
def admin_jobapplications():
    if session.get('role') != 'admin':
        flash("You can not access the page! Admin only please...", "danger")
        return redirect(url_for('login'))
    applications = Applications.query.all()
    return render_template('admin/applications.html', applications = applications)

# route to edit company profile
@app.route('/edit/company/<int:companyid>', methods = ['POST', 'GET'])
def edit_company(companyid):
    role = session.get('role')
    if role not in ['admin', 'company']:
        flash("You can not access the page! Admin or company can edit only...", "danger")
        return(redirect(url_for('login')))

    company = CompanyDetails.query.filter_by(companyid = companyid).first()

    if not company:
        flash("Company not found!", "danger")
        return redirect(url_for('admin_dashboard'))
    
    
    if role == 'company' and company.userid != session.get('userid'):
        flash ("You can only edit your own company profile!", "danger")
        return redirect(url_for('company_dashboard'))
    
    # company can't be edited if not approved
    if company.approval_status != 'approved':
        flash("Company can not be edited as it's not <strong style='text-decoration: underline';>approved</strong> yet!", "danger")
        return redirect(url_for('admin_companies'))
    
    if request.method == 'POST':
    
        fullname = request.form.get('fullname')
        hr_contact = request.form.get('hr_contact')
        company_description = request.form.get('company_description')
        website = request.form.get('website')
        industry = request.form.get('industry')
        location = request.form.get('location')
        password = request.form.get('password')

        # to edit values only if exists
        if fullname:
            company.user.fullname = fullname

        if hr_contact:
            company.hr_contact = hr_contact

        if company_description:
            company.company_description = company_description

        if website:
            company.website = website

        if industry:
            company.industry = industry

        if location:
            company.location = location

        if role == 'company' and password:
            company.user.password = password
        db.session.commit()
        flash("Company details has been edited successfully", "success")
        return redirect(url_for('company_dashboard' if role == 'company' else 'admin_dashboard'))



    return render_template('/admin/editcompany.html', company = company)

# route to edit student profile
@app.route('/edit/student/<int:studentid>', methods = ['POST', 'GET'])
def edit_student(studentid):
    role = session.get('role')
    if role not in ['admin', 'student']:
        flash("You can not access the page! Admin or student can edit only...", "danger")
        return(redirect(url_for('login')))

    student = StudentDetails.query.filter_by(studentid = studentid).first()

    if not student:
        flash("Student not found!", "danger")
        return redirect(url_for('admin_dashboard'))
    
    
    if role == 'student' and student.userid != session.get('userid'):
        flash ("You can only edit your own profile!", "danger")
        return redirect(url_for('student_dashboard'))
    
    if request.method == 'POST':
    
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        password = request.form.get('password')
        education = request.form.get('education')
        skills = request.form.get('skills')
        experience = request.form.get('experience')
        majorprojects = request.form.get('major_projects')
        resume = request.files.get('resume')

        # to edit values only if exists
        if fullname:
            student.user.fullname = fullname

        if email:
            student.user.email = email

        if education:
            student.education = education

        if skills:
            student.skills = skills

        if experience:
            student.experience = experience

        if majorprojects:
            student.majorprojects = majorprojects

        if role == 'student':
            if password:
                student.user.password = password
            # resume delete if exists   
            if resume and resume.filename:
                if student.resume:
                    old_path = os.path.join(resume_folder, student.resume)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                # save new resume in folder and save new_path to student 
                new_path = os.path.join(resume_folder, resume.filename)
                resume.save(new_path)
                student.resume = resume.filename
                
        db.session.commit()
        flash("Student details has been edited successfully", "success")
        return redirect(url_for('student_dashboard' if role == 'student' else 'admin_dashboard'))



    return render_template('/admin/editstudent.html', student = student)



# company dashboard
@app.route('/company/dashboard')
def company_dashboard():
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))

    fullname = session.get('username')

    # count of active, completed/closed and total applications received
    count_a_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'active').count() or 0
    count_c_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'completed').count() or 0
    count_applications = (db.session.query(Applications).join(HiringDrives).filter(HiringDrives.companyid == session.get('companyid')).count()) 
    count_p_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'pending').count() or 0
    count_cancelled_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'cancelled').count() or 0
    # to get the all active placement drives of company by companyid from the session
    active_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'active').all()

    # to get the all completed placement drives of company by companyid from the session
    completed_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'completed').all()

    # to get all applications of the company drives using companyid from the session
    applications = db.session.query(Applications).join(HiringDrives).filter(HiringDrives.companyid == session.get('companyid')).all()
    


    return render_template('company/dashboard.html', fullname = fullname, count_a_drives=count_a_drives, count_c_drives = count_c_drives, count_applications = count_applications, active_drives = active_drives, completed_drives = completed_drives, applications = applications, count_p_drives = count_p_drives, count_cancelled_drives = count_cancelled_drives)

@app.route('/company/dashboard/view_profile')
def company_profile():
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the company id from the session    
    companyid = session.get('companyid')
    # to get the company details using companyid
    company = CompanyDetails.query.filter_by(companyid = companyid).first()
    

    return render_template('company/profile.html', company = company, fullname = session.get('username'), companyid = companyid)

# route to display all the hiring drives created by the company in company dashboard
@app.route('/company/hiring_drives')
def hiring_drives():
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the company hiring drives using companyid from the session
    company = CompanyDetails.query.filter_by(companyid = session.get('companyid')).first()

    completed_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'completed').all()
    active_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'active').all()
    cancelled_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'cancelled').all()
    pending_drives = HiringDrives.query.filter_by(companyid = session.get('companyid'), status = 'pending').all()


    return render_template('company/drives.html', company = company, completed_drives = completed_drives, active_drives = active_drives, cancelled_drives = cancelled_drives, pending_drives = pending_drives)

# route to create a hiring drive by the company in company dashboard
@app.route('/company/dashboard/create_drive', methods = ['GET', 'POST'])
def create_drive():
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    company = CompanyDetails.query.filter_by(companyid = session.get('companyid')).first()

    if request.method == 'POST':
        title = request.form.get('job_title')
        job_description = request.form.get('job_description')
        eligibility_criteria = request.form.get('eligibility')
        salary_range = request.form.get('salary_range')
        skills = request.form.get('skills')
        experience = request.form.get('experience')
        deadline = request.form.get('deadline')

        # create drive only if company is approved
        if company.approval_status != 'approved':
            flash("You can't create drive! because <br><small>Current approval status: " + company.approval_status + "</small>", "danger")
            return redirect(url_for('hiring_drives'))

        # deadline should be a future date
        if datetime.strptime(deadline, '%Y-%m-%d').date() <= date.today():
            flash("Please enter a valid future date for application deadline!", "danger")
            return redirect(url_for('create_drive'))
        
        # company can not create the drive with same title  
        existing_drive = HiringDrives.query.filter_by(companyid=session.get('companyid'), title=title).first()
        if existing_drive:
            flash("You have already created a drive with the same title! Please choose a different title or edit the current drive.", "danger")
            return redirect(url_for('create_drive'))
        
        new_drive = HiringDrives(companyid=session.get('companyid'), title=title, job_description=job_description, eligibility=eligibility_criteria, salary_range=salary_range, skills=skills, experience=experience, application_deadline= (datetime.strptime(deadline, '%Y-%m-%d').date()))
        db.session.add(new_drive)

        db.session.commit()
        flash("Hiring drive created successfully! Pending for admin approval.", "success")
        return redirect(url_for('hiring_drives'))
    
    return render_template('company/create_drive.html')

@app.route('/company/dashboard/drive/complete/<int:jobid>')
def company_complete_drive(jobid):
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the drive using jobid from the url and companyid from the session to mark it as completed
    drive = HiringDrives.query.filter_by(jobid = jobid).first()

    if not drive:
        flash("Drive not found!", "danger")
        return redirect(url_for('hiring_drives'))
    
    if drive.companyid != session.get('companyid'):
        flash("You are only allowed to access drives created by your company only!", "danger")
        return redirect(url_for('hiring_drives'))
    if drive.status == 'pending':
        flash("Drive cannot be marked as completed! as it's pending for approval.", "warning")
        return redirect(url_for('hiring_drives'))
    if drive.status == "cancelled":
        flash("Drive cannot be marked as completed! as it was cancelled previously", "warning")
        return redirect(url_for('hiring_drives'))
    
    if drive.status != "active":
        flash("Drive can not be marked as completed because <br><small>Current status:"+ " " + drive.status + "</small>","warning")
        return redirect(url_for('hiring_drives'))
    
    drive.status = "completed"
    db.session.commit()
    flash("Drive marked as completed successfully!", "success")
    return redirect(url_for('hiring_drives'))

   
# route to update the completed placement drives by the company in company dashboard
@app.route('/company/dashboard/update_drive/<int:jobid>', methods = ['GET', 'POST'])
def update_drive(jobid):
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the drive using jobid from the url and companyid form the session
    drive = HiringDrives.query.filter_by(companyid = session.get('companyid'), jobid=jobid).first()

    if not drive:
        flash("There is no such completed drive with given drive id!", "danger")
        return redirect(url_for('hiring_drives'))
    
    if drive.companyid != session.get('companyid'):
        flash("You are only allowed to access drives created by your company only!", "danger")
        return redirect(url_for('hiring_drives'))
    
    if drive.status != "completed":
        flash("Only completed drives can be updated!", "danger")
        return redirect(url_for('hiring_drives'))
    
    
    if request.method == 'POST':
        title = request.form.get('job_title')
        job_description = request.form.get('job_description')
        eligibility_criteria = request.form.get('eligibility')
        salary_range = request.form.get('salary_range')
        skills = request.form.get('skills')
        experience = request.form.get('experience')
        deadline = request.form.get('deadline')
        status = request.form.get('status')

        # deadline should be a future date
        if datetime.strptime(deadline, '%Y-%m-%d').date() <= date.today():
            flash("Please enter a valid future date for application deadline!", "danger")
            return redirect(url_for('update_drive', jobid=jobid))
        
        # to update values only if exists, html required will work first
        drive.title = title if title else drive.title
        drive.job_description = job_description if job_description else drive.job_description
        drive.eligibility = eligibility_criteria if eligibility_criteria else drive.eligibility
        drive.salary_range = salary_range if salary_range else drive.salary_range
        drive.skills = skills if skills else drive.skills
        drive.experience = experience if experience else drive.experience
        drive.application_deadline = datetime.strptime(deadline, '%Y-%m-%d').date() if deadline else drive.application_deadline
        drive.status = status if status else drive.status

        db.session.commit()

        if drive.status == "completed":
            flash("Drive updated successfully and current status is <b>completed</b> on portal!", "success")
        if drive.status == "active":
            flash("Drive updated successfully and is now marked as <b>active</b> on portal!", "success")

        return redirect(url_for('hiring_drives'))

    return render_template('company/update_drive.html', drive = drive)

# route to view stydent applications on specific drive
@app.route('/company/dashboard/view_applications/<int:jobid>')
def view_applications(jobid):
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the drive using jobid from the url and companyid from the session
    drive = HiringDrives.query.filter_by(companyid = session.get('companyid'), jobid=jobid).first()
    

    if not drive:
        flash("Drive not found!", "danger")
        return redirect(url_for('hiring_drives'))
    
    if drive.companyid != session.get('companyid'):
        flash("You are only allowed to access drives created by your company only!", "danger")
        return redirect(url_for('hiring_drives'))
    
    applications = Applications.query.filter_by(jobid = jobid).all()
    shortlisted_applications = Applications.query.filter_by(jobid = jobid, application_status = 'shortlisted').all()
    selected_applications = Applications.query.filter_by(jobid = jobid, application_status = 'selected').all()
    rejected_applications = Applications.query.filter_by(jobid = jobid, application_status = 'rejected').all()


    return render_template('company/view_applications.html', applications = applications, drive = drive, shortlisted_applications = shortlisted_applications, selected_applications = selected_applications, rejected_applications = rejected_applications)

# to view the student profile by the company from the applications received
@app.route('/company/dashboard/view_application/<int:applicationid>', methods = ['GET', 'POST'])
def view_application(applicationid):
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    application = Applications.query.filter_by(applicationid=applicationid).first()

    if not application:
        flash("Application not found!", "danger")
        return redirect(url_for('hiring_drives'))
    
    # only the company who created the drive can view the applications 
    if application.hiring_drive.companyid != session.get('companyid'):
        flash("You are only allowed to access applications of drives created by your company only!", "danger")
        return redirect(url_for('hiring_drives'))
    
    if request.method == 'POST':
        status = request.form.get('application_status')

        if status not in ['shortlisted', 'selected', 'rejected']:
            flash("Status is invalid!", "danger")
            return redirect(url_for('view_application', applicationid=applicationid))
        
        # if student is already selected , rejected company can not change the status of application
        if application.application_status in ['selected', 'rejected'] and status != application.application_status:
            flash("Application status cannot be changed as it is already " + application.application_status + "!", "danger")
            return redirect(url_for('view_application', applicationid=applicationid))
        
        # if student already shortlisted company can not shortlist again
        if application.application_status == 'shortlisted' and status == 'shortlisted':
            flash("Application is already shortlisted!", "warning")
            return redirect(url_for('view_application', applicationid=applicationid))
        
        application.application_status = status
        db.session.commit()

        flash("Student's application status updated to " + status + "!", "success")
        return redirect(url_for('view_application', applicationid=applicationid))

    return render_template('company/view_application.html', application=application)

# page/route to display all applications received on all drives
@app.route('/company/job_applications')
def company_applications():
    if session.get('role') != 'company':
        flash ("You are not allowed to access the company dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get all applications of the company drives using companyid from the session
    applications = db.session.query(Applications).join(HiringDrives).filter(HiringDrives.companyid == session.get('companyid')).all()
    shortlisted_applications = db.session.query(Applications).join(HiringDrives).filter(HiringDrives.companyid == session.get('companyid'), Applications.application_status == 'shortlisted').all()
    selected_applications = db.session.query(Applications).join(HiringDrives).filter(HiringDrives.companyid == session.get('companyid'), Applications.application_status == 'selected').all()

    return render_template('company/applications.html', applications = applications, shortlisted_applications = shortlisted_applications, selected_applications = selected_applications)


'''
Student dashboard section

'''
@app.route('/student/dashboard')
def student_dashboard():
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))
    
    student = StudentDetails.query.filter_by(userid = session.get('userid')).first()
    # count of drives
    count_a_drives = HiringDrives.query.filter_by(status = 'active').count() or 0
    count_applied_drives = Applications.query.filter_by(studentid = session.get('studentid')).count() or 0

    #ongoing drives
    ongoing_drives = HiringDrives.query.filter_by(status = 'active').all()

    # search logic
    searched_q = request.args.get('search', '').strip()
    active_drives = HiringDrives.query.filter_by(status = 'active').all()

    searched_drives = []
    if searched_q:
        for drive in active_drives:
            company_name = drive.company.user.fullname.lower()
            title = drive.title.lower()
            skills = drive.skills.lower()
            
            if searched_q.lower() in company_name or searched_q.lower() in title or searched_q.lower() in skills:
                searched_drives.append(drive)
            # print(searched_drives)
            # print(company_name, title, skills)

    if searched_q and not searched_drives:
        flash("There are no active drives which match your search query!", "warning")
        return redirect(url_for('student_dashboard'))

    # Notifications logic
    applied_drives = Applications.query.filter_by(studentid = session.get('studentid')).all()

    return render_template('student/dashboard.html', count_a_drives = count_a_drives, count_applied_drives = count_applied_drives, ongoing_drives = ongoing_drives, search = searched_q, searched_drives = searched_drives, applied_drives = applied_drives, student = student)

# route to view drive details
@app.route('/student/drive/<int:jobid>')
def student_view_drive(jobid):
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))
    
   
    drive = HiringDrives.query.filter_by(jobid=jobid).first()

    # to check student application status
    application = Applications.query.filter_by(studentid = session.get('studentid'), jobid = jobid).first()

    if not drive:
        flash("Drive not found!", "danger")
        return redirect(url_for('student_dashboard'))
    
    # Block student access if drive is not active AND student has not applied before
    if drive.status != 'active' and not application:
        flash("This drive is not active and you did not apply to it.", "danger")
        return redirect(url_for('student_dashboard'))

    # to display all other active hiring drives by the same company except the requested drive
    other_drives = HiringDrives.query.filter(HiringDrives.jobid != jobid, HiringDrives.status == 'active', HiringDrives.companyid == drive.companyid).all()
    

    return render_template('student/view_drive.html', drive=drive, other_drives=other_drives, application=application)

# student profile
@app.route('/student/profile')
def student_profile():
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))
    
    # to get the student id from the session    
    studentid = session.get('studentid')
    # to get the student details using studentid
    student = StudentDetails.query.filter_by(studentid = studentid).first()
    

    return render_template('student/profile.html', student = student, studentid = studentid)

# apply for student to apply on drive
@app.route('/student/apply/drive/<int:jobid>')
def student_apply(jobid):
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))
    
    student = StudentDetails.query.filter_by(studentid = session.get('studentid')).first()

    if not student.resume or not student.majorprojects or not student.skills or not student.experience:
        flash("Please Complete your full profile before applying to any drive!", "warning")
        return redirect(url_for('student_profile'))
    
    if student.user.is_active == False:
        flash("Your account is blacklisted! You can not apply for any drive.", "danger")
        return redirect(url_for('student_profile'))
    
    if student.resume.lower() == 'none' or student.majorprojects.lower() == 'none' or student.skills.lower() == 'none' or student.experience.lower() == 'none':
        flash("You can not apply with none values in your profile!", "warning")
        return redirect(url_for('student_profile'))

    
    drive = HiringDrives.query.filter_by(jobid=jobid, status='active').first()
    
    # if deadline passed student can not apply for the drive even if it is active
    if drive.application_deadline < date.today():
        flash("Deadline has been passed so you can not apply for this drive!", "warning")
        return redirect(url_for('student_view_drive', jobid=jobid))

    if not drive:
        flash("Drive not found or not active!", "danger")
        return redirect(url_for('student_dashboard'))
    
    # to check if student has already applied for the drive
    existing_application = Applications.query.filter_by(studentid=student.studentid, jobid=jobid).first()

    if existing_application:
        flash("You have already applied for this drive!", "warning")
        return redirect(url_for('student_view_drive', jobid=jobid))
    
    new_application = Applications(studentid=student.studentid, jobid=jobid)
    db.session.add(new_application)
    db.session.commit()
    flash("You have successfully applied for the drive! Kindly note the application ID: " + str(new_application.applicationid), "success")
    return redirect(url_for('student_view_drive', jobid=jobid))

@app.route('/student/job_applications')
def student_applied_jobs():
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))
    
    applications = Applications.query.filter_by(studentid = session.get('studentid')).all()

    return render_template('student/applied_jobs.html', applications = applications)

@app.route('/student/track/status')
def student_track():
    if session.get('role') != 'student':
        flash ("You are not allowed to access the student dashboard!", "danger")
        return redirect(url_for('login'))

    application_id = request.args.get('application_id')

    applied_application = Applications.query.filter_by(applicationid=application_id, studentid=session.get('studentid')).first()
    
    return render_template('student/status.html', application=applied_application, application_id=application_id)


if __name__ == '__main__':
    app.run(debug=False)

