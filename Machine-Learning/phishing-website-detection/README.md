# PhishGuard – Phishing Website Detection
## Live Demo

🚀 **Try PhishGuard:** [https://phishguard-i1sw.onrender.com/](https://phishguard-i1sw.onrender.com/)

PhishGuard is a machine learning-based web application that analyzes a URL and predicts whether it is **Phishing** or **Legitimate**.

The system extracts 16 features from the submitted URL and uses a trained Random Forest model to make its prediction.

## Screenshots

### Legitimate URL
![Legitimate URL prediction](screenshots/ss_L.png)

### Phishing URL
![Phishing URL prediction](screenshots/ss_p.png)

## Model Development (Google Colab)

The model was developed and trained in Google Colab using Python, Pandas, NumPy, and Scikit-learn.

The main steps were:

1. **Dataset:** Used the [LegitPhish Dataset](https://data.mendeley.com/datasets/hx4m73v2sf/2), containing legitimate and phishing URLs.
2. **Data Cleaning:** Removed missing target values and duplicate URLs.
3. **Feature Extraction:** Generated 16 numerical features from the raw URLs using a custom feature extraction function. The same function is used by the backend to keep training and prediction consistent.
4. **Data Splitting:** Used Stratified Group K-Fold splitting to reduce the chance of similar domains appearing in both training and testing data.
5. **Model Training:** Trained a Random Forest Classifier.
6. **Evaluation:** Evaluated the model on the test set.

### Model Performance

| Metric | Score |
|---|---:|
| Accuracy | 99.92% |
| Precision (Phishing) | 99.88% |
| Recall (Phishing) | 99.98% |
| F1-score (Phishing) | 99.93% |

*These scores represent performance on the held-out dataset and do not guarantee real-world detection accuracy.*

## Technologies Used

- Python
- Pandas, NumPy
- Scikit-learn
- FastAPI
- HTML, CSS, JavaScript
- Docker

## How It Works

1. The user enters a website URL.
2. The backend extracts 16 features from the URL.
3. The trained Random Forest model analyzes those features.
4. The application displays the prediction and estimated phishing and legitimate probabilities.

**Note:** PhishGuard analyzes URL characteristics only. It does not visit or scan the submitted website. Model predictions are estimates, not guarantees of website safety.



## Run with Docker

Build the image:

```bash
docker build -t phishguard-api .
```

Run the container:

```bash
docker run --rm -p 10000:10000 -e PORT=10000 phishguard-api
```

Open `http://localhost:10000`.
