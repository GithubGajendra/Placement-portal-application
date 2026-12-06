# Placement Portal Web Application 
I am developing a Placement Portal Web Application as App Dev 1 project for companies, students, and institute admins using Flask, SQLite, HTML, Bootstrap, and related web technologies (Currently in progress).

## Tech Stack

- **Backend:** Flask (Python)
- **Database:** SQLite (via Flask-SQLAlchemy)
- **Frontend:** HTML, Bootstrap, jinja2 for rendering dynamic html pages
- **ORM:** SQLAlchemy
- **Version Control:** Git & GitHub

## Completed Milestone 0: GitHub Repository Setup

I have completed the milestone 0 which was mandatory to start working on the project where the following tasks were completed:

- I initialized a repository on my github account 
- made it prvate
- filled the google form
- sent the invide to add MADI-cs2003 collaborator to my project
- commited the progress using milestone's commit message : Milestone-0 PPA-MAD-1

## Completed Milestone 1: Database Models and Schema Setup

Where I created models.py to create a database which included multible tables required for my project named as placement portal application (PPA). 

### Milestone core requirements:
1. Created database models for:
   - Admin (predefined)
   - StudentDetails
   - CompanyDetails
   - HiringDrives (placement drives)
   - Applications
2. Defined proper relationships between tables
3. Database creation was handled programmatically using SQLite only

## Database Design 

### Models creation (Milestone 1.1)

Inside models.py, the following steps were completed::

- imported SQLAlchemy from flask_sqlalchemy.
- imported date and time from the in-built datetime module of the python.
- Initialized the database as a SQLAlchemy object so its features can be used, such as inheriting from db.Model to define tables and manage database operations.
- created models/tables for our project named as : 
    - Users
    - StudentDetails
    - CompanyDetails
    - HiringDrives
    - Applications
- Database is created programmatically using SQLite
- A predefined Admin user is created manually through code

### Overview of the Models:
Users model:

- It is the base model/table where it stores general information about each user either it is a company, student or admin.
- It uses a 'role' column which is used for RBAC (Role based access control) where default role is student.
- This is basically the parent table for StudentDetails and CompanyDetails table

StudentDetails model:

- This model is created to store additional information of the of each student.
- foreign key is defined to userid column from Users model.
- Linked one to one with Users.

CompanyDetails model:

- This model is created to store additional information of the of each company.
- foreign key is defined to userid column from Users model as Users.id.
- Linked one to one with Users.

HiringDrives model:

- This models has been created to store hiring drives created by company.
- foreign key is defined to companyid column from CompanyDetails model as company_details.companyid.

Applications model:

- This is the association model table which is linking students and hiring drives.

### Relationships Between Tables (Milestone 1.2)
The following relationships were implemented to enable efficient data access:

#### One-to-One Relationships
- Users - StudentDetails
- Users - CompanyDetails

Each user can have either one student profile or one company profile.  
Bidirectional access is enabled using 'backref'.

#### One-to-many Relationships:

- StudentDetails - Applications
  - One student can have multiple applications
- CompanyDetails - HiringDrives
  - One company can create multiple hiring drives
- HiringDrives - Applications
  - One hiring drive can receive multiple applications


#### Many-to-Many Relationships

- Students - HiringDrives
  - Implemented using the Applications association table
  - Allows students to apply to multiple jobs and jobs to receive multiple applicants

## Completed Milestone 2: Authentication and Role-Based Access

- Implemented login and registration logic for company, student.
- Created login for admin (predefined), look in app.py.
- Redirected users to specific dashboards based on roles.

## Completed Milestone 3: Admin Dashboard and Management

I have created routes and templated for admin dashboard where student can view each and everything about any company and student.

- Admin can approve or rejct and companys registration request.
- Admin can approve(active) or reject(cancel) the drive request of approved companies.
- Admin can manage and view all applications, hiring drives, companies etc.
- Admin can edit company profile, student profile etc.
- Admin can search students by name, email or ID
- Admin can search companies by Industry or name.
- Admin can also blacklist students or companies individually.

## Completed Milestone 4: Company Dashboard and Job Management

I have created routes and templates for company dashboard where company can view and manage their jobs, receive applications on them.

- Company can view all active, pending, completed or cancelled drives on their dashboard.
- Company can create drive if company is approved for a future date.
  - After creating drive it will be in pending stage where it goes to admin institute for approval.
  - Once approved it will be active on portal and applications will start receiving on it.
- Company can view all applications on active, completed and cancelled drives.
- Company can update status of the applications of students by clicking on view application button to Shortlist, select, reject.
  - Application flow is like :
    - Company can first update the status of the student based on application's resume and basic details to either 'shortlist' or 'reject'.
      - if company updates the status to 'reject' company can not again shortlist or select the student.
      - if company updated the status to 'shortlist' then company will be able to see the full profile of the student with resume, skills, projects etc and will see a final status update option.
    - In final status update there will be two options either 'select' or 'reject'.
      - If company updates the status as 'reject' student's application will be marked as rejected in the db.
      - If company updates the status as 'select' student's application will be marked as selected in the db and student will be notified on each status update.
- Company can edit drive status or the full drive.
- Company can view shortlisted, rejected, selected students for each and every drive.

## Completed Milestone 5: Student Dashboard and Job Application System

I have created routes and templates for student dashboard where student can view and manage their profiel, active drives which are currently active and hiring, apply on drives, track his status of any applied drive, can view history of applications, status update notifications as well and can search for active drives using skills, company name or position.

## Completed Milestone 6: Job Application History and Status Tracking

I  have added the logic to  prevent student applying to the same dirve which he already applied, added history of placement data like number of students selected, rejected for completed drive to the amdin dashboard, also ensured that the student can only view the active drives etc.


## Folder Tree Structure

```text

placement-pa-mad1jan26:.
│   app.py
│   models.py
│   README.md
│   
├───instance
│       ppdb.sqlite3
│       
├───static
│   ├───css
│   │       style.css
│   │       
│   ├───images
│   │       background.png       
│   │       
│   └───resumes
│           sql_commands.png     
│           W6g-5.png
│
├───templates
│   │   index.html
│   │   
│   ├───admin
│   │       applications.html    
│   │       companies.html       
│   │       dashboard.html       
│   │       editcompany.html
│   │       editstudent.html
│   │       history.html
│   │       navbar.html
│   │       searched_companies.html
│   │       searched_students.html
│   │       students.html
│   │
│   ├───auth
│   │       login.html
│   │
│   ├───company
│   │   │   applications.html
│   │   │   create_drive.html
│   │   │   dashboard.html
│   │   │   drives.html
│   │   │   navbar.html
│   │   │   profile.html
│   │   │   update_drive.html
│   │   │   view_application.html
│   │   │   view_applications.html
│   │   │
│   │   └───auth
│   │           register.html
│   │
│   └───student
│           applied_jobs.html
│           dashboard.html
│           navbar.html
│           profile.html
│           register.html
│           status.html
│           view_drive.html
│
└───__pycache__
        app.cpython-312.pyc
        models.cpython-312.pyc

```


## Entity Relationship Diagram

You can find entity relationship diagram here:

![ER Diagram](/static/images/erd_pp_application.png)

## How to run the code

### 1 Clone the Repository
```bash
git clone https://github.com//placement-pa-mad1jan26.git
cd placement-pa-mad1jan26
```

### 2 Install the dependencies

```bash
pip install flask, flask_sqlalchemy
```

### 3 Run the code

```bash
python app.py
```

## Latest update

I have updated the history route inside the admin dashboard where the glitch was:

- The previous logic was considering selected and rejected students from cancelled drives and completed drives.
- It was also considering drives of blacklisted companies.

 - So, the effect of the above:

  - The total selected and total rejected cards on the dashboard were higher.
  - But the selected and rejected per drive in the Completed Drives History Table were different.

### The earlier implementation:

Directly counted all applications with status selected or rejected.

Did not check:

- Whether the company was approved
- Whether the drive status was completed

So cancelled drives and blacklisted companies were unintentionally included in statistics.

This resulted in cancelled drives and blacklisted companies being inadvertently included in the statistics.

### What I have done to solve this

- A for loop was run for all the companies, and the approved companies were found inside them, for which another loop was added to fetch the status of the drive of the approved companies if it was completed or not, and another loop was added to fetch the application status if it was selected or rejected and the total student count or total reject students count was added by += 1, and also the drive.selected and drive.rejected were used for a for loop for drive in company.hiring_drives to fetch the total applications received for the drive.