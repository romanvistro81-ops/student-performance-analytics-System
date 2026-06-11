import os
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from core.auth import get_db_connection

# Path where the trained model is saved / loaded from
MODEL_PATH = os.path.join('models', 'risk_classifier.pkl')


# ---------------------------------------------------------------------------
# Train the risk classification model on the current StudentRecords data
# ---------------------------------------------------------------------------
def train_predictive_model():
    """
    Pull all rows from StudentRecords, train a LogisticRegression classifier,
    and save it to disk at models/risk_classifier.pkl.

    Returns True if training succeeded, False if there is not enough data.
    """
    try:
        # Step 1: Load training data from the database
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT Attendance, QuizScore, MidtermScore, FinalScore, RiskStatus
            FROM   StudentRecords
        """)
        rows = cursor.fetchall()
        conn.close()

        # Step 2: Convert to a DataFrame
        df = pd.DataFrame(rows, columns=['Attendance', 'QuizScore', 'MidtermScore', 'FinalScore', 'RiskStatus'])

        # Step 3: Fallback — skip training if there are fewer than 3 samples
        if len(df) < 3:
            print("[ML] Not enough data to train (need at least 3 rows). Skipping.")
            return False

        # Step 4: Define features (X) and labels (y)
        X = df[['Attendance', 'QuizScore', 'MidtermScore', 'FinalScore']]
        y = df['RiskStatus'].map({'On Track': 0, 'Needs Attention': 1, 'Critical': 2})

        # Step 5: Train the model
        model = LogisticRegression()
        model.fit(X, y)

        # Step 6: Save the trained model to disk
        os.makedirs('models', exist_ok=True)
        joblib.dump(model, MODEL_PATH)

        print(f"[ML] Model trained on {len(df)} records and saved to {MODEL_PATH}.")
        return True

    except Exception as e:
        print(f"[ML] Training failed: {e}")
        return False


# ---------------------------------------------------------------------------
# Predict risk level for a single student using the saved model
# ---------------------------------------------------------------------------
def predict_student_risk(features_dict):
    """
    Predict whether a student is 'At Risk' or 'Stable'.

    Args:
        features_dict (dict): Must contain keys —
            'Attendance', 'QuizScore', 'MidtermScore', 'FinalScore'

    Returns:
        str: 'At Risk' or 'Stable'

    No database connections are opened inside this function.
    """
    attendance   = features_dict['Attendance']
    quiz         = features_dict['QuizScore']
    midterm      = features_dict['MidtermScore']
    final        = features_dict['FinalScore']

    # Fallback: model file doesn't exist yet — use a rule-based three-tier check
    if not os.path.exists(MODEL_PATH):
        avg_exam = (quiz + midterm + final) / 3
        if attendance < 65 or avg_exam < 50:
            return 'Critical'
        elif attendance < 75 or avg_exam < 65:
            return 'Needs Attention'
        return 'On Track'

    # Load the saved model and run inference
    try:
        model = joblib.load(MODEL_PATH)

        # Build the 2D feature array the model expects: [[att, quiz, mid, final]]
        X = [[attendance, quiz, midterm, final]]

        prediction = model.predict(X)[0]

        if prediction == 2:
            return 'Critical'
        elif prediction == 1:
            return 'Needs Attention'
        return 'On Track'

    except Exception as e:
        print(f"[ML] Prediction failed: {e}. Falling back to rule-based check.")
        avg_exam = (quiz + midterm + final) / 3
        if attendance < 65 or avg_exam < 50:
            return 'Critical'
        elif attendance < 75 or avg_exam < 65:
            return 'Needs Attention'
        return 'On Track'
