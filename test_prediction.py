from src.ml.predict_model import predict

sample_issue = {
    "title": "Live electrical cable exposed near walkway",
    "description": "Risk of electric shock. Immediate action required.",
    "locationDetails": "Level 1 near entry",
    "status": "open",
    "assignedTo": "QWT2R78EMTSJ8L2G",
    "assignedToType": "user",
    "watchers_count": 1,
    "commentCount": 0,
    "attachmentCount": 0,
    "due_present": 1,
    "days_to_due": -2,
    "is_overdue": 1,
    "days_since_start": 5
}

result = predict(sample_issue)

print(result)