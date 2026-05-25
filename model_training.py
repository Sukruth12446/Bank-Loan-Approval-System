import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import os

# Create models directory if it doesn't exist
os.makedirs('models', exist_ok=True)

# Load data
df = pd.read_csv('data/loanapproval.csv')
df.columns = df.columns.str.strip()

print("Dataset shape:", df.shape)
print("\nFirst few rows:")
print(df.head())
print("\nLoan Approval Distribution:")
print(df['loan_approved'].value_counts())

# Preprocessing
# Encode categorical variables
categorical_cols = ['gender', 'marital_status', 'employment_status']
for col in categorical_cols:
    if col in df.columns:
        df[col] = LabelEncoder().fit_transform(df[col])

# Features and target
X = df.drop(['loan_approved', 'applicant_id'], axis=1)
y = df['loan_approved']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train models
print("\n" + "="*50)
print("Training Models...")
print("="*50)

# Logistic Regression
log_model = LogisticRegression(max_iter=1000, random_state=42)
log_model.fit(X_train_scaled, y_train)
y_pred_log = log_model.predict(X_test_scaled)
log_acc = accuracy_score(y_test, y_pred_log)
print(f"\nLogistic Regression Accuracy: {log_acc:.4f}")
print(classification_report(y_test, y_pred_log, target_names=['Rejected', 'Approved']))

# Random Forest
rf_model = RandomForestClassifier(n_estimators=200, random_state=42, max_depth=10)
rf_model.fit(X_train, y_train)
y_pred_rf = rf_model.predict(X_test)
rf_acc = accuracy_score(y_test, y_pred_rf)
print(f"\nRandom Forest Accuracy: {rf_acc:.4f}")
print(classification_report(y_test, y_pred_rf, target_names=['Rejected', 'Approved']))

# XGBoost
xgb_model = XGBClassifier(n_estimators=200, learning_rate=0.1, max_depth=5,
                          random_state=42, use_label_encoder=False, eval_metric='logloss')
xgb_model.fit(X_train, y_train)
y_pred_xgb = xgb_model.predict(X_test)
xgb_acc = accuracy_score(y_test, y_pred_xgb)
print(f"\nXGBoost Accuracy: {xgb_acc:.4f}")
print(classification_report(y_test, y_pred_xgb, target_names=['Rejected', 'Approved']))

# Save the best model (Random Forest has highest accuracy typically)
best_model = rf_model
joblib.dump(best_model, 'models/loan_approval_model.pkl')
joblib.dump(scaler, 'models/scaler.pkl')

# Save feature names
feature_names = X.columns.tolist()
joblib.dump(feature_names, 'models/feature_names.pkl')

print("\n" + "="*50)
print("Models saved successfully!")
print("="*50)

# Get feature importance
importances = rf_model.feature_importances_
feature_importance_df = pd.DataFrame({
    'feature': feature_names,
    'importance': importances
}).sort_values('importance', ascending=False)

print("\nFeature Importance:")
print(feature_importance_df)