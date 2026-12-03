# JobFit – AI-Powered Job Matching

JobFit is a hybrid NLP-based application that extracts structured information from job descriptions and evaluates how well a job matches a candidate's profile.

### Key Features

- **Hybrid Information Extraction:** Combines Regex and LLM-based extraction. First the application try to extract necessary information using regex, if any missing fields remain then extract that particulars with LLM.

- **Job Analysis:** Extracts job details, qualifications, skills, and responsibilities.
- **Candidate Profiling:** Saves candidate information for personalized matching.

- **Compatibility Scoring:** Compare using **Sentence Transformers + Cosine Similarity** and generates an overall match percentage and highlights key gaps.

### Tech Stack

- **Backend:** Python, FastAPI
- **NLP & ML:** Groq LLM, Sentence Transformers, Scikit-learn
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Docker

### How It Works

1. Submit a job description.
2. Extract structured job information using the hybrid extraction pipeline.
3. Compare job requirements with the saved candidate profile.
4. View the compatibility score and key gaps.

### Screenshots

#### 1. Candidate Profile
![Candidate Profile](screenshots/i1.png)

#### 2. Job Analysis 
![Job Analysis](screenshots/i2.png)

#### 3. Compatibility Analysis
![Compatibility Analysis](screenshots/i3.png)

#### 4. Job Desc. Overview
![Job Desc. Overview](screenshots/i4.png)

### Run Locally with Docker

JobFit can be run locally using Docker.

**1. Clone the repository**

```bash
git clone https://github.com/AK-Bishnu/AI-ML-Engineering.git
cd AI-ML-Engineering/NLP/JobFit
```

**2. Configure environment variables**

Create a `.env` file inside the `backend` directory and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

**3. Build the Docker image**

```bash
docker build -t jobfit .
```

**4. Run the Docker container**

```bash
docker run --rm -p 10000:10000 -e PORT=10000 -e DATABASE_PATH=/data/jobfit.db -v jobfit_data:/data --env-file backend/.env jobfit
```

**5. Open JobFit**

- Frontend: http://localhost:10000/
- API Documentation: http://localhost:10000/docs

### Live Demo

Currently, a live demo is unavailable because the free hosting service does not provide sufficient memory to load the Sentence Transformers model.

The application can be run locally using Docker. A live deployment will be considered when a suitable hosting platform is available.