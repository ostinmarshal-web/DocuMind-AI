
BALAVIGNESH_ID = (
    "92a2e27565377ff7aeb646aec7b94a8ae60a1abe8db2e45aefca9a43b0c541ca"
)

OSTIN_ID = (
    "462b0c3f54df1ce45dd4d249509e5a302b8abe692a0e0d3b8caf5cccecd0236e"
)


EVALUATION_DATASET = [

    # 1. Balavignesh - Technical Skills
    {
        "question": "What technical skills are mentioned in Balavignesh's resume?",
        "document_ids": [BALAVIGNESH_ID],
        "relevant_chunk_ids": [
            "dae3c8b6cc85473ae6037b9232d45e5f89dade807394933f6319bd1a20d92b6e"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "Balavignesh's technical skills include Python, Flask, "
            "SQL, REST API Development, Machine Learning, and "
            "Deep Learning."
        )
    },

    # 2. Balavignesh - Sales Forecasting
    {
        "question": "Which algorithms were used in Balavignesh's Sales Forecasting System?",
        "document_ids": [BALAVIGNESH_ID],
        "relevant_chunk_ids": [
            "79edd11b2d047f69f0e02061340788ea81e7abb7447c038d945557fc96201de4"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "The Sales Forecasting System used XGBoost and "
            "Random Forest algorithms."
        )
    },

    # 3. Balavignesh - Customer Churn
    {
        "question": "Which algorithms were used in Balavignesh's Customer Churn Prediction System?",
        "document_ids": [BALAVIGNESH_ID],
        "relevant_chunk_ids": [
            "dae3c8b6cc85473ae6037b9232d45e5f89dade807394933f6319bd1a20d92b6e"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "The Customer Churn Prediction System used "
            "Logistic Regression and Random Forest."
        )
    },

    # 4. Ostin - Technical Skills
    {
        "question": "What technical skills are mentioned in Ostin Marshal's resume?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [
            "670f6a36cd274ab302d75fd79263c70cdc074700862ed2f11e7ce8186ba4e307"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "Ostin's technical skills include Python, Flask, SQL, "
            "REST API Development, Machine Learning, and Deep Learning."
        )
    },

    # 5. Ostin - House Price Prediction
    {
        "question": "Which technologies were used to develop Ostin's House Price Prediction project?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [
            "7a7a8ac842c91ddac9650aab85eb8d485e628cad4dabd4010d3af0fb122b60b4"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "The House Price Prediction project used Python, "
            "Machine Learning, Scikit-learn, and Streamlit."
        )
    },

    # 6. Ostin - Plant Disease Prediction
    {
        "question": "Which framework and model were used in Ostin's Plant Disease Prediction project?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [
            "670f6a36cd274ab302d75fd79263c70cdc074700862ed2f11e7ce8186ba4e307"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "The Plant Disease Prediction project used TensorFlow "
            "with a fine-tuned MobileNet model."
        )
    },

    # 7. Ostin - Education
    {
        "question": "Which degree and specialization did Ostin pursue at SRM IST Ramapuram?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [
            "670f6a36cd274ab302d75fd79263c70cdc074700862ed2f11e7ce8186ba4e307"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "Ostin pursued a Bachelor of Technology in "
            "Computer Science and Engineering with a specialization "
            "in Artificial Intelligence and Machine Learning at "
            "SRM IST Ramapuram."
        )
    },

    # 8. Cross-document comparison
    {
        "question": "What technical skills are common to both Balavignesh and Ostin Marshal?",
        "document_ids": [BALAVIGNESH_ID, OSTIN_ID],
        "relevant_chunk_ids": [
            "dae3c8b6cc85473ae6037b9232d45e5f89dade807394933f6319bd1a20d92b6e",
            "670f6a36cd274ab302d75fd79263c70cdc074700862ed2f11e7ce8186ba4e307"
        ],
        "question_type": "answerable",
        "expected_answer": (
            "Both resumes list Python, Flask, SQL, REST API Development, "
            "Machine Learning, and Deep Learning as technical skills."
        )
    },

    # 9. Unanswerable - Missing project metric
    {
        "question": "What accuracy percentage did Ostin achieve in the House Price Prediction project?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [],
        "question_type": "unanswerable",
        "expected_answer": (
            "I couldn't find this information in the uploaded documents."
        )
    },

    # 10. Unanswerable - Missing internship date
    {
        "question": "On what exact date did Ostin complete his CodeSoft internship?",
        "document_ids": [OSTIN_ID],
        "relevant_chunk_ids": [],
        "question_type": "unanswerable",
        "expected_answer": (
            "I couldn't find this information in the uploaded documents."
        )
    }

]
