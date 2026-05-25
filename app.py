from flask import Flask, render_template, request, jsonify, session
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.preprocessing import LabelEncoder
import json

app = Flask(__name__)
app.secret_key = 'loan_approval_secret_key_2024'

# Load models and preprocessors
model = joblib.load('models/loan_approval_model.pkl')
scaler = joblib.load('models/scaler.pkl')
feature_names = joblib.load('models/feature_names.pkl')

# Load original data for dashboard
df = pd.read_csv('data/loanapproval.csv')
df.columns = df.columns.str.strip()

# Label encoders for categorical variables
le_gender = LabelEncoder()
le_marital = LabelEncoder()
le_employment = LabelEncoder()

# Fit encoders on the original data
le_gender.fit(df['gender'])
le_marital.fit(df['marital_status'])
le_employment.fit(df['employment_status'])


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get form data
        age = float(request.form['age'])
        gender = request.form['gender']
        marital_status = request.form['marital_status']
        annual_income = float(request.form['annual_income'])
        loan_amount = float(request.form['loan_amount'])
        credit_score = float(request.form['credit_score'])
        num_dependents = float(request.form['num_dependents'])
        existing_loans_count = float(request.form['existing_loans_count'])
        employment_status = request.form['employment_status']

        # Encode categorical variables
        gender_encoded = le_gender.transform([gender])[0]
        marital_encoded = le_marital.transform([marital_status])[0]
        employment_encoded = le_employment.transform([employment_status])[0]

        # Create feature array in the correct order
        features = pd.DataFrame([[age, gender_encoded, marital_encoded, annual_income,
                                  loan_amount, credit_score, num_dependents,
                                  existing_loans_count, employment_encoded]],
                                columns=feature_names)

        # Make prediction
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0]

        # Calculate risk score (0-100, higher means more risky)
        risk_score = int((1 - probability[1]) * 100)

        # Determine loan status
        if prediction == 1:
            status = "Approved"
            status_color = "#28a745"
            message = "Congratulations! Your loan application has been approved."
            icon = "✅"
        else:
            status = "Rejected"
            status_color = "#dc3545"
            message = "We regret to inform you that your loan application has been rejected."
            icon = "❌"

        # Get rejection reasons if rejected
        rejection_reasons = []
        if prediction == 0:
            if credit_score < 600:
                rejection_reasons.append("Credit score below 600")
            if loan_amount > annual_income * 0.5:
                rejection_reasons.append("Loan amount exceeds 50% of annual income")
            if employment_status == "Unemployed":
                rejection_reasons.append("Unemployed status")
            if existing_loans_count > 2:
                rejection_reasons.append("Too many existing loans")
            if num_dependents > 3 and annual_income < 50000:
                rejection_reasons.append("High number of dependents with low income")

        # Store in session for dashboard
        session['last_prediction'] = {
            'age': age,
            'gender': gender,
            'marital_status': marital_status,
            'annual_income': annual_income,
            'loan_amount': loan_amount,
            'credit_score': credit_score,
            'num_dependents': num_dependents,
            'existing_loans_count': existing_loans_count,
            'employment_status': employment_status,
            'prediction': int(prediction),
            'probability_approved': float(probability[1]),
            'risk_score': risk_score
        }

        return render_template('result.html',
                               status=status,
                               status_color=status_color,
                               message=message,
                               icon=icon,
                               probability=probability[1] * 100,
                               risk_score=risk_score,
                               rejection_reasons=rejection_reasons,
                               prediction_details=session['last_prediction'])

    except Exception as e:
        return render_template('result.html',
                               status="Error",
                               status_color="#ffc107",
                               message=f"An error occurred: {str(e)}",
                               icon="⚠️",
                               probability=0,
                               risk_score=0,
                               rejection_reasons=[],
                               prediction_details={})


@app.route('/dashboard')
def dashboard():
    # Calculate dashboard statistics
    total_applications = len(df)
    approved_count = df['loan_approved'].sum()
    rejected_count = total_applications - approved_count
    approval_rate = (approved_count / total_applications) * 100

    # Average metrics
    avg_income_approved = df[df['loan_approved'] == 1]['annual_income'].mean()
    avg_income_rejected = df[df['loan_approved'] == 0]['annual_income'].mean()
    avg_credit_approved = df[df['loan_approved'] == 1]['credit_score'].mean()
    avg_credit_rejected = df[df['loan_approved'] == 0]['credit_score'].mean()

    # Employment status analysis
    employment_approval = df.groupby('employment_status')['loan_approved'].agg(['count', 'mean']).reset_index()
    employment_approval['approval_rate'] = employment_approval['mean'] * 100

    # Marital status analysis
    marital_approval = df.groupby('marital_status')['loan_approved'].agg(['count', 'mean']).reset_index()
    marital_approval['approval_rate'] = marital_approval['mean'] * 100

    # Gender analysis
    gender_approval = df.groupby('gender')['loan_approved'].agg(['count', 'mean']).reset_index()
    gender_approval['approval_rate'] = gender_approval['mean'] * 100

    # Credit score distribution
    credit_bins = pd.cut(df['credit_score'], bins=[0, 500, 600, 700, 800, 1000],
                         labels=['<500', '500-600', '600-700', '700-800', '800+'])
    credit_analysis = df.groupby(credit_bins)['loan_approved'].mean() * 100

    # Income analysis
    income_bins = pd.cut(df['annual_income'], bins=[0, 30000, 50000, 80000, 120000, 200000],
                         labels=['<30k', '30k-50k', '50k-80k', '80k-120k', '120k+'])
    income_analysis = df.groupby(income_bins)['loan_approved'].mean() * 100

    # Recent predictions (from session)
    recent_predictions = []
    if 'last_prediction' in session:
        recent_predictions.append(session['last_prediction'])

    dashboard_data = {
        'total_applications': total_applications,
        'approved_count': int(approved_count),
        'rejected_count': int(rejected_count),
        'approval_rate': round(approval_rate, 2),
        'avg_income_approved': round(avg_income_approved, 2),
        'avg_income_rejected': round(avg_income_rejected, 2),
        'avg_credit_approved': round(avg_credit_approved, 2),
        'avg_credit_rejected': round(avg_credit_rejected, 2),
        'employment_approval': employment_approval.to_dict('records'),
        'marital_approval': marital_approval.to_dict('records'),
        'gender_approval': gender_approval.to_dict('records'),
        'credit_analysis': credit_analysis.to_dict(),
        'income_analysis': income_analysis.to_dict(),
        'recent_predictions': recent_predictions
    }

    return render_template('dashboard.html', data=dashboard_data)


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """REST API endpoint for predictions"""
    try:
        data = request.json

        # Encode categorical variables
        gender_encoded = le_gender.transform([data['gender']])[0]
        marital_encoded = le_marital.transform([data['marital_status']])[0]
        employment_encoded = le_employment.transform([data['employment_status']])[0]

        features = pd.DataFrame([[
            data['age'], gender_encoded, marital_encoded, data['annual_income'],
            data['loan_amount'], data['credit_score'], data['num_dependents'],
            data['existing_loans_count'], employment_encoded
        ]], columns=feature_names)

        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0]

        return jsonify({
            'success': True,
            'prediction': int(prediction),
            'probability_approved': float(probability[1]),
            'risk_score': int((1 - probability[1]) * 100)
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


if __name__ == '__main__':
    app.run(debug=True, port=5000)