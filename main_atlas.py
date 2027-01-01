from flask import Flask,redirect,render_template,request,url_for,flash,session
from database_atlas import check_user_email,insert_user,get_payments_by_userid,check_user_membership,insert_payment,insert_membership,check_member,insert_member,get_member_by_userid,update_member,get_users,insert_trainer,check_trainer,get_trainers,assign_trainer,check_member_trainer,check_assigned_members,get_trainer_info,get_trainer_clients,get_trainer_by_userid,create_program,get_member_program,update_program,insert_attendance,get_member_current_progress,insert_progress,get_member_progress_overtime
from flask_bcrypt import Bcrypt
atlas=Flask(__name__)
bcrypt = Bcrypt(atlas)
atlas.secret_key = "ulijkadhvkyuQHD89Q2EUWO0QIERW7UE8YQ92398URFH"

@atlas.route("/")
def home():
    return render_template('home.html')



@atlas.route("/register",methods=['GET','POST'])
def register():
   if request.method == 'POST':
    first_name = request.form['first_name']
    last_name = request.form['last_name']
    email = request.form['email_address']
    password = request.form['password']
    phone_number = request.form['phone_number']

    existing_user=check_user_email(email)
    if not existing_user:
       hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
       new_user = (first_name,last_name,email,hashed_password,phone_number)
       insert_user(new_user)
       flash('User account registered successfully','success')
       return redirect(url_for('login'))

    else:
       flash('User already exists login instead','danger')
  
   return render_template('register.html')

@atlas.route("/login",methods=['POST','GET'])
def login():
   if request.method=='POST':
      email=request.form['email_address']
      password=request.form['password']

      user_exist=check_user_email(email)
      if user_exist:
         if bcrypt.check_password_hash(user_exist[4],password):
            session['email']=email
            session['user_id']=user_exist[0]
            session['first_name'] = user_exist[1]
            flash(f'Login successful,welcome {user_exist[1]} ','success')
            return redirect(url_for('dashboard'))
         else:
            flash('Incorrect details','danger')       
      else:
        flash('User not registered','warning')
   return render_template('login.html')

@atlas.route("/logout")
def logout():
   first_name = session['first_name']
   session.pop('user_id',None)
   flash(f'{first_name} successfully logged out','success')
   return redirect(url_for('login'))



@atlas.route("/create_membership",methods=['POST','GET'])
def create_membership():
 if request.method == 'POST':
    userid = session['user_id']
    amount = request.form['amount']
    means = request.form['means']
    paymentid = get_payments_by_userid(userid)
    existing_membership = check_user_membership(userid)

    if not existing_membership:
       payment_details=(userid,means,amount)
       new_payment = insert_payment(payment_details)
       membership_details = (new_payment,)
       new_membership=insert_membership(membership_details)
       flash('New membership obtained successfully','success')
       return redirect(url_for('dashboard'))
    else:
       flash('Membership already exists','danger')
       return redirect(url_for('dashboard'))


@atlas.route('/member_profile',methods=['POST','GET'])
def member_profile():
   if request.method == 'POST':
     userid = session['user_id']
     height = request.form['height']
     weight = request.form['weight']
     gender = request.form['gender']
     dob = request.form['date_of_birth']
     goal = request.form['goal']

     

     member_exist = check_member(userid)
     if not member_exist:
        member_details = (userid,height,weight,gender,dob,goal)
        insert_member(member_details)
        flash("Member profile created successfully",'success')
        return redirect(url_for('trainers'))
     else:
        flash("Member already exists",'danger')

   return render_template('member_profile.html',height=height)



@atlas.route('/edit_profile',methods=['POST','GET'])
def edit_profile():
   if request.method == 'POST':
      userid = session['user_id']
      height = request.form['height']
      weight = request.form['weight']
      gender = request.form['gender']
      dob = request.form['date_of_birth']
      goal = request.form['goal']

      member_info = get_member_by_userid(userid)
      details_update = (height,weight,gender,dob,goal,userid)
      update_member(details_update)
      flash('Member profile updated successfully','success')
      
      return redirect(url_for('dashboard'))

@atlas.route('/create_trainers',methods = ['GET','POST'])
def make_trainer():
   if request.method == 'POST':
      user_id = request.form['userid']
      specialization = request.form['specialization']
      bio = request.form['bio']
      experience = request.form['experience']
      print(request.form)

      trainer_check = check_trainer(user_id)
      if not trainer_check:
         trainer_details = (user_id,specialization,bio,experience)
         insert_trainer(trainer_details)
         flash('Trainer added','success')
         return redirect(url_for('trainers'))
      else:
         flash('This user is already a trainer','danger')
         


@atlas.route("/trainers")
def trainers():
   trainers = get_trainers()
   return render_template('trainers.html',trainers=trainers)




@atlas.route('/assign_trainer', methods = ['POST','GET'])
def choose_trainer():
   if request.method == 'POST':
      userid = session['user_id']
      trainerid = request.form['trainerid']
      is_member = check_member(userid) 
     

      if is_member:
         has_trainer= check_member_trainer(is_member[0])
         if not has_trainer[9]: 
            client_count = check_assigned_members(trainerid)
            if len(client_count)<5:
               assignment_details = (trainerid,is_member[0])
               assign_trainer(assignment_details)
               flash('Trainer assigned successfully','success')
               return redirect(url_for('dashboard'))
            else:
               flash('This trainer is fully occupied please pick another','danger')
         else:
            flash('You already have a trainer','danger')
            return redirect(url_for('dashboard'))
      else:
         flash('Sign up for a membership before getting a trainer','danger')



@atlas.route("/dashboard")
def dashboard():
  card_trainers=get_trainers()
  

  user_id = session['user_id']
  trainers=get_trainer_by_userid(user_id)
  if trainers:
   clients=get_trainer_clients(trainers[0])
  else:
   clients=None
  member_info = None
  users=get_users()
  trainer_info=None
  memberid=None
  program=None
  memberid=get_member_by_userid(user_id)
  if memberid!=None:
   member_info = check_member_trainer(memberid[0])
   program = get_member_program(memberid[0])
   current_progress=get_member_current_progress(memberid[0])
   progress_data = get_member_progress_overtime(memberid[0])
   dates = [str(i[2]) for i in progress_data]
   body_fat = [float(i[5]) for i in progress_data]
   weight = [i[8] for i in progress_data]
   if member_info:
      trainerid=member_info[8]
      if trainerid!=None:
         trainer_info = get_trainer_info(trainerid)

  return render_template('dashboard.html',member_info=member_info,
                         users=users,trainer_info=trainer_info,memberid=memberid,
                         clients=clients,program=program,trainer_exist=trainers,
                         card_trainers=card_trainers,current_progress=current_progress
                         ,dates=dates,body_fat=body_fat,weight=weight)

   

@atlas.route("/switch_trainer",methods = ['GET','POST'])
def switch_trainer():
   
   user_id = session['user_id']
   memberid = get_member_by_userid(user_id)
   current_trainer = check_member_trainer(memberid[0])
   current_trainer_id = current_trainer[8]
   if request.method == 'POST':
      new_trainer_id = request.form['new_trainer_id']
      if current_trainer_id!=new_trainer_id:
         new_assignment = (new_trainer_id,memberid[0])
         assign_trainer(new_assignment)
         flash('Trainer updated succesfully','success')
         return redirect(url_for('dashboard'))
      else:
         flash('You are already assigned this trainer')
         return redirect(url_for('dashboard'))

@atlas.route("/create_program_for_client",methods = ['GET','POST'])
def create_program_for_client():
   userid =session['user_id']
   trainer_id = get_trainer_by_userid(userid)
   #client_member = get_trainer_clients(trainer_id)
   #client_member_id = [client[2] for client in client_member]

   if request.method == 'POST':
      program_title = request.form['title']
      program_description = request.form['description']
      member_id = (request.form['member_id'])

      program_details = (trainer_id,member_id,program_title,program_description)
      
      create_program(program_details)
      flash("Program created successfully",'success')
      return redirect(url_for('dashboard'))


   

@atlas.route("/update_program_for_client",methods=['GET','POST'])
def update_client_program():
   if request.method== 'POST':
      memberid=request.form['update_member_id']
      program_title = request.form['update_title']
      program_description = request.form['update_description']
      if get_member_program(memberid):
       update_program(memberid,program_title,program_description)
       flash('Program updated successfully','success')
      else:
         flash('Member does not have a program currently','danger')

   return redirect(url_for('dashboard'))


@atlas.route("/record_attendance",methods=['GET','POST'])
def take_attendance():
 if request.method=='POST':
    memberid = request.form['memberid']
    insert_attendance(memberid)
    flash('Let the workout begin','success')

 return redirect(url_for('dashboard'))
    

@atlas.route("/record_progress",methods=['GET','POST'])
def record_progress():
   userid=session['user_id']
   memberid=get_member_by_userid(userid)
   
   if request.method=='POST':
      chest=request.form['chest']
      arm=request.form['arm']
      body_fat=request.form['body_fat']
      thighs=request.form['thighs']
      waist=request.form['waist']
      weight=request.form['weight']
   insert_progress(memberid[0],chest,arm,body_fat,thighs,waist,weight)
   flash('Progress recorded successfully','success')
   return redirect(url_for('dashboard'))

atlas.run(debug=True)