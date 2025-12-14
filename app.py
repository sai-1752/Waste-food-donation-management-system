from flask import Flask, render_template,request,jsonify,redirect,url_for, session, abort
import os
import random
import utils
from datetime import datetime
import numpy as np
import pandas as pd
import joblib
from utils import *
from dotenv import load_dotenv, set_key
import cv2
from tensorflow.keras.models import load_model

load_dotenv()

keras_model_path = 'models/model_file.h5'
keras_model = load_model(keras_model_path)

expected_shape = keras_model.input_shape[1]

# Preprocess image for Keras model
def preprocess_image(image_path):
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (64, 64))  # Adjust to match the model's input shape
    img = img / 255.0  # Normalize to [0, 1]

    if expected_shape == np.prod(img.shape):  
        img = img.reshape(1, -1) 
    else:
        img = np.expand_dims(img, axis=0) 

    return img

# Predict with Keras model
# img_array = preprocess_image(image_path, keras_model.input_shape)
# keras_predictions = keras_model.predict(img_array)
# predicted_class = np.argmax(keras_predictions, axis=1)[0]

# # Map predicted class to label
# class_map = {0: "spoiled", 1: "fresh"}
# predicted_label = class_map.get(predicted_class, "Unknown")

load_dotenv()


app = Flask(__name__)
app.secret_key = 'secret_key'

curr_date = datetime.now().strftime("%d-%m-%Y")
userRole=""

@app.route('/ngo-home')
def ngo_home():
    return render_template('ngo-home.html')

@app.route('/admin-home')
def admin_home():
    return render_template('admin-home.html')

@app.route('/restaurant-home')
def restaurant_home():
    return render_template('restaurant-home.html')

@app.route('/single-user-home')
def single_home():
    return render_template('single-user-home.html')


@app.route('/', methods=['GET', 'POST'])
def login():
    
    if request.method == 'POST':
        global role
        name = "name"
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        session['LOGIN_EMAIL'] = email


        if utils.authenticate(role, email, password):
            userRole=role
            # Get user name in 'name'
            name=""
            if(role=='Restaurant Owner'):
                return render_template('restaurant-home.html',name=name,role=userRole)
            elif(role=="Asharam/NGO personnel"):
                return render_template('ngo-home.html',name=name,role=userRole)
            elif(role=="Admin"):
                return render_template('admin-home.html',name=name,role=userRole)
            else:
                return render_template('single-user-home.html',name=name,role=userRole)

        
    return render_template('login.html')




@app.route('/single-register', methods=['GET', 'POST'])
def singleRegister():
    if request.method == 'POST':
        role = request.form['role']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        address = request.form['address']
        contact = request.form['contact']
        # confirmPassword = request.form['confirm-password']

        utils.save_login_data(role, email, password)

        details = {
            "name": name, "email": email, "address": address, "contact": contact, "date": curr_date
        }

        print(f"**************{role}*************")

        utils.save_details(role, email, details)

        return redirect(url_for('login'))
    
    return render_template('single-user-register.html')

@app.route('/admin-register', methods=['GET', 'POST'])
def adminRegister():
    if request.method == 'POST':
        role = request.form['role']
        email = request.form['email']
        password = request.form['password']
        # confirmPassword = request.form['confirm-password']

        utils.save_login_data(role, email, password)

        return redirect(url_for('login'))
    
    return render_template('admin-register.html')


@app.route('/restaurant-register', methods=['GET', 'POST'])
def restaurantRegister():
    if request.method == 'POST':
        role = request.form['role']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        rname = request.form['rname']
        raddress = request.form['raddress']
        rlicense = request.form['rlicense']



        utils.save_login_data(role, email, password)

        details = {
            "name": name, "email": email, "rname": rname, "raddress": raddress, "rlicense": rlicense, "date": curr_date
        }

        print(f"**************{role}*************")

        utils.save_details(role, email, details)

        print('user'+email+ "password" +password +'confirmPassword' )

        return redirect(url_for('login'))
    
    return render_template('restaurant-register.html')


@app.route('/ngo-register', methods=['GET', 'POST'])
def ngoRegister():
    if request.method == 'POST':
        role = request.form['role']

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        organization_name = request.form['organization_name']
        address = request.form['address']
        people = request.form['people']

        certification = request.form['certification']
        description = request.form['description']

        utils.save_login_data(role, email, password)


        details = {
             "date":curr_date, "registered_name":name, "organization_name": organization_name, "address":address, "people":people, "certification":certification, "description":description
        }

        utils.save_details(role, email, details)
        

        return redirect(url_for('login'))
    
    
    return render_template('ngo-register.html')


  
@app.route('/donation', methods=['GET', 'POST'])
def donation():
    donation_data = utils.getHistoryData()

    if request.method == 'POST':
        emailAdd = request.form['emailAdd']
        mealName = request.form['mealName']
        mealQuantity = request.form['mealQuantity']
        mealImage = request.files['mealImage']
        mealPackaging = request.form['mealPackaging']
        mealExpiry = request.form['mealExpiry']
        donationReason = request.form['donationReason']
        mealDescription = request.form['mealDescription']
        donationAddress = request.form['donationAddress']
        latitude = request.form['latitude']
        longitude = request.form['longitude']

        if mealImage:
            save_path = os.path.join('./static/assets', mealImage.filename)
            mealImage.save(save_path)
        else:
            abort(404)

        img_array = preprocess_image(save_path)
        keras_predictions = keras_model.predict(img_array)
        predicted_class = np.argmax(keras_predictions, axis=1)[0]

        if predicted_class == 0:
            return render_template("Unfit_Food.html")

        curr_date = datetime.now().strftime("%d-%m-%Y")
        curr_time = datetime.now().strftime("%H-%M-%S")

        donation_data = {
            "role": role,
            "taker_name": "",
            "mealName": mealName,
            "mealQuantity": mealQuantity,
            "mealImage": save_path,
            "mealPackaging": mealPackaging,
            "mealExpiry" : mealExpiry,
            "donationReason": donationReason, 
            "mealDescription": mealDescription,
            "donationAddress": donationAddress,
            "latitude": latitude,
            "longitude": longitude,
            "date": curr_date,
            "time": curr_time,
            "status": "Pending",
            "emailAdd": emailAdd
        }   

        utils.save_details(role, emailAdd, donation_data, donation=True)
        utils.donation_received_email(donation_data)

    return render_template('donation.html',donation_data=donation_data)

@app.route('/ask-donations', methods=['GET', 'POST'])
def askDonations():
    request_data = utils.getTodaysRequest()
    print("***************************request data  : ",request_data)
    if request.method == 'POST':
        emailAdd = request.form['emailAdd']
        mealName = request.form['mealName']
        mealQuantity = request.form['mealQuantity']
        donationAddress = request.form['donationAddress']
        latitude = request.form['latitude']
        longitude = request.form['longitude']

        curr_date = datetime.now().strftime("%d-%m-%Y")
        curr_time = datetime.now().strftime("%H-%M-%S")

        request_data = {
            "role": role,
            "taker_name": "",
            "mealName": mealName,
            "mealQuantity": mealQuantity,
            "donationAddress": donationAddress,
            "latitude": latitude,
            "longitude": longitude,
            "date": curr_date,
            "time": curr_time,
            "status": "Pending",
            "emailAdd": emailAdd
        }   

        utils.save_details(role, emailAdd, request_data, donation=False)
        # utils.donation_received_email(donation_data)

    return render_template('ask-donations.html',request_data=request_data)




@app.route('/prediction', methods=['GET', 'POST'])
def prediction():

    if request.method == 'POST':
        # Retrieve form data
        type_of_food = request.form['TypeOfFood']
        number_of_guests = request.form['NumberOfGuests']
        event_type = request.form['EventType']
        quantity_of_food = request.form['QuantityOfFood']
        storage_conditions = request.form['StorageConditions']
        purchase_history = request.form['PurchaseHistory']
        seasonality = request.form['Seasonality']
        preparation_method = request.form['PreparationMethod']
        geographical_location = request.form['GeographicalLocation']
        pricing = request.form['Pricing']

        # Create a DataFrame with the input data
        input_data = pd.DataFrame({
            'Type of Food': [type_of_food],
            'NumberofGuests': [number_of_guests],
            'Event Type': [event_type],
            'QuantityofFood': [quantity_of_food],
            'Storage Conditions': [storage_conditions],
            'Purchase History': [purchase_history],
            'Seasonality': [seasonality],
            'Preparation Method': [preparation_method],
            'Geographical Location': [geographical_location],
            'Pricing': [pricing]
        })

        model = joblib.load('./models/model.joblib')

        # # # Make a prediction
        prediction = model(input_data) #model.predict(input_processed)

        # # Format prediction text
        prediction_text = f"Predicted Wastage Food Amount: {prediction:.2f}"

        print(prediction_text)
        
        return render_template('restaurant-data-form.html', prediction={"data": prediction_text})

    return render_template('restaurant-data-form.html')


@app.route('/donation-history')
def donationHistory():

    history_data = utils.getHistoryData()

    return render_template('donation-history.html',history_data=history_data)



@app.route('/ngo-list')
def ngoList():
    ngos_data = utils.getNGOS()
    length = len(ngos_data)
    return render_template('ngo-list.html',ngos_data=ngos_data,length=length)



@app.route("/ngo-dashboard", methods=['GET', 'POST'])
def ngoDashboard():
    donations = utils.getDonations()
    length = len(donations)
    print(donations)

    if request.method=='POST':
        print("POST METHOD GG")
        data = request.get_json()  # Use get_json() to ensure it tries to parse as JSON
        print("Received data:", data)
        donation_idx = data['id']

        utils.accept_email(donation_idx, session['LOGIN_EMAIL'])

        return jsonify(1)
    return render_template('ngo-dashboard.html',donations=donations,length=length)


@app.route("/ngo-donations-history")
def ngoDonationsHistory():
    history = utils.getDonations()
    length = len(history)
    return render_template('ngo-donations-received-history.html',history=history,length=length)


@app.route('/suppliers-list')
def suppliersList():
    suppliers_data = utils.getSuppliers()
    length=len(suppliers_data)
    return render_template('suppliers.html', suppliers_data= suppliers_data,length=length)



@app.route("/admin-dashboard")
def adminDashboard():
    donations = utils.getAdminDonations()
    length = 0
    if donations:
        length = len(donations)
        
    return render_template('admin-dashboard.html',donations=donations,length=length)

@app.route('/view-requests')
def viewRequests():
    request_data = utils.getRequestsData()
    length = 0
    if request_data:
        length = len(request_data)

    return render_template('view-requests.html',request_data=request_data,length=length)


if __name__ == '__main__':
    preprocessor = joblib.load('./models/preprocess.joblib')
    model = joblib.load('./models/model.joblib')
    app.run(debug=True)