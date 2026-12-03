# JobFit – AI-Powered Job Matching

JobFit is a hybrid NLP-based application that extracts structured information from job descriptions and evaluates how well a job matches a candidate's profile.

### Key Features

- **Hybrid Information Extraction:** Combines Regex and LLM-based extraction. First the application try to extract necessary information using regex, if any missing fields remain then extract that particulars with LLM.



- **Job Analysis:** Extracts job details, qualifications, skills, and responsibilities.
- **Candidate Profiling:** Saves candidate information for personalized matching.



- **Compatibility Scoring:** Compare using **Sentence Transformers + Cosine Similarity and&#x20;**&#x47;enerates an overall match percentage and highlights key gaps.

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

*Coming soon.*

### Live Demo

*Coming soon.*
