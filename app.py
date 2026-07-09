# from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
# from config import MySQL, get_id
# from werkzeug.utils import secure_filename
# import os
# from datetime import datetime
# import smtplib
# from email.message import EmailMessage

# app = Flask(__name__)
# app.secret_key = os.getenv("SECRET_KEY") or "your-secret-key-change-in-production"

# # Email Configuration
# EMAIL_HOST = "smtp.gmail.com"
# EMAIL_PORT = 587
# EMAIL_USER = "smtp.maileruse@gmail.com"
# EMAIL_PASSWORD = "qobi koya tasp yvxz"

# # Upload Configuration
# UPLOAD_FOLDER = os.path.join('static', 'uploads')
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# # Initialize MySQL
# mysql = MySQL()

# # ============================================
# # HELPER FUNCTIONS
# # ============================================

# def login_required(f):
#     """Decorator to protect routes"""
#     from functools import wraps
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'login_id' not in session:
#             flash('Please login first', 'error')
#             return redirect(url_for('login'))
#         return f(*args, **kwargs)
#     return decorated_function

# def admin_required(f):
#     """Decorator for admin-only routes"""
#     from functools import wraps
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'login_id' not in session or session.get('usertype') != 'admin':
#             flash('Access denied', 'error')
#             return redirect(url_for('login'))
#         return f(*args, **kwargs)
#     return decorated_function

# # ============================================
# # EMAIL HELPER FUNCTIONS
# # ============================================

# def send_email(to_email, subject, body):
#     """Send email using SMTP"""
#     try:
#         msg = EmailMessage()
#         msg['Subject'] = subject
#         msg['From'] = EMAIL_USER
#         msg['To'] = to_email
#         msg.set_content(body)
        
#         with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
#             server.starttls()
#             server.login(EMAIL_USER, EMAIL_PASSWORD)
#             server.send_message(msg)
        
#         print(f"✅ Email sent to {to_email}")
#         return True
#     except Exception as e:
#         print(f"❌ Email error: {e}")
#         return False

# def send_validator_approval_email(validator_email, validator_name, username, password):
#     """Send approval email to validator"""
#     subject = "Validator Account Approved - Startup Idea Validator"
#     body = f"""
# Hello {validator_name},

# Congratulations! Your validator account has been approved.

# Login Credentials:
# -------------------
# Username: {username}
# Password: {password}
# Portal: http://localhost:5000/login

# You can now start reviewing startup ideas in your expertise area.

# Best regards,
# Startup Idea Validator Team
# """
#     return send_email(validator_email, subject, body)

# # ============================================
# # PUBLIC ROUTES
# # ============================================

# @app.route('/')
# def home():
#     """Landing page"""
#     return render_template('home.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     """Login page"""
#     if request.method == 'POST':
#         username = request.form.get('username')
#         password = request.form.get('password')
        
#         if not username or not password:
#             flash('Please enter both username and password', 'error')
#             return render_template('login.html')
        
#         # Check credentials
#         user = mysql.find_one('login', {'username': username})
        
#         if user and user['password'] == password:
#             # Set session
#             session['login_id'] = user['id']
#             session['username'] = user['username']
#             session['usertype'] = user['usertype']
            
#             flash(f'Welcome back, {username}!', 'success')
            
#             # Redirect based on user type
#             if user['usertype'] == 'admin':
#                 return redirect(url_for('admin_dashboard'))
#             elif user['usertype'] == 'validator':
#                 return redirect(url_for('validator_dashboard'))
#             else:
#                 return redirect(url_for('founder_dashboard'))
#         else:
#             flash('Invalid username or password', 'error')
    
#     return render_template('login.html')

# @app.route('/signup', methods=['GET', 'POST'])
# def signup():
#     """Signup page for Founders"""
#     if request.method == 'POST':
#         name = request.form.get('name')
#         email = request.form.get('email')
#         contact = request.form.get('contact')
#         address = request.form.get('address')
#         username = request.form.get('username')
#         password = request.form.get('password')
#         confirm_password = request.form.get('confirm_password')
        
#         if not all([name, email, username, password]):
#             flash('Please fill all required fields', 'error')
#             return render_template('signup.html')
        
#         if password != confirm_password:
#             flash('Passwords do not match', 'error')
#             return render_template('signup.html')
        
#         existing = mysql.find_one('login', {'username': username})
#         if existing:
#             flash('Username already exists', 'error')
#             return render_template('signup.html')
        
#         existing_email = mysql.find_one('users', {'email': email})
#         if existing_email:
#             flash('Email already registered', 'error')
#             return render_template('signup.html')
        
#         try:
#             login_data = {
#                 'username': username,
#                 'password': password,
#                 'usertype': 'user'
#             }
#             login_id = mysql.insert_one('login', login_data)
            
#             user_data = {
#                 'login_id': login_id,
#                 'name': name,
#                 'email': email,
#                 'contact': contact,
#                 'address': address
#             }
#             mysql.insert_one('users', user_data)
            
#             flash('Registration successful! Please login.', 'success')
#             return redirect(url_for('login'))
        
#         except Exception as e:
#             flash(f'Registration failed: {str(e)}', 'error')
#             return render_template('signup.html')
    
#     return render_template('signup.html')

# @app.route('/logout')
# def logout():
#     """Logout user"""
#     session.clear()
#     flash('You have been logged out', 'success')
#     return redirect(url_for('home'))

# # ============================================
# # ADMIN ROUTES
# # ============================================

# @app.route('/admin')
# @login_required
# @admin_required
# def admin_dashboard():
#     """Admin dashboard"""
#     stats = {
#         'total_ideas': mysql.count('idea'),
#         'pending_ideas': mysql.count('idea', {'status': 'Pending'}),
#         'total_validators': mysql.count('validator'),
#         'total_users': mysql.count('users')
#     }
    
#     recent_query = """
#         SELECT i.id, i.full_name, i.idea_title, i.status, i.created_at 
#         FROM idea i 
#         ORDER BY i.created_at DESC 
#         LIMIT 5
#     """
#     recent_ideas = mysql.execute_query(recent_query, fetch=True) or []
    
#     return render_template('admin/dashboard.html', stats=stats, recent_ideas=recent_ideas)

# @app.route('/admin/validators', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_validators():
#     """Manage validators with email approval"""
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'add':
#             # Add new validator
#             try:
#                 name = request.form.get('name')
#                 email = request.form.get('email')
#                 contact = request.form.get('contact')
#                 address = request.form.get('address')
#                 username = request.form.get('username')
#                 password = request.form.get('password')
#                 expertise = request.form.get('expertise')
#                 experience = request.form.get('experience')
                
#                 # Check username
#                 existing = mysql.find_one('login', {'username': username})
#                 if existing:
#                     flash('Username already exists', 'error')
#                     return redirect(url_for('admin_validators'))
                
#                 # Insert login
#                 login_data = {
#                     'username': username,
#                     'password': password,
#                     'usertype': 'validator'
#                 }
#                 login_id = mysql.insert_one('login', login_data)
                
#                 # Insert validator
#                 validator_data = {
#                     'login_id': login_id,
#                     'name': name,
#                     'email': email,
#                     'contact': contact,
#                     'address': address,
#                     'expertise': expertise,
#                     'experience': experience,
#                     'status': 'Pending'
#                 }
#                 mysql.insert_one('validator', validator_data)
                
#                 flash('Validator added successfully! Status: Pending approval.', 'success')
#             except Exception as e:
#                 flash(f'Error adding validator: {str(e)}', 'error')
        
#         elif action == 'approve':
#             # Approve validator and send email
#             validator_id = request.form.get('validator_id')
            
#             try:
#                 # Get validator details
#                 validator = mysql.find_one('validator', {'id': int(validator_id)})
#                 if validator:
#                     # Get login credentials
#                     login = mysql.find_one('login', {'id': validator['login_id']})
                    
#                     # Update status
#                     mysql.update_one('validator', {'id': int(validator_id)}, {'status': 'Approved'})
                    
#                     # Send email
#                     email_sent = send_validator_approval_email(
#                         validator['email'],
#                         validator['name'],
#                         login['username'],
#                         login['password']
#                     )
                    
#                     if email_sent:
#                         flash(f'Validator approved! Email sent to {validator["email"]}', 'success')
#                     else:
#                         flash('Validator approved but email failed to send', 'warning')
#                 else:
#                     flash('Validator not found', 'error')
#             except Exception as e:
#                 flash(f'Error approving validator: {str(e)}', 'error')
        
#         return redirect(url_for('admin_validators'))
    
#     # GET request
#     validators = mysql.find_all('validator')
#     expertise_list = mysql.find_all('expertise')
#     return render_template('admin/validators.html', validators=validators, expertise_list=expertise_list)

# @app.route('/admin/ideas')
# @login_required
# @admin_required
# def admin_ideas():
#     """View all ideas"""
#     ideas = mysql.find_all('idea')
#     return render_template('admin/ideas.html', ideas=ideas)

# @app.route('/admin/ideas/<int:idea_id>/details')
# @login_required
# @admin_required
# def admin_idea_details(idea_id):
#     """Get idea review details as JSON"""
#     try:
#         # Get idea
#         idea = mysql.find_one('idea', {'id': idea_id})
#         if not idea:
#             return jsonify({'error': 'Idea not found'}), 404
        
#         # Get review if approved
#         if idea.get('status') == 'Approved':
#             review = mysql.find_one('approved_reviews', {'idea_id': idea_id})
#             if review:
#                 return jsonify({
#                     'idea_title': idea['idea_title'],
#                     'scores': eval(review.get('scores', '{}')),  # Convert string to dict
#                     'total_score': review.get('total_score'),
#                     'max_score': review.get('max_score'),
#                     'review_file': review.get('review_file')
#                 })
        
#         return jsonify({'error': 'No review found'}), 404
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/admin/analytics')
# @login_required
# @admin_required
# def admin_analytics():
#     """Analytics page"""
#     total_users = mysql.count('users')
#     total_validators = mysql.count('validator')
#     approved_validators = mysql.count('validator', {'status': 'Approved'})
#     total_ideas = mysql.count('idea')
#     approved_ideas = mysql.count('idea', {'status': 'Approved'})
    
#     return render_template('admin/analytics.html', 
#                          total_users=total_users, 
#                          total_validators=total_validators,
#                          approved_validators=approved_validators,
#                          total_ideas=total_ideas,
#                          approved_ideas=approved_ideas)

# @app.route('/admin/profile')
# @login_required
# @admin_required
# def admin_profile():
#     """Admin profile"""
#     return render_template('admin/profile.html')

# @app.route('/admin/feedback')
# @login_required
# @admin_required
# def admin_feedback():
#     """View feedback"""
#     feedback_list = mysql.find_all('feedback')
#     return render_template('admin/feedback.html', feedback_list=feedback_list)

# @app.route('/admin/founders', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_manage_founders():
#     """Manage founders/users and expertise"""
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'add_expertise':
#             # Add new expertise
#             expertise_name = request.form.get('expertise_name')
#             if expertise_name:
#                 try:
#                     # Check if exists
#                     existing = mysql.find_one('expertise', {'name': expertise_name})
#                     if existing:
#                         flash('Expertise already exists', 'warning')
#                     else:
#                         mysql.insert_one('expertise', {'name': expertise_name})
#                         flash(f'Expertise "{expertise_name}" added successfully!', 'success')
#                 except Exception as e:
#                     flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_manage_founders'))
    
#     # GET request
#     users = mysql.find_all('users')
#     expertise_list = mysql.find_all('expertise')
#     total_users = mysql.count('users')
    
#     return render_template('admin/manage_founders.html', 
#                          users=users, 
#                          expertise_list=expertise_list,
#                          total_users=total_users)

# @app.route('/admin/settings', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_settings():
#     """Settings page - scoring configuration"""
#     if request.method == 'POST':
#         max_score = request.form.get('max_score')
#         scale_type = request.form.get('scale_type', 'points')
        
#         try:
#             max_score = int(max_score)
#             if max_score < 5 or max_score > 100:
#                 flash('Max score must be between 5 and 100', 'error')
#                 return redirect(url_for('admin_settings'))
            
#             # Check if settings exist
#             settings = mysql.find_one('settings', {'setting_key': 'platform'})
            
#             if settings:
#                 # Update
#                 mysql.update_one('settings', {'setting_key': 'platform'}, {
#                     'max_score': max_score,
#                     'scale_type': scale_type
#                 })
#             else:
#                 # Insert
#                 mysql.insert_one('settings', {
#                     'setting_key': 'platform',
#                     'max_score': max_score,
#                     'scale_type': scale_type
#                 })
            
#             flash('Settings updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_settings'))
    
#     # GET request
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     if not settings:
#         settings = {'max_score': 5, 'scale_type': 'points'}
    
#     return render_template('admin/settings.html', settings=settings)

# @app.route('/admin/account', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_account():
#     """Account settings"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'update_profile':
#             # Update profile (if admin profile exists in users table)
#             name = request.form.get('name')
#             email = request.form.get('email')
            
#             try:
#                 # For admin, we can create or update in users table
#                 admin_user = mysql.find_one('users', {'login_id': login_id})
#                 if admin_user:
#                     mysql.update_one('users', {'login_id': login_id}, {
#                         'name': name,
#                         'email': email
#                     })
#                 else:
#                     mysql.insert_one('users', {
#                         'login_id': login_id,
#                         'name': name,
#                         'email': email,
#                         'contact': '',
#                         'address': ''
#                     })
                
#                 flash('Profile updated successfully!', 'success')
#             except Exception as e:
#                 flash(f'Error: {str(e)}', 'error')
        
#         elif action == 'update_password':
#             # Update password
#             current_password = request.form.get('current_password')
#             new_password = request.form.get('new_password')
#             confirm_password = request.form.get('confirm_password')
            
#             try:
#                 # Verify current password
#                 login = mysql.find_one('login', {'id': login_id})
#                 if login['password'] != current_password:
#                     flash('Current password is incorrect', 'error')
#                 elif new_password != confirm_password:
#                     flash('New passwords do not match', 'error')
#                 elif len(new_password) < 6:
#                     flash('Password must be at least 6 characters', 'error')
#                 else:
#                     mysql.update_one('login', {'id': login_id}, {'password': new_password})
#                     flash('Password updated successfully!', 'success')
#             except Exception as e:
#                 flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_account'))
    
#     # GET request
#     login_info = mysql.find_one('login', {'id': login_id})
#     admin_user = mysql.find_one('users', {'login_id': login_id})
    
#     if not admin_user:
#         admin_user = {'name': 'System Admin', 'email': 'admin@validator.com'}
    
#     return render_template('admin/account.html', 
#                          login=login_info, 
#                          user=admin_user)

# # ============================================
# # FOUNDER ROUTES  
# # ============================================

# @app.route('/founder')
# @login_required
# def founder_dashboard():
#     """Founder dashboard"""
#     login_id = session.get('login_id')
    
#     stats = {
#         'total': mysql.count('idea', {'user_id': login_id}),
#         'validated': mysql.count('idea', {'user_id': login_id, 'status': 'Approved'}),
#         'pending': mysql.count('idea', {'user_id': login_id, 'status': 'Pending'})
#     }
    
#     recent_query = """
#         SELECT id, idea_title, status, created_at, field
#         FROM idea 
#         WHERE user_id = %s 
#         ORDER BY created_at DESC 
#         LIMIT 3
#     """
#     recent_ideas = mysql.execute_query(recent_query, (login_id,), fetch=True) or []
    
#     return render_template('founder/dashboard.html', stats=stats, recent_ideas=recent_ideas)

# @app.route('/founder/my-ideas')
# @login_required
# def founder_my_ideas():
#     """View all my ideas"""
#     login_id = session.get('login_id')
    
#     query = """
#         SELECT i.*, 
#                ar.total_score, 
#                ar.max_score,
#                ar.review_file
#         FROM idea i
#         LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
#         WHERE i.user_id = %s
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (login_id,), fetch=True) or []
    
#     return render_template('founder/my_ideas.html', ideas=ideas)

# @app.route('/founder/create-idea', methods=['GET', 'POST'])
# @login_required
# def founder_create_idea():
#     """Create new idea"""
#     if request.method == 'POST':
#         login_id = session.get('login_id')
        
#         full_name = request.form.get('fullName')
#         idea_title = request.form.get('name')
#         email = request.form.get('email')
#         phone = request.form.get('phone')
#         age = request.form.get('age')
#         education = request.form.get('education')
#         field = request.form.get('field')
#         message = request.form.get('message')
#         address = request.form.get('address')
        
#         if not all([full_name, idea_title, email, phone, field, message]):
#             flash('Please fill all required fields', 'error')
#             return redirect(url_for('founder_create_idea'))
        
#         # Handle file uploads
#         idea_file = request.files.get('ideaFile')
#         document_file = request.files.get('documentFile')
        
#         idea_filename = None
#         document_filename = None
        
#         if idea_file and idea_file.filename:
#             idea_filename = secure_filename(idea_file.filename)
#             idea_file.save(os.path.join(app.config['UPLOAD_FOLDER'], idea_filename))
        
#         if document_file and document_file.filename:
#             document_filename = secure_filename(document_file.filename)
#             document_file.save(os.path.join(app.config['UPLOAD_FOLDER'], document_filename))
        
#         try:
#             idea_data = {
#                 'user_id': login_id,
#                 'full_name': full_name,
#                 'idea_title': idea_title,
#                 'email': email,
#                 'phone': phone,
#                 'age': age,
#                 'education': education,
#                 'field': field,
#                 'message': message,
#                 'address': address,
#                 'idea_file': idea_filename,
#                 'document_file': document_filename,
#                 'status': 'Pending'
#             }
            
#             mysql.insert_one('idea', idea_data)
#             flash('Idea submitted successfully!', 'success')
#             return redirect(url_for('founder_my_ideas'))
        
#         except Exception as e:
#             flash(f'Error submitting idea: {str(e)}', 'error')
#             return redirect(url_for('founder_create_idea'))
    
#     expertise_list = mysql.find_all('expertise')
#     return render_template('founder/create_idea.html', expertise_list=expertise_list)

# @app.route('/founder/profile', methods=['GET', 'POST'])
# @login_required
# def founder_profile():
#     """Founder profile management"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         full_name = request.form.get('fullName')
#         email = request.form.get('email')
#         phone = request.form.get('phone')
#         username = request.form.get('username')
        
#         try:
#             user_updates = {
#                 'name': full_name,
#                 'email': email,
#                 'contact': phone
#             }
#             mysql.update_one('users', {'login_id': login_id}, user_updates)
            
#             login_updates = {'username': username}
#             mysql.update_one('login', {'id': login_id}, login_updates)
            
#             flash('Profile updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error updating profile: {str(e)}', 'error')
        
#         return redirect(url_for('founder_profile'))
    
#     user = mysql.find_one('users', {'login_id': login_id})
#     login_info = mysql.find_one('login', {'id': login_id})
    
#     if not user or not login_info:
#         flash('User not found', 'error')
#         return redirect(url_for('founder_dashboard'))
    
#     profile_data = {
#         'fullName': user.get('name'),
#         'email': user.get('email'),
#         'phone': user.get('contact'),
#         'username': login_info.get('username'),
#         'role': login_info.get('usertype')
#     }
    
#     return render_template('founder/profile.html', profile=profile_data)

# @app.route('/founder/feedback', methods=['GET', 'POST'])
# @login_required
# def founder_feedback():
#     """Submit feedback"""
#     if request.method == 'POST':
#         login_id = session.get('login_id')
        
#         category = request.form.get('category')
#         subject = request.form.get('subject')
#         message = request.form.get('message')
#         rating = request.form.get('rating')
        
#         if not all([category, subject, message, rating]):
#             flash('Please fill all fields', 'error')
#             return redirect(url_for('founder_feedback'))
        
#         try:
#             feedback_data = {
#                 'login_id': login_id,
#                 'username': session.get('username'),
#                 'category': category,
#                 'subject': subject,
#                 'message': message,
#                 'rating': int(rating)
#             }
            
#             mysql.insert_one('feedback', feedback_data)
#             flash('Feedback submitted successfully!', 'success')
#             return redirect(url_for('founder_dashboard'))
        
#         except Exception as e:
#             flash(f'Error: {str(e)}', 'error')
#             return redirect(url_for('founder_feedback'))
    
#     return render_template('founder/feedback.html')

# # ============================================
# # VALIDATOR ROUTES
# # ============================================

# @app.route('/validator')
# @login_required
# def validator_dashboard():
#     """Validator dashboard"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator:
#         flash('Validator profile not found', 'error')
#         return redirect(url_for('login'))
    
#     if validator.get('status') != 'Approved':
#         return render_template('validator/pending.html')
    
#     expertise = validator.get('expertise')
    
#     ideas_query = """
#         SELECT id, idea_title, full_name, status, created_at, field
#         FROM idea 
#         WHERE field = %s 
#         ORDER BY created_at DESC
#     """
#     all_ideas = mysql.execute_query(ideas_query, (expertise,), fetch=True) or []
    
#     active_count = len([i for i in all_ideas if i['status'] == 'Pending'])
#     completed_count = len([i for i in all_ideas if i['status'] in ['Approved', 'Rejected']])
    
#     stats = {
#         'active': active_count,
#         'completed': completed_count,
#         'expertise': expertise
#     }
    
#     return render_template('validator/dashboard.html', stats=stats, ideas=all_ideas[:5])

# @app.route('/validator/active-ideas')
# @login_required
# def validator_active_ideas():
#     """View all active ideas"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator or validator.get('status') != 'Approved':
#         flash('Access denied', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     expertise = validator.get('expertise')
    
#     query = """
#         SELECT i.*, s.max_score
#         FROM idea i
#         LEFT JOIN settings s ON s.setting_key = 'platform'
#         WHERE i.field = %s AND i.status = 'Pending'
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     max_score = settings.get('max_score', 5) if settings else 5
    
#     return render_template('validator/active_ideas.html', ideas=ideas, max_score=max_score)

# @app.route('/validator/past-ideas')
# @login_required
# def validator_past_ideas():
#     """View all reviewed ideas"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator:
#         flash('Validator profile not found', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     expertise = validator.get('expertise')
    
#     query = """
#         SELECT i.id, i.idea_title, i.full_name, i.status, i.created_at,
#                ar.total_score, ar.max_score
#         FROM idea i
#         LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
#         WHERE i.field = %s AND i.status IN ('Approved', 'Rejected')
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
#     return render_template('validator/past_ideas.html', ideas=ideas)

# @app.route('/validator/review/<int:idea_id>', methods=['GET', 'POST'])
# @login_required
# def validator_review_idea(idea_id):
#     """Review and score an idea"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator or validator.get('status') != 'Approved':
#         flash('Access denied', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     idea = mysql.find_one('idea', {'id': idea_id})
#     if not idea:
#         flash('Idea not found', 'error')
#         return redirect(url_for('validator_active_ideas'))
    
#     if idea.get('status') != 'Pending':
#         flash('This idea has already been reviewed', 'warning')
#         return redirect(url_for('validator_past_ideas'))
    
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'approve':
#             scores = {
#                 'innovation': int(request.form.get('innovation', 0)),
#                 'feasibility': int(request.form.get('feasibility', 0)),
#                 'market': int(request.form.get('market', 0)),
#                 'scalability': int(request.form.get('scalability', 0)),
#                 'business_model': int(request.form.get('business_model', 0))
#             }
            
#             total_score = sum(scores.values())
#             settings = mysql.find_one('settings', {'setting_key': 'platform'})
#             max_score = (settings.get('max_score', 5) if settings else 5) * 5
            
#             review_file = request.files.get('reviewFile')
#             review_filename = None
            
#             if review_file and review_file.filename:
#                 review_filename = secure_filename(f"review_{idea_id}_{review_file.filename}")
#                 review_file.save(os.path.join(app.config['UPLOAD_FOLDER'], review_filename))
            
#             review_data = {
#                 'idea_id': idea_id,
#                 'validator_id': login_id,
#                 'scores': str(scores),
#                 'total_score': total_score,
#                 'max_score': max_score,
#                 'review_file': review_filename,
#                 'status': 'Approved'
#             }
#             mysql.insert_one('approved_reviews', review_data)
            
#             mysql.update_one('idea', {'id': idea_id}, {
#                 'status': 'Approved',
#                 'reviewed_by': login_id
#             })
            
#             flash('Idea approved successfully!', 'success')
#             return redirect(url_for('validator_past_ideas'))
        
#         elif action == 'reject':
#             reason = request.form.get('reason', 'No reason provided')
            
#             reject_data = {
#                 'idea_id': idea_id,
#                 'validator_id': login_id,
#                 'reason': reason,
#                 'status': 'Rejected'
#             }
#             mysql.insert_one('rejected_reviews', reject_data)
            
#             mysql.update_one('idea', {'id': idea_id}, {
#                 'status': 'Rejected',
#                 'reviewed_by': login_id
#             })
            
#             flash('Idea rejected', 'success')
#             return redirect(url_for('validator_past_ideas'))
    
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     max_score = settings.get('max_score', 5) if settings else 5
    
#     return render_template('validator/review_idea.html', idea=idea, max_score=max_score)

# @app.route('/validator/profile', methods=['GET', 'POST'])
# @login_required
# def validator_profile():
#     """Validator profile management"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         name = request.form.get('name')
#         email = request.form.get('email')
#         username = request.form.get('username')
#         password = request.form.get('password')
        
#         try:
#             validator_updates = {
#                 'name': name,
#                 'email': email
#             }
#             mysql.update_one('validator', {'login_id': login_id}, validator_updates)
            
#             login_updates = {'username': username}
#             if password:
#                 login_updates['password'] = password
            
#             mysql.update_one('login', {'id': login_id}, login_updates)
            
#             flash('Profile updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error updating profile: {str(e)}', 'error')
        
#         return redirect(url_for('validator_profile'))
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     login_info = mysql.find_one('login', {'id': login_id})
    
#     if not validator or not login_info:
#         flash('Profile not found', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     profile_data = {
#         'name': validator.get('name'),
#         'email': validator.get('email'),
#         'username': login_info.get('username'),
#         'expertise': validator.get('expertise'),
#         'experience': validator.get('experience'),
#         'status': validator.get('status')
#     }
    
#     return render_template('validator/profile.html', profile=profile_data)

# # ============================================
# # ERROR HANDLERS
# # ============================================

# @app.errorhandler(404)
# def page_not_found(e):
#     return render_template('404.html'), 404

# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html'), 500

# # ============================================
# # RUN APP
# # ============================================

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)

# from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
# from config import MySQL, get_id
# from werkzeug.utils import secure_filename
# import os
# from datetime import datetime
# import smtplib
# from email.message import EmailMessage

# app = Flask(__name__)
# app.secret_key = os.getenv("SECRET_KEY") or "your-secret-key-change-in-production"

# # Email Configuration
# EMAIL_HOST = "smtp.gmail.com"
# EMAIL_PORT = 587
# EMAIL_USER = "smtp.maileruse@gmail.com"
# EMAIL_PASSWORD = "qobi koya tasp yvxz"

# # Upload Configuration
# UPLOAD_FOLDER = os.path.join('static', 'uploads')
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# # Initialize MySQL
# mysql = MySQL()

# # ============================================
# # HELPER FUNCTIONS
# # ============================================

# def login_required(f):
#     """Decorator to protect routes"""
#     from functools import wraps
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'login_id' not in session:
#             flash('Please login first', 'error')
#             return redirect(url_for('login'))
#         return f(*args, **kwargs)
#     return decorated_function

# def admin_required(f):
#     """Decorator for admin-only routes"""
#     from functools import wraps
#     @wraps(f)
#     def decorated_function(*args, **kwargs):
#         if 'login_id' not in session or session.get('usertype') != 'admin':
#             flash('Access denied', 'error')
#             return redirect(url_for('login'))
#         return f(*args, **kwargs)
#     return decorated_function

# # ============================================
# # EMAIL HELPER FUNCTIONS
# # ============================================

# def send_email(to_email, subject, body):
#     """Send email using SMTP"""
#     try:
#         msg = EmailMessage()
#         msg['Subject'] = subject
#         msg['From'] = EMAIL_USER
#         msg['To'] = to_email
#         msg.set_content(body)
        
#         with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
#             server.starttls()
#             server.login(EMAIL_USER, EMAIL_PASSWORD)
#             server.send_message(msg)
        
#         print(f"✅ Email sent to {to_email}")
#         return True
#     except Exception as e:
#         print(f"❌ Email error: {e}")
#         return False

# def send_validator_approval_email(validator_email, validator_name, username, password):
#     """Send approval email to validator"""
#     subject = "Validator Account Approved - Startup Idea Validator"
#     body = f"""
# Hello {validator_name},

# Congratulations! Your validator account has been approved.

# Login Credentials:
# -------------------
# Username: {username}
# Password: {password}
# Portal: http://localhost:5000/login

# You can now start reviewing startup ideas in your expertise area.

# Best regards,
# Startup Idea Validator Team
# """
#     return send_email(validator_email, subject, body)

# # ============================================
# # PUBLIC ROUTES
# # ============================================

# @app.route('/')
# def home():
#     """Landing page"""
#     return render_template('home.html')

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     """Login page"""
#     if request.method == 'POST':
#         username = request.form.get('username')
#         password = request.form.get('password')
        
#         if not username or not password:
#             flash('Please enter both username and password', 'error')
#             return render_template('login.html')
        
#         # Check credentials
#         user = mysql.find_one('login', {'username': username})
        
#         if user and user['password'] == password:
#             # Set session
#             session['login_id'] = user['id']
#             session['username'] = user['username']
#             session['usertype'] = user['usertype']
            
#             flash(f'Welcome back, {username}!', 'success')
            
#             # Redirect based on user type
#             if user['usertype'] == 'admin':
#                 return redirect(url_for('admin_dashboard'))
#             elif user['usertype'] == 'validator':
#                 return redirect(url_for('validator_dashboard'))
#             else:
#                 return redirect(url_for('founder_dashboard'))
#         else:
#             flash('Invalid username or password', 'error')
    
#     return render_template('login.html')

# @app.route('/signup', methods=['GET', 'POST'])
# def signup():
#     """Signup page for Founders"""
#     if request.method == 'POST':
#         name = request.form.get('name')
#         email = request.form.get('email')
#         contact = request.form.get('contact')
#         address = request.form.get('address')
#         username = request.form.get('username')
#         password = request.form.get('password')
#         confirm_password = request.form.get('confirm_password')
        
#         if not all([name, email, username, password]):
#             flash('Please fill all required fields', 'error')
#             return render_template('signup.html')
        
#         if password != confirm_password:
#             flash('Passwords do not match', 'error')
#             return render_template('signup.html')
        
#         existing = mysql.find_one('login', {'username': username})
#         if existing:
#             flash('Username already exists', 'error')
#             return render_template('signup.html')
        
#         existing_email = mysql.find_one('users', {'email': email})
#         if existing_email:
#             flash('Email already registered', 'error')
#             return render_template('signup.html')
        
#         try:
#             login_data = {
#                 'username': username,
#                 'password': password,
#                 'usertype': 'user'
#             }
#             login_id = mysql.insert_one('login', login_data)
            
#             user_data = {
#                 'login_id': login_id,
#                 'name': name,
#                 'email': email,
#                 'contact': contact,
#                 'address': address
#             }
#             mysql.insert_one('users', user_data)
            
#             flash('Registration successful! Please login.', 'success')
#             return redirect(url_for('login'))
        
#         except Exception as e:
#             flash(f'Registration failed: {str(e)}', 'error')
#             return render_template('signup.html')
    
#     return render_template('signup.html')

# @app.route('/logout')
# def logout():
#     """Logout user"""
#     session.clear()
#     flash('You have been logged out', 'success')
#     return redirect(url_for('home'))

# # ============================================
# # ADMIN ROUTES
# # ============================================

# @app.route('/admin')
# @login_required
# @admin_required
# def admin_dashboard():
#     """Admin dashboard"""
#     stats = {
#         'total_ideas': mysql.count('idea'),
#         'pending_ideas': mysql.count('idea', {'status': 'Pending'}),
#         'total_validators': mysql.count('validator'),
#         'total_users': mysql.count('users')
#     }
    
#     recent_query = """
#         SELECT i.id, i.full_name, i.idea_title, i.status, i.created_at 
#         FROM idea i 
#         ORDER BY i.created_at DESC 
#         LIMIT 5
#     """
#     recent_ideas = mysql.execute_query(recent_query, fetch=True) or []
    
#     return render_template('admin/dashboard.html', stats=stats, recent_ideas=recent_ideas)

# @app.route('/admin/validators', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_validators():
#     """Manage validators with email approval"""
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'add':
#             # Add new validator
#             try:
#                 name = request.form.get('name')
#                 email = request.form.get('email')
#                 contact = request.form.get('contact')
#                 address = request.form.get('address')
#                 username = request.form.get('username')
#                 password = request.form.get('password')
#                 expertise = request.form.get('expertise')
#                 experience = request.form.get('experience')
                
#                 # Check username
#                 existing = mysql.find_one('login', {'username': username})
#                 if existing:
#                     flash('Username already exists', 'error')
#                     return redirect(url_for('admin_validators'))
                
#                 # Insert login
#                 login_data = {
#                     'username': username,
#                     'password': password,
#                     'usertype': 'validator'
#                 }
#                 login_id = mysql.insert_one('login', login_data)
                
#                 # Insert validator
#                 validator_data = {
#                     'login_id': login_id,
#                     'name': name,
#                     'email': email,
#                     'contact': contact,
#                     'address': address,
#                     'expertise': expertise,
#                     'experience': experience,
#                     'status': 'Pending'
#                 }
#                 mysql.insert_one('validator', validator_data)
                
#                 flash('Validator added successfully! Status: Pending approval.', 'success')
#             except Exception as e:
#                 flash(f'Error adding validator: {str(e)}', 'error')
        
#         elif action == 'approve':
#             # Approve validator and send email
#             validator_id = request.form.get('validator_id')
            
#             try:
#                 # Get validator details
#                 validator = mysql.find_one('validator', {'id': int(validator_id)})
#                 if validator:
#                     # Get login credentials
#                     login = mysql.find_one('login', {'id': validator['login_id']})
                    
#                     # Update status
#                     mysql.update_one('validator', {'id': int(validator_id)}, {'status': 'Approved'})
                    
#                     # Send email
#                     email_sent = send_validator_approval_email(
#                         validator['email'],
#                         validator['name'],
#                         login['username'],
#                         login['password']
#                     )
                    
#                     if email_sent:
#                         flash(f'Validator approved! Email sent to {validator["email"]}', 'success')
#                     else:
#                         flash('Validator approved but email failed to send', 'warning')
#                 else:
#                     flash('Validator not found', 'error')
#             except Exception as e:
#                 flash(f'Error approving validator: {str(e)}', 'error')
        
#         return redirect(url_for('admin_validators'))
    
#     # GET request
#     validators = mysql.find_all('validator')
#     expertise_list = mysql.find_all('expertise')
#     return render_template('admin/validators.html', validators=validators, expertise_list=expertise_list)

# @app.route('/admin/ideas')
# @login_required
# @admin_required
# def admin_ideas():
#     """View all ideas"""
#     ideas = mysql.find_all('idea')
#     return render_template('admin/ideas.html', ideas=ideas)

# @app.route('/admin/ideas/<int:idea_id>/details')
# @login_required
# @admin_required
# def admin_idea_details(idea_id):
#     """Get idea review details as JSON"""
#     try:
#         # Get idea
#         idea = mysql.find_one('idea', {'id': idea_id})
#         if not idea:
#             return jsonify({'error': 'Idea not found'}), 404
        
#         # Get review if approved
#         if idea.get('status') == 'Approved':
#             review = mysql.find_one('approved_reviews', {'idea_id': idea_id})
#             if review:
#                 return jsonify({
#                     'idea_title': idea['idea_title'],
#                     'scores': eval(review.get('scores', '{}')),  # Convert string to dict
#                     'total_score': review.get('total_score'),
#                     'max_score': review.get('max_score'),
#                     'review_file': review.get('review_file')
#                 })
        
#         return jsonify({'error': 'No review found'}), 404
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/admin/analytics')
# @login_required
# @admin_required
# def admin_analytics():
#     """Analytics page"""
#     total_users = mysql.count('users')
#     total_validators = mysql.count('validator')
#     approved_validators = mysql.count('validator', {'status': 'Approved'})
#     total_ideas = mysql.count('idea')
#     approved_ideas = mysql.count('idea', {'status': 'Approved'})
    
#     return render_template('admin/analytics.html', 
#                          total_users=total_users, 
#                          total_validators=total_validators,
#                          approved_validators=approved_validators,
#                          total_ideas=total_ideas,
#                          approved_ideas=approved_ideas)

# @app.route('/admin/profile')
# @login_required
# @admin_required
# def admin_profile():
#     """Admin profile"""
#     return render_template('admin/profile.html')

# @app.route('/admin/feedback')
# @login_required
# @admin_required
# def admin_feedback():
#     """View feedback"""
#     feedback_list = mysql.find_all('feedback')
#     return render_template('admin/feedback.html', feedback_list=feedback_list)

# @app.route('/admin/founders', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_manage_founders():
#     """Manage founders/users and expertise"""
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'add_expertise':
#             # Add new expertise
#             expertise_name = request.form.get('expertise_name')
#             if expertise_name:
#                 try:
#                     # Check if exists
#                     existing = mysql.find_one('expertise', {'name': expertise_name})
#                     if existing:
#                         flash('Expertise already exists', 'warning')
#                     else:
#                         mysql.insert_one('expertise', {'name': expertise_name})
#                         flash(f'Expertise "{expertise_name}" added successfully!', 'success')
#                 except Exception as e:
#                     flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_manage_founders'))
    
#     # GET request
#     users = mysql.find_all('users')
#     expertise_list = mysql.find_all('expertise')
#     total_users = mysql.count('users')
    
#     return render_template('admin/manage_founders.html', 
#                          users=users, 
#                          expertise_list=expertise_list,
#                          total_users=total_users)

# @app.route('/admin/settings', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_settings():
#     """Settings page - scoring configuration"""
#     if request.method == 'POST':
#         max_score = request.form.get('max_score')
#         scale_type = request.form.get('scale_type', 'points')
        
#         try:
#             max_score = int(max_score)
#             if max_score < 5 or max_score > 100:
#                 flash('Max score must be between 5 and 100', 'error')
#                 return redirect(url_for('admin_settings'))
            
#             # Check if settings exist
#             settings = mysql.find_one('settings', {'setting_key': 'platform'})
            
#             if settings:
#                 # Update
#                 mysql.update_one('settings', {'setting_key': 'platform'}, {
#                     'max_score': max_score,
#                     'scale_type': scale_type
#                 })
#             else:
#                 # Insert
#                 mysql.insert_one('settings', {
#                     'setting_key': 'platform',
#                     'max_score': max_score,
#                     'scale_type': scale_type
#                 })
            
#             flash('Settings updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_settings'))
    
#     # GET request
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     if not settings:
#         settings = {'max_score': 5, 'scale_type': 'points'}
    
#     return render_template('admin/settings.html', settings=settings)

# @app.route('/admin/account', methods=['GET', 'POST'])
# @login_required
# @admin_required
# def admin_account():
#     """Account settings"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'update_profile':
#             # Update profile (if admin profile exists in users table)
#             name = request.form.get('name')
#             email = request.form.get('email')
            
#             try:
#                 # For admin, we can create or update in users table
#                 admin_user = mysql.find_one('users', {'login_id': login_id})
#                 if admin_user:
#                     mysql.update_one('users', {'login_id': login_id}, {
#                         'name': name,
#                         'email': email
#                     })
#                 else:
#                     mysql.insert_one('users', {
#                         'login_id': login_id,
#                         'name': name,
#                         'email': email,
#                         'contact': '',
#                         'address': ''
#                     })
                
#                 flash('Profile updated successfully!', 'success')
#             except Exception as e:
#                 flash(f'Error: {str(e)}', 'error')
        
#         elif action == 'update_password':
#             # Update password
#             current_password = request.form.get('current_password')
#             new_password = request.form.get('new_password')
#             confirm_password = request.form.get('confirm_password')
            
#             try:
#                 # Verify current password
#                 login = mysql.find_one('login', {'id': login_id})
#                 if login['password'] != current_password:
#                     flash('Current password is incorrect', 'error')
#                 elif new_password != confirm_password:
#                     flash('New passwords do not match', 'error')
#                 elif len(new_password) < 6:
#                     flash('Password must be at least 6 characters', 'error')
#                 else:
#                     mysql.update_one('login', {'id': login_id}, {'password': new_password})
#                     flash('Password updated successfully!', 'success')
#             except Exception as e:
#                 flash(f'Error: {str(e)}', 'error')
        
#         return redirect(url_for('admin_account'))
    
#     # GET request
#     login_info = mysql.find_one('login', {'id': login_id})
#     admin_user = mysql.find_one('users', {'login_id': login_id})
    
#     if not admin_user:
#         admin_user = {'name': 'System Admin', 'email': 'admin@validator.com'}
    
#     return render_template('admin/account.html', 
#                          login=login_info, 
#                          user=admin_user)

# # ============================================
# # FOUNDER ROUTES  
# # ============================================

# @app.route('/founder')
# @login_required
# def founder_dashboard():
#     """Founder dashboard"""
#     login_id = session.get('login_id')
    
#     stats = {
#         'total': mysql.count('idea', {'user_id': login_id}),
#         'validated': mysql.count('idea', {'user_id': login_id, 'status': 'Approved'}),
#         'pending': mysql.count('idea', {'user_id': login_id, 'status': 'Pending'})
#     }
    
#     recent_query = """
#         SELECT id, idea_title, status, created_at, field
#         FROM idea 
#         WHERE user_id = %s 
#         ORDER BY created_at DESC 
#         LIMIT 3
#     """
#     recent_ideas = mysql.execute_query(recent_query, (login_id,), fetch=True) or []
    
#     return render_template('founder/dashboard.html', stats=stats, recent_ideas=recent_ideas)

# @app.route('/founder/my-ideas')
# @login_required
# def founder_my_ideas():
#     """View all my ideas with scores"""
#     login_id = session.get('login_id')
    
#     # Join with approved_reviews to get scores
#     query = """
#         SELECT i.*, 
#                ar.total_score, 
#                ar.max_score,
#                ar.review_file
#         FROM idea i
#         LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
#         WHERE i.user_id = %s
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (login_id,), fetch=True) or []
    
#     return render_template('founder/my_ideas.html', ideas=ideas)

# @app.route('/founder/create-idea', methods=['GET', 'POST'])
# @login_required
# def founder_create_idea():
#     """Create new idea"""
#     if request.method == 'POST':
#         login_id = session.get('login_id')
        
#         full_name = request.form.get('fullName')
#         idea_title = request.form.get('name')
#         email = request.form.get('email')
#         phone = request.form.get('phone')
#         age = request.form.get('age')
#         education = request.form.get('education')
#         field = request.form.get('field')
#         message = request.form.get('message')
#         address = request.form.get('address')
        
#         if not all([full_name, idea_title, email, phone, field, message]):
#             flash('Please fill all required fields', 'error')
#             return redirect(url_for('founder_create_idea'))
        
#         # Handle file uploads
#         idea_file = request.files.get('ideaFile')
#         document_file = request.files.get('documentFile')
        
#         idea_filename = None
#         document_filename = None
        
#         if idea_file and idea_file.filename:
#             idea_filename = secure_filename(idea_file.filename)
#             idea_file.save(os.path.join(app.config['UPLOAD_FOLDER'], idea_filename))
        
#         if document_file and document_file.filename:
#             document_filename = secure_filename(document_file.filename)
#             document_file.save(os.path.join(app.config['UPLOAD_FOLDER'], document_filename))
        
#         try:
#             idea_data = {
#                 'user_id': login_id,
#                 'full_name': full_name,
#                 'idea_title': idea_title,
#                 'email': email,
#                 'phone': phone,
#                 'age': age,
#                 'education': education,
#                 'field': field,
#                 'message': message,
#                 'address': address,
#                 'idea_file': idea_filename,
#                 'document_file': document_filename,
#                 'status': 'Pending'
#             }
            
#             mysql.insert_one('idea', idea_data)
#             flash('Idea submitted successfully!', 'success')
#             return redirect(url_for('founder_my_ideas'))
        
#         except Exception as e:
#             flash(f'Error submitting idea: {str(e)}', 'error')
#             return redirect(url_for('founder_create_idea'))
    
#     expertise_list = mysql.find_all('expertise')
#     return render_template('founder/create_idea.html', expertise_list=expertise_list)

# @app.route('/founder/profile', methods=['GET', 'POST'])
# @login_required
# def founder_profile():
#     """Founder profile management"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         full_name = request.form.get('fullName')
#         email = request.form.get('email')
#         phone = request.form.get('phone')
#         username = request.form.get('username')
        
#         try:
#             user_updates = {
#                 'name': full_name,
#                 'email': email,
#                 'contact': phone
#             }
#             mysql.update_one('users', {'login_id': login_id}, user_updates)
            
#             login_updates = {'username': username}
#             mysql.update_one('login', {'id': login_id}, login_updates)
            
#             flash('Profile updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error updating profile: {str(e)}', 'error')
        
#         return redirect(url_for('founder_profile'))
    
#     user = mysql.find_one('users', {'login_id': login_id})
#     login_info = mysql.find_one('login', {'id': login_id})
    
#     if not user or not login_info:
#         flash('User not found', 'error')
#         return redirect(url_for('founder_dashboard'))
    
#     profile_data = {
#         'fullName': user.get('name'),
#         'email': user.get('email'),
#         'phone': user.get('contact'),
#         'username': login_info.get('username'),
#         'role': login_info.get('usertype')
#     }
    
#     return render_template('founder/profile.html', profile=profile_data)

# @app.route('/founder/feedback', methods=['GET', 'POST'])
# @login_required
# def founder_feedback():
#     """Submit feedback"""
#     if request.method == 'POST':
#         login_id = session.get('login_id')
        
#         category = request.form.get('category')
#         subject = request.form.get('subject')
#         message = request.form.get('message')
#         rating = request.form.get('rating')
        
#         if not all([category, subject, message, rating]):
#             flash('Please fill all fields', 'error')
#             return redirect(url_for('founder_feedback'))
        
#         try:
#             feedback_data = {
#                 'login_id': login_id,
#                 'username': session.get('username'),
#                 'category': category,
#                 'subject': subject,
#                 'message': message,
#                 'rating': int(rating)
#             }
            
#             mysql.insert_one('feedback', feedback_data)
#             flash('Feedback submitted successfully!', 'success')
#             return redirect(url_for('founder_dashboard'))
        
#         except Exception as e:
#             flash(f'Error: {str(e)}', 'error')
#             return redirect(url_for('founder_feedback'))
    
#     return render_template('founder/feedback.html')

# # ============================================
# # VALIDATOR ROUTES
# # ============================================

# @app.route('/validator')
# @login_required
# def validator_dashboard():
#     """Validator dashboard"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator:
#         flash('Validator profile not found', 'error')
#         return redirect(url_for('login'))
    
#     if validator.get('status') != 'Approved':
#         return render_template('validator/pending.html')
    
#     expertise = validator.get('expertise')
    
#     ideas_query = """
#         SELECT id, idea_title, full_name, status, created_at, field
#         FROM idea 
#         WHERE field = %s 
#         ORDER BY created_at DESC
#     """
#     all_ideas = mysql.execute_query(ideas_query, (expertise,), fetch=True) or []
    
#     active_count = len([i for i in all_ideas if i['status'] == 'Pending'])
#     completed_count = len([i for i in all_ideas if i['status'] in ['Approved', 'Rejected']])
    
#     stats = {
#         'active': active_count,
#         'completed': completed_count,
#         'expertise': expertise
#     }
    
#     return render_template('validator/dashboard.html', stats=stats, ideas=all_ideas[:5])

# @app.route('/validator/active-ideas')
# @login_required
# def validator_active_ideas():
#     """View all active ideas"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator or validator.get('status') != 'Approved':
#         flash('Access denied', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     expertise = validator.get('expertise')
    
#     query = """
#         SELECT i.*, s.max_score
#         FROM idea i
#         LEFT JOIN settings s ON s.setting_key = 'platform'
#         WHERE i.field = %s AND i.status = 'Pending'
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     max_score = settings.get('max_score', 5) if settings else 5
    
#     return render_template('validator/active_ideas.html', ideas=ideas, max_score=max_score)

# @app.route('/validator/past-ideas')
# @login_required
# def validator_past_ideas():
#     """View all reviewed ideas"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator:
#         flash('Validator profile not found', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     expertise = validator.get('expertise')
    
#     query = """
#         SELECT i.id, i.idea_title, i.full_name, i.status, i.created_at,
#                ar.total_score, ar.max_score
#         FROM idea i
#         LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
#         WHERE i.field = %s AND i.status IN ('Approved', 'Rejected')
#         ORDER BY i.created_at DESC
#     """
#     ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
#     return render_template('validator/past_ideas.html', ideas=ideas)

# @app.route('/validator/review/<int:idea_id>', methods=['GET', 'POST'])
# @login_required
# def validator_review_idea(idea_id):
#     """Review and score an idea"""
#     login_id = session.get('login_id')
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     if not validator or validator.get('status') != 'Approved':
#         flash('Access denied', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     # Get idea
#     idea = mysql.find_one('idea', {'id': idea_id})
#     if not idea:
#         flash('Idea not found', 'error')
#         return redirect(url_for('validator_active_ideas'))
    
#     # Check if already reviewed
#     if idea.get('status') != 'Pending':
#         flash('This idea has already been reviewed', 'warning')
#         return redirect(url_for('validator_past_ideas'))
    
#     if request.method == 'POST':
#         action = request.form.get('action')
        
#         if action == 'approve':
#             # Get scores
#             scores = {
#                 'innovation': int(request.form.get('innovation', 0)),
#                 'feasibility': int(request.form.get('feasibility', 0)),
#                 'market': int(request.form.get('market', 0)),
#                 'scalability': int(request.form.get('scalability', 0)),
#                 'business_model': int(request.form.get('business_model', 0))
#             }
            
#             total_score = sum(scores.values())
#             settings = mysql.find_one('settings', {'setting_key': 'platform'})
#             max_score = (settings.get('max_score', 5) if settings else 5) * 5  # 5 criteria
            
#             # Handle file upload
#             review_file = request.files.get('reviewFile')
#             review_filename = None
            
#             if review_file and review_file.filename:
#                 review_filename = secure_filename(f"review_{idea_id}_{review_file.filename}")
#                 review_file.save(os.path.join(app.config['UPLOAD_FOLDER'], review_filename))
            
#             # ✅ FIXED: Use correct column names
#             review_data = {
#                 'idea_id': idea_id,
#                 'founder_login_id': idea['user_id'],
#                 'validator_login_id': login_id,
#                 'scores': str(scores),
#                 'total_score': total_score,
#                 'max_score': max_score,
#                 'review_file': review_filename,
#                 'status': 'Approved'
#             }
#             mysql.insert_one('approved_reviews', review_data)
            
#             # Update idea status
#             mysql.update_one('idea', {'id': idea_id}, {
#                 'status': 'Approved',
#                 'reviewed_by': login_id,
#                 'completed': True
#             })
            
#             flash('Idea approved successfully!', 'success')
#             return redirect(url_for('validator_past_ideas'))
        
#         elif action == 'reject':
#             reason = request.form.get('reason', 'No reason provided')
            
#             # ✅ FIXED: Use correct column names
#             reject_data = {
#                 'idea_id': idea_id,
#                 'founder_login_id': idea.get('user_id'),
#                 'validator_login_id': login_id,
#                 'reason': reason,
#                 'review_file': None,
#                 'total_score': 0,
#                 'status': 'Rejected'
#             }
#             mysql.insert_one('rejected_reviews', reject_data)
            
#             # Update idea status
#             mysql.update_one('idea', {'id': idea_id}, {
#                 'status': 'Rejected',
#                 'reviewed_by': login_id,
#                 'completed': True
#             })
            
#             flash('Idea rejected', 'success')
#             return redirect(url_for('validator_past_ideas'))
    
#     # GET request - show review form
#     settings = mysql.find_one('settings', {'setting_key': 'platform'})
#     max_score = settings.get('max_score', 5) if settings else 5
    
#     return render_template('validator/review_idea.html', idea=idea, max_score=max_score)

# @app.route('/validator/profile', methods=['GET', 'POST'])
# @login_required
# def validator_profile():
#     """Validator profile management"""
#     login_id = session.get('login_id')
    
#     if request.method == 'POST':
#         name = request.form.get('name')
#         email = request.form.get('email')
#         username = request.form.get('username')
#         password = request.form.get('password')
        
#         try:
#             validator_updates = {
#                 'name': name,
#                 'email': email
#             }
#             mysql.update_one('validator', {'login_id': login_id}, validator_updates)
            
#             login_updates = {'username': username}
#             if password:
#                 login_updates['password'] = password
            
#             mysql.update_one('login', {'id': login_id}, login_updates)
            
#             flash('Profile updated successfully!', 'success')
#         except Exception as e:
#             flash(f'Error updating profile: {str(e)}', 'error')
        
#         return redirect(url_for('validator_profile'))
    
#     validator = mysql.find_one('validator', {'login_id': login_id})
#     login_info = mysql.find_one('login', {'id': login_id})
    
#     if not validator or not login_info:
#         flash('Profile not found', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     profile_data = {
#         'name': validator.get('name'),
#         'email': validator.get('email'),
#         'username': login_info.get('username'),
#         'expertise': validator.get('expertise'),
#         'experience': validator.get('experience'),
#         'status': validator.get('status')
#     }
    
#     return render_template('validator/profile.html', profile=profile_data)

# # ============================================
# # ERROR HANDLERS
# # ============================================

# @app.errorhandler(404)
# def page_not_found(e):
#     return render_template('404.html'), 404

# @app.errorhandler(500)
# def internal_error(e):
#     return render_template('500.html'), 500

# # ============================================
# # RUN APP
# # ============================================

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from config import MySQL, get_id
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import smtplib
from email.message import EmailMessage
import json

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or "your-secret-key-change-in-production"

# Email Configuration
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USER = "smtp.maileruse@gmail.com"
EMAIL_PASSWORD = "qobi koya tasp yvxz"

# Upload Configuration
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize MySQL
mysql = MySQL()

# ============================================
# HELPER FUNCTIONS
# ============================================

def login_required(f):
    """Decorator to protect routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'login_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator for admin-only routes"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'login_id' not in session or session.get('usertype') != 'admin':
            flash('Access denied', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================
# EMAIL HELPER FUNCTIONS
# ============================================

def send_email(to_email, subject, body):
    """Send email using SMTP"""
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = EMAIL_USER
        msg['To'] = to_email
        msg.set_content(body)
        
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Email error: {e}")
        return False

def send_validator_approval_email(validator_email, validator_name, username, password):
    """Send approval email to validator"""
    subject = "Validator Account Approved - Startup Idea Validator"
    body = f"""
Hello {validator_name},

Congratulations! Your validator account has been approved.

Login Credentials:
-------------------
Username: {username}
Password: {password}
Portal: http://localhost:5000/login

You can now start reviewing startup ideas in your expertise area.

Best regards,
Startup Idea Validator Team
"""
    return send_email(validator_email, subject, body)

# ============================================
# PUBLIC ROUTES
# ============================================

@app.route('/')
def home():
    """Landing page"""
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please enter both username and password', 'error')
            return render_template('login.html')
        
        # Check credentials
        user = mysql.find_one('login', {'username': username})
        
        if user and user['password'] == password:
            # Set session
            session['login_id'] = user['id']
            session['username'] = user['username']
            session['usertype'] = user['usertype']
            
            flash(f'Welcome back, {username}!', 'success')
            
            # Redirect based on user type
            if user['usertype'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['usertype'] == 'validator':
                return redirect(url_for('validator_dashboard'))
            else:
                return redirect(url_for('founder_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page for Founders"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        contact = request.form.get('contact')
        address = request.form.get('address')
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not all([name, email, username, password]):
            flash('Please fill all required fields', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')
        
        existing = mysql.find_one('login', {'username': username})
        if existing:
            flash('Username already exists', 'error')
            return render_template('signup.html')
        
        existing_email = mysql.find_one('users', {'email': email})
        if existing_email:
            flash('Email already registered', 'error')
            return render_template('signup.html')
        
        try:
            login_data = {
                'username': username,
                'password': password,
                'usertype': 'user'
            }
            login_id = mysql.insert_one('login', login_data)
            
            user_data = {
                'login_id': login_id,
                'name': name,
                'email': email,
                'contact': contact,
                'address': address
            }
            mysql.insert_one('users', user_data)
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'error')
            return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('home'))

# ============================================
# API ROUTES (NEW)
# ============================================

@app.route('/api/settings/scoring', methods=['GET'])
@login_required
def get_scoring_settings():
    """Public endpoint for scoring settings (used by validators)"""
    settings = mysql.find_one('settings', {'setting_key': 'platform'})
    
    if settings:
        return jsonify({
            'maxScore': settings.get('max_score', 5),
            'scaleType': settings.get('scale_type', 'points')
        })
    
    # Default fallback
    return jsonify({'maxScore': 5, 'scaleType': 'points'})

@app.route('/api/expertise', methods=['GET'])
def get_expertise_list():
    """Get all expertise fields (for dropdown in create idea form)"""
    expertise = mysql.find_all('expertise')
    return jsonify([e['name'] for e in expertise])

@app.route('/api/ideas/<int:idea_id>/details', methods=['GET'])
@login_required
def get_idea_review_details(idea_id):
    """Get review details for approved idea (for modal in My Ideas)"""
    idea = mysql.find_one('idea', {'id': idea_id})
    if not idea:
        return jsonify({'error': 'Idea not found'}), 404
    
    if idea.get('status') != 'Approved':
        return jsonify({'error': 'Idea not approved yet'}), 404
    
    review = mysql.find_one('approved_reviews', {'idea_id': idea_id})
    
    if review:
        return jsonify({
            'idea_title': idea['idea_title'],
            'scores': eval(review.get('scores', '{}')),  # Convert string to dict
            'totalScore': review.get('total_score'),
            'maxScore': review.get('max_score'),
            'reviewFile': review.get('review_file')
        })
    
    return jsonify({'error': 'Review not found'}), 404

# ============================================
# ADMIN ROUTES
# ============================================

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    stats = {
        'total_ideas': mysql.count('idea'),
        'pending_ideas': mysql.count('idea', {'status': 'Pending'}),
        'total_validators': mysql.count('validator'),
        'total_users': mysql.count('users')
    }
    
    recent_query = """
        SELECT i.id, i.full_name, i.idea_title, i.status, i.created_at 
        FROM idea i 
        ORDER BY i.created_at DESC 
        LIMIT 5
    """
    recent_ideas = mysql.execute_query(recent_query, fetch=True) or []
    
    return render_template('admin/dashboard.html', stats=stats, recent_ideas=recent_ideas)

@app.route('/admin/validators', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_validators():
    """Manage validators with email approval"""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            # Add new validator
            try:
                name = request.form.get('name')
                email = request.form.get('email')
                contact = request.form.get('contact')
                address = request.form.get('address')
                username = request.form.get('username')
                password = request.form.get('password')
                expertise = request.form.get('expertise')
                experience = request.form.get('experience')
                
                # Check username
                existing = mysql.find_one('login', {'username': username})
                if existing:
                    flash('Username already exists', 'error')
                    return redirect(url_for('admin_validators'))
                
                # Insert login
                login_data = {
                    'username': username,
                    'password': password,
                    'usertype': 'validator'
                }
                login_id = mysql.insert_one('login', login_data)
                
                # Insert validator
                validator_data = {
                    'login_id': login_id,
                    'name': name,
                    'email': email,
                    'contact': contact,
                    'address': address,
                    'expertise': expertise,
                    'experience': experience,
                    'status': 'Pending'
                }
                mysql.insert_one('validator', validator_data)
                
                flash('Validator added successfully! Status: Pending approval.', 'success')
            except Exception as e:
                flash(f'Error adding validator: {str(e)}', 'error')
        
        elif action == 'approve':
            # Approve validator and send email
            validator_id = request.form.get('validator_id')
            
            try:
                # Get validator details
                validator = mysql.find_one('validator', {'id': int(validator_id)})
                if validator:
                    # Get login credentials
                    login = mysql.find_one('login', {'id': validator['login_id']})
                    
                    # Update status
                    mysql.update_one('validator', {'id': int(validator_id)}, {'status': 'Approved'})
                    
                    # Send email
                    email_sent = send_validator_approval_email(
                        validator['email'],
                        validator['name'],
                        login['username'],
                        login['password']
                    )
                    
                    if email_sent:
                        flash(f'Validator approved! Email sent to {validator["email"]}', 'success')
                    else:
                        flash('Validator approved but email failed to send', 'warning')
                else:
                    flash('Validator not found', 'error')
            except Exception as e:
                flash(f'Error approving validator: {str(e)}', 'error')
        
        return redirect(url_for('admin_validators'))
    
    # GET request
    validators = mysql.find_all('validator')
    expertise_list = mysql.find_all('expertise')
    return render_template('admin/validators.html', validators=validators, expertise_list=expertise_list)

@app.route('/admin/ideas')
@login_required
@admin_required
def admin_ideas():
    """View all ideas"""
    ideas = mysql.find_all('idea')
    return render_template('admin/ideas.html', ideas=ideas)

@app.route('/admin/ideas/<int:idea_id>/details')
@login_required
@admin_required
def admin_idea_details_view(idea_id):
    """Get idea review details as JSON (Admin View)"""
    try:
        # Get idea
        idea = mysql.find_one('idea', {'id': idea_id})
        if not idea:
            return jsonify({'error': 'Idea not found'}), 404
        
        # Get review if approved
        if idea.get('status') == 'Approved':
            review = mysql.find_one('approved_reviews', {'idea_id': idea_id})
            if review:
                return jsonify({
                    'idea_title': idea['idea_title'],
                    'scores': eval(review.get('scores', '{}')),  # Convert string to dict
                    'total_score': review.get('total_score'),
                    'max_score': review.get('max_score'),
                    'review_file': review.get('review_file')
                })
        
        return jsonify({'error': 'No review found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/analytics')
@login_required
@admin_required
def admin_analytics():
    """Analytics page"""
    total_users = mysql.count('users')
    total_validators = mysql.count('validator')
    approved_validators = mysql.count('validator', {'status': 'Approved'})
    total_ideas = mysql.count('idea')
    approved_ideas = mysql.count('idea', {'status': 'Approved'})
    
    return render_template('admin/analytics.html', 
                          total_users=total_users, 
                          total_validators=total_validators,
                          approved_validators=approved_validators,
                          total_ideas=total_ideas,
                          approved_ideas=approved_ideas)

@app.route('/admin/profile')
@login_required
@admin_required
def admin_profile():
    """Admin profile"""
    return render_template('admin/profile.html')

@app.route('/admin/feedback')
@login_required
@admin_required
def admin_feedback():
    """View feedback"""
    feedback_list = mysql.find_all('feedback')
    return render_template('admin/feedback.html', feedback_list=feedback_list)

@app.route('/admin/founders', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_manage_founders():
    """Manage founders/users and expertise"""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add_expertise':
            # Add new expertise
            expertise_name = request.form.get('expertise_name')
            if expertise_name:
                try:
                    # Check if exists
                    existing = mysql.find_one('expertise', {'name': expertise_name})
                    if existing:
                        flash('Expertise already exists', 'warning')
                    else:
                        mysql.insert_one('expertise', {'name': expertise_name})
                        flash(f'Expertise "{expertise_name}" added successfully!', 'success')
                except Exception as e:
                    flash(f'Error: {str(e)}', 'error')
        
        return redirect(url_for('admin_manage_founders'))
    
    # GET request
    users = mysql.find_all('users')
    expertise_list = mysql.find_all('expertise')
    total_users = mysql.count('users')
    
    return render_template('admin/manage_founders.html', 
                          users=users, 
                          expertise_list=expertise_list,
                          total_users=total_users)

@app.route('/admin/settings', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_settings():
    """Settings page - scoring configuration"""
    if request.method == 'POST':
        max_score = request.form.get('max_score')
        scale_type = request.form.get('scale_type', 'points')
        
        try:
            max_score = int(max_score)
            if max_score < 5 or max_score > 100:
                flash('Max score must be between 5 and 100', 'error')
                return redirect(url_for('admin_settings'))
            
            # Check if settings exist
            settings = mysql.find_one('settings', {'setting_key': 'platform'})
            
            if settings:
                # Update
                mysql.update_one('settings', {'setting_key': 'platform'}, {
                    'max_score': max_score,
                    'scale_type': scale_type
                })
            else:
                # Insert
                mysql.insert_one('settings', {
                    'setting_key': 'platform',
                    'max_score': max_score,
                    'scale_type': scale_type
                })
            
            flash('Settings updated successfully!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
        
        return redirect(url_for('admin_settings'))
    
    # GET request
    settings = mysql.find_one('settings', {'setting_key': 'platform'})
    if not settings:
        settings = {'max_score': 5, 'scale_type': 'points'}
    
    return render_template('admin/settings.html', settings=settings)

@app.route('/admin/account', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_account():
    """Account settings"""
    login_id = session.get('login_id')
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            # Update profile (if admin profile exists in users table)
            name = request.form.get('name')
            email = request.form.get('email')
            
            try:
                # For admin, we can create or update in users table
                admin_user = mysql.find_one('users', {'login_id': login_id})
                if admin_user:
                    mysql.update_one('users', {'login_id': login_id}, {
                        'name': name,
                        'email': email
                    })
                else:
                    mysql.insert_one('users', {
                        'login_id': login_id,
                        'name': name,
                        'email': email,
                        'contact': '',
                        'address': ''
                    })
                
                flash('Profile updated successfully!', 'success')
            except Exception as e:
                flash(f'Error: {str(e)}', 'error')
        
        elif action == 'update_password':
            # Update password
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            try:
                # Verify current password
                login = mysql.find_one('login', {'id': login_id})
                if login['password'] != current_password:
                    flash('Current password is incorrect', 'error')
                elif new_password != confirm_password:
                    flash('New passwords do not match', 'error')
                elif len(new_password) < 6:
                    flash('Password must be at least 6 characters', 'error')
                else:
                    mysql.update_one('login', {'id': login_id}, {'password': new_password})
                    flash('Password updated successfully!', 'success')
            except Exception as e:
                flash(f'Error: {str(e)}', 'error')
        
        return redirect(url_for('admin_account'))
    
    # GET request
    login_info = mysql.find_one('login', {'id': login_id})
    admin_user = mysql.find_one('users', {'login_id': login_id})
    
    if not admin_user:
        admin_user = {'name': 'System Admin', 'email': 'admin@validator.com'}
    
    return render_template('admin/account.html', 
                          login=login_info, 
                          user=admin_user)

# ============================================
# FOUNDER ROUTES  
# ============================================

@app.route('/founder')
@login_required
def founder_dashboard():
    """Founder dashboard"""
    login_id = session.get('login_id')
    
    stats = {
        'total': mysql.count('idea', {'user_id': login_id}),
        'validated': mysql.count('idea', {'user_id': login_id, 'status': 'Approved'}),
        'pending': mysql.count('idea', {'user_id': login_id, 'status': 'Pending'})
    }
    
    recent_query = """
        SELECT id, idea_title, status, created_at, field
        FROM idea 
        WHERE user_id = %s 
        ORDER BY created_at DESC 
        LIMIT 3
    """
    recent_ideas = mysql.execute_query(recent_query, (login_id,), fetch=True) or []
    
    return render_template('founder/dashboard.html', stats=stats, recent_ideas=recent_ideas)

@app.route('/founder/my-ideas')
@login_required
def founder_my_ideas():
    """View all my ideas with scores"""
    login_id = session.get('login_id')
    
    # Join with approved_reviews and rejected_reviews to get full review details
    query = """
        SELECT i.*, 
               ar.total_score, 
               ar.max_score,
               ar.review_file,
               ar.scores as score_breakdown,
               rr.reason as reject_reason
        FROM idea i
        LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
        LEFT JOIN rejected_reviews rr ON i.id = rr.idea_id
        WHERE i.user_id = %s
        ORDER BY i.created_at DESC
    """
    ideas = mysql.execute_query(query, (login_id,), fetch=True) or []
    
    # Decode bytes objects from DB (MySQL returns JSON/BLOB as bytes)
    for idea in ideas:
        for key in idea:
            if isinstance(idea[key], bytes):
                try:
                    idea[key] = idea[key].decode('utf-8')
                except:
                    idea[key] = str(idea[key])
    
    return render_template('founder/my_ideas.html', ideas=ideas)

@app.route('/founder/create-idea', methods=['GET', 'POST'])
@login_required
def founder_create_idea():
    """Create new idea"""
    if request.method == 'POST':
        login_id = session.get('login_id')
        
        full_name = request.form.get('fullName')
        idea_title = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        age = request.form.get('age')
        education = request.form.get('education')
        field = request.form.get('field')
        message = request.form.get('message')
        address = request.form.get('address')
        
        if not all([full_name, idea_title, email, phone, field, message]):
            flash('Please fill all required fields', 'error')
            return redirect(url_for('founder_create_idea'))
        
        # Handle file uploads
        idea_file = request.files.get('ideaFile')
        document_file = request.files.get('documentFile')
        
        idea_filename = None
        document_filename = None
        
        if idea_file and idea_file.filename:
            idea_filename = secure_filename(idea_file.filename)
            idea_file.save(os.path.join(app.config['UPLOAD_FOLDER'], idea_filename))
        
        if document_file and document_file.filename:
            document_filename = secure_filename(document_file.filename)
            document_file.save(os.path.join(app.config['UPLOAD_FOLDER'], document_filename))
        
        try:
            idea_data = {
                'user_id': login_id,
                'full_name': full_name,
                'idea_title': idea_title,
                'email': email,
                'phone': phone,
                'age': age,
                'education': education,
                'field': field,
                'message': message,
                'address': address,
                'idea_file': idea_filename,
                'document_file': document_filename,
                'status': 'Pending'
            }
            
            mysql.insert_one('idea', idea_data)
            flash('Idea submitted successfully!', 'success')
            return redirect(url_for('founder_my_ideas'))
        
        except Exception as e:
            flash(f'Error submitting idea: {str(e)}', 'error')
            return redirect(url_for('founder_create_idea'))
    
    expertise_list = mysql.find_all('expertise')
    return render_template('founder/create_idea.html', expertise_list=expertise_list)

@app.route('/founder/profile', methods=['GET', 'POST'])
@login_required
def founder_profile():
    """Founder profile management"""
    login_id = session.get('login_id')
    
    if request.method == 'POST':
        full_name = request.form.get('fullName')
        email = request.form.get('email')
        phone = request.form.get('phone')
        username = request.form.get('username')
        
        try:
            user_updates = {
                'name': full_name,
                'email': email,
                'contact': phone
            }
            mysql.update_one('users', {'login_id': login_id}, user_updates)
            
            login_updates = {'username': username}
            mysql.update_one('login', {'id': login_id}, login_updates)
            
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            flash(f'Error updating profile: {str(e)}', 'error')
        
        return redirect(url_for('founder_profile'))
    
    user = mysql.find_one('users', {'login_id': login_id})
    login_info = mysql.find_one('login', {'id': login_id})
    
    if not user or not login_info:
        flash('User not found', 'error')
        return redirect(url_for('founder_dashboard'))
    
    profile_data = {
        'fullName': user.get('name'),
        'email': user.get('email'),
        'phone': user.get('contact'),
        'username': login_info.get('username'),
        'role': login_info.get('usertype')
    }
    
    return render_template('founder/profile.html', profile=profile_data)

@app.route('/founder/feedback', methods=['GET', 'POST'])
@login_required
def founder_feedback():
    """Submit feedback"""
    if request.method == 'POST':
        login_id = session.get('login_id')
        
        category = request.form.get('category')
        subject = request.form.get('subject')
        message = request.form.get('message')
        rating = request.form.get('rating')
        
        if not all([category, subject, message, rating]):
            flash('Please fill all fields', 'error')
            return redirect(url_for('founder_feedback'))
        
        try:
            feedback_data = {
                'login_id': login_id,
                'username': session.get('username'),
                'category': category,
                'subject': subject,
                'message': message,
                'rating': int(rating)
            }
            
            mysql.insert_one('feedback', feedback_data)
            flash('Feedback submitted successfully!', 'success')
            return redirect(url_for('founder_dashboard'))
        
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
            return redirect(url_for('founder_feedback'))
    
    return render_template('founder/feedback.html')

# ============================================
# VALIDATOR ROUTES
# ============================================

@app.route('/validator')
@login_required
def validator_dashboard():
    """Validator dashboard"""
    login_id = session.get('login_id')
    
    validator = mysql.find_one('validator', {'login_id': login_id})
    if not validator:
        flash('Validator profile not found', 'error')
        return redirect(url_for('login'))
    
    if validator.get('status') != 'Approved':
        return render_template('validator/pending.html')
    
    expertise = validator.get('expertise')
    
    ideas_query = """
        SELECT id, idea_title, full_name, status, created_at, field
        FROM idea 
        WHERE field = %s 
        ORDER BY created_at DESC
    """
    all_ideas = mysql.execute_query(ideas_query, (expertise,), fetch=True) or []
    
    active_count = len([i for i in all_ideas if i['status'] == 'Pending'])
    completed_count = len([i for i in all_ideas if i['status'] in ['Approved', 'Rejected']])
    
    stats = {
        'active': active_count,
        'completed': completed_count,
        'expertise': expertise
    }
    
    return render_template('validator/dashboard.html', stats=stats, ideas=all_ideas[:5])

@app.route('/validator/active-ideas')
@login_required
def validator_active_ideas():
    """View all active ideas"""
    login_id = session.get('login_id')
    
    validator = mysql.find_one('validator', {'login_id': login_id})
    if not validator or validator.get('status') != 'Approved':
        flash('Access denied', 'error')
        return redirect(url_for('validator_dashboard'))
    
    expertise = validator.get('expertise')
    
    query = """
        SELECT i.*, s.max_score
        FROM idea i
        LEFT JOIN settings s ON s.setting_key = 'platform'
        WHERE i.field = %s AND i.status = 'Pending'
        ORDER BY i.created_at DESC
    """
    ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
    settings = mysql.find_one('settings', {'setting_key': 'platform'})
    max_score = settings.get('max_score', 5) if settings else 5
    
    return render_template('validator/active_ideas.html', ideas=ideas, max_score=max_score)

@app.route('/validator/past-ideas')
@login_required
def validator_past_ideas():
    """View all reviewed ideas"""
    login_id = session.get('login_id')
    
    validator = mysql.find_one('validator', {'login_id': login_id})
    if not validator:
        flash('Validator profile not found', 'error')
        return redirect(url_for('validator_dashboard'))
    
    expertise = validator.get('expertise')
    
    query = """
        SELECT i.*, 
               ar.total_score, ar.max_score, ar.scores as score_breakdown,
               ar.review_file,
               rr.reason as reject_reason
        FROM idea i
        LEFT JOIN approved_reviews ar ON i.id = ar.idea_id
        LEFT JOIN rejected_reviews rr ON i.id = rr.idea_id
        WHERE i.field = %s AND i.status IN ('Approved', 'Rejected')
        ORDER BY i.created_at DESC
    """
    ideas = mysql.execute_query(query, (expertise,), fetch=True) or []
    
    # Decode bytes objects from DB (MySQL returns JSON/BLOB as bytes)
    for idea in ideas:
        for key in idea:
            if isinstance(idea[key], bytes):
                try:
                    idea[key] = idea[key].decode('utf-8')
                except:
                    idea[key] = str(idea[key])
    
    return render_template('validator/past_ideas.html', ideas=ideas)

@app.route('/validator/review/<int:idea_id>', methods=['GET', 'POST'])
@login_required
def validator_review_idea(idea_id):
    """Review and score an idea"""
    login_id = session.get('login_id')
    
    validator = mysql.find_one('validator', {'login_id': login_id})
    if not validator or validator.get('status') != 'Approved':
        flash('Access denied', 'error')
        return redirect(url_for('validator_dashboard'))
    
    # Get idea
    idea = mysql.find_one('idea', {'id': idea_id})
    if not idea:
        flash('Idea not found', 'error')
        return redirect(url_for('validator_active_ideas'))
    
    # Check if already reviewed
    if idea.get('status') != 'Pending':
        flash('This idea has already been reviewed', 'warning')
        return redirect(url_for('validator_past_ideas'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        # Get Founder Email
        founder_email = idea.get('email')
        idea_title = idea.get('idea_title')
        validator_name = validator.get('name')
        
        if action == 'approve':
            # Get scores
            scores = {
                'innovation': int(request.form.get('innovation', 0)),
                'feasibility': int(request.form.get('feasibility', 0)),
                'market': int(request.form.get('market', 0)),
                'scalability': int(request.form.get('scalability', 0)),
                'business_model': int(request.form.get('business_model', 0))
            }
            
            total_score = sum(scores.values())
            settings = mysql.find_one('settings', {'setting_key': 'platform'})
            max_score = (settings.get('max_score', 5) if settings else 5) * 5  # 5 criteria
            
            # Handle file upload
            review_file = request.files.get('reviewFile')
            review_filename = None
            
            if review_file and review_file.filename:
                review_filename = secure_filename(f"review_{idea_id}_{review_file.filename}")
                review_file.save(os.path.join(app.config['UPLOAD_FOLDER'], review_filename))
            
            # ✅ DATABASE FIX: Use json.dumps() instead of str()
            # This fixes the IntegrityError (Invalid JSON format)
            review_data = {
                'idea_id': idea_id,
                'founder_login_id': idea['user_id'],
                'validator_login_id': login_id,
                'scores': json.dumps(scores),  # <--- CHANGED FROM str() TO json.dumps()
                'total_score': total_score,
                'max_score': max_score,
                'review_file': review_filename,
                'status': 'Approved'
            }
            mysql.insert_one('approved_reviews', review_data)
            
            # Update idea status
            mysql.update_one('idea', {'id': idea_id}, {
                'status': 'Approved',
                'reviewed_by': login_id,
                'completed': True
            })

            # ✅ SEND APPROVAL EMAIL
            if founder_email:
                subject = f"Congratulations! Your Idea '{idea_title}' has been Validated"
                body = f"""
Hello,

Great news! Your startup idea "{idea_title}" has been reviewed and VALIDATED by our expert, {validator_name}.

Score Summary:
---------------------------
Total Score: {total_score} / {max_score}

Please login to your dashboard to view the detailed breakdown and download the feedback report.

Login here: http://localhost:5000/login

Best regards,
Startup Validator Team
                """
                send_email(founder_email, subject, body)
            
            flash('Idea approved successfully and email sent!', 'success')
            return redirect(url_for('validator_past_ideas'))
        
        elif action == 'reject':
            reason = request.form.get('reason', 'No reason provided')
            
            # ✅ FIXED: Use correct column names
            reject_data = {
                'idea_id': idea_id,
                'founder_login_id': idea.get('user_id'),
                'validator_login_id': login_id,
                'reason': reason,
                'review_file': None,
                'total_score': 0,
                'status': 'Rejected'
            }
            mysql.insert_one('rejected_reviews', reject_data)
            
            # Update idea status
            mysql.update_one('idea', {'id': idea_id}, {
                'status': 'Rejected',
                'reviewed_by': login_id,
                'completed': True
            })
            
            # ✅ SEND REJECTION EMAIL
            if founder_email:
                subject = f"Update on your Idea '{idea_title}'"
                body = f"""
Hello,

Your startup idea "{idea_title}" has been reviewed by our expert, {validator_name}.

Unfortunately, it was not approved at this stage.

Feedback/Reason:
---------------------------
{reason}

Don't be discouraged! You can refine your idea based on this feedback and submit a new proposal.

Best regards,
Startup Validator Team
                """
                send_email(founder_email, subject, body)
            
            flash('Idea rejected and email sent', 'success')
            return redirect(url_for('validator_past_ideas'))
    
    # GET request - show review form
    settings = mysql.find_one('settings', {'setting_key': 'platform'})
    max_score = settings.get('max_score', 5) if settings else 5
    
    return render_template('validator/review_idea.html', idea=idea, max_score=max_score)

@app.route('/validator/profile', methods=['GET', 'POST'])
@login_required
def validator_profile():
    """Validator profile management"""
    login_id = session.get('login_id')
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            validator_updates = {
                'name': name,
                'email': email
            }
            mysql.update_one('validator', {'login_id': login_id}, validator_updates)
            
            login_updates = {'username': username}
            if password:
                login_updates['password'] = password
            
            mysql.update_one('login', {'id': login_id}, login_updates)
            
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            flash(f'Error updating profile: {str(e)}', 'error')
        
        return redirect(url_for('validator_profile'))
    
    validator = mysql.find_one('validator', {'login_id': login_id})
    login_info = mysql.find_one('login', {'id': login_id})
    
    if not validator or not login_info:
        flash('Profile not found', 'error')
        return redirect(url_for('validator_dashboard'))
    
    profile_data = {
        'name': validator.get('name'),
        'email': validator.get('email'),
        'username': login_info.get('username'),
        'expertise': validator.get('expertise'),
        'experience': validator.get('experience'),
        'status': validator.get('status')
    }
    
    return render_template('validator/profile.html', profile=profile_data)

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template('500.html'), 500

# ============================================
# RUN APP
# ============================================


# @app.route('/validator/view-idea/<int:idea_id>')
# @login_required
# def validator_view_idea_details(idea_id):
#     """Page to view full idea details and PDF before reviewing"""
#     idea = mysql.find_one('idea', {'id': idea_id})
#     if not idea:
#         flash('Idea not found', 'error')
#         return redirect(url_for('validator_dashboard'))
    
#     return render_template('validator/view_idea_details.html', idea=idea)



@app.route('/validator/view-idea/<int:idea_id>')
@login_required
def validator_view_idea_details(idea_id):
    """Specific page for validators to see the full proposal and PDF"""
    login_id = session.get('login_id')
    
    # 1. Check if validator is approved
    validator = mysql.find_one('validator', {'login_id': login_id})
    if not validator or validator.get('status') != 'Approved':
        flash('Access denied or account pending approval', 'error')
        return redirect(url_for('validator_dashboard'))
    
    # 2. Get the specific idea
    idea = mysql.find_one('idea', {'id': idea_id})
    if not idea:
        flash('Idea record not found', 'error')
        return redirect(url_for('validator_active_ideas'))
    
    # 3. Security: Ensure the validator only sees ideas in their field
    if idea['field'] != validator['expertise']:
        flash('This idea is outside your area of expertise', 'warning')
        return redirect(url_for('validator_dashboard'))

    return render_template('validator/view_idea_details.html', idea=idea)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)