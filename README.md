A comprehensive AI-powered prescription verification system that provides drug interaction detection, age-specific dosage recommendations, alternative medication suggestions, and NLP-based drug information extraction.

## Features

### 🔍 **Core Functionality**
1. **Drug Interaction Detection** - Identifies harmful interactions between multiple drugs
2. **Age-Specific Dosage Recommendations** - Provides accurate dosages based on patient age
3. **Alternative Medication Suggestions** - Suggests safer alternatives when issues are detected
4. **NLP-Based Drug Information Extraction** - Extracts structured data from unstructured prescription text
5. **User-Friendly Interface** - Interactive Streamlit frontend with responsive FastAPI backend

### 🚨 **Safety Features**
- Real-time safety alerts for high-risk combinations
- Comprehensive contraindication checking
- Age-based dosing warnings
- Medical condition compatibility analysis

### 📊 **Analysis & Reporting**
- Detailed interaction severity analysis
- Visual risk assessment charts
- Comprehensive prescription reports
- Database statistics and insights

## Project Structure

```
prescription_verification/
│
├── backend/                    # FastAPI backend
│   ├── app_server.py          # Main API server
│   ├── models.py              # Pydantic data models
│   ├── drug_utils.py          # Core drug analysis logic
│   ├── nlp_extractor.py       # NLP text processing
│   ├── database/              # Drug database files
│   │   ├── drugs.json         # Drug information database
│   │   └── interactions.json   # Drug interactions database
│   └── requirements.txt       # Python dependencies
│
├── frontend/                  # Streamlit frontend
│   ├── app.py                # Main Streamlit application
│   └── assets/               # Static assets (optional)
│
├── tests/                    # Unit tests
│   ├── test_drug_utils.py    # Backend logic tests
│   └── test_nlp_extractor.py # NLP processing tests
│
├── README.md                 # This file
└── .gitignore               # Git ignore patterns
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone/Download the Project
```bash
# If using git
git clone <repository-url>
cd prescription_verification

# Or extract the provided ZIP file
```

### Step 2: Install Dependencies
```bash
# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install additional NLP model (if using spacy)
python -m spacy download en_core_web_sm
```

### Step 3: Start the Backend Server
```bash
# From the backend directory
cd backend
python app_server.py

# Server will start on http://localhost:8000
# API documentation available at http://localhost:8000/docs
```

### Step 4: Start the Frontend Application
```bash
# In a new terminal, from the frontend directory
cd frontend
streamlit run app.py

# Application will open in your browser at http://localhost:8501
```

## Usage Guide

### 1. Patient Information
- Enter patient details in the sidebar (age, weight, medical conditions, etc.)
- This information is used for age-appropriate dosing and safety checks

### 2. Prescription Input
Choose between two input methods:
- **Manual Entry**: Enter medications one by one
- **Text Analysis**: Paste prescription text for automated extraction

### 3. Verification Process
Click "Verify Prescription" to analyze:
- Drug interactions
- Appropriate dosages for patient age
- Alternative medication suggestions
- Safety alerts and warnings

### 4. Results Analysis
Review the comprehensive results including:
- Overall risk level assessment
- Detailed interaction analysis
- Dosage recommendations
- Alternative medication suggestions

### 5. Additional Tools
- Drug information lookup
- Quick interaction checking
- Database statistics

## API Endpoints

### Core Endpoints
- `POST /verify-prescription` - Complete prescription verification
- `POST /extract-drugs` - Extract drugs from text
- `GET /check-interactions` - Quick interaction check
- `GET /get-drug-info/{drug_name}` - Drug information lookup
- `POST /calculate-dosage` - Age-appropriate dosage calculation
- `GET /get-alternatives/{drug_name}` - Alternative medications
- `GET /database-stats` - Database statistics

### Health & Status
- `GET /` - API status
- `GET /health` - Detailed health check

Full API documentation is available at `http://localhost:8000/docs` when the backend server is running.

## Database Information

### Drug Database (`drugs.json`)
Contains comprehensive drug information including:
- Drug names (brand and generic)
- Categories and descriptions
- Side effects and contraindications
- Age restrictions and special considerations
- Dosage forms and administration routes

### Interactions Database (`interactions.json`)
Contains drug interaction data including:
- Drug pair combinations
- Interaction severity levels
- Clinical descriptions and mechanisms
- Management recommendations

## Testing

Run the test suite to verify system functionality:

```bash
# Run all tests
cd tests
python -m unittest discover

# Run specific test files
python test_drug_utils.py
python test_nlp_extractor.py
```

## Development & Customization

### Adding New Drugs
1. Edit `backend/database/drugs.json`
2. Follow the existing data structure
3. Restart the backend server

### Adding New Interactions
1. Edit `backend/database/interactions.json`
2. Include drug IDs, severity, and recommendations
3. Restart the backend server

### Extending NLP Capabilities
- Modify `backend/nlp_extractor.py`
- Add new extraction patterns
- Enhance confidence scoring

### UI Customization
- Edit `frontend/app.py`
- Modify CSS styles and layout
- Add new visualization components

## Production Deployment

### Backend Deployment
```bash
# Using Uvicorn with production settings
uvicorn app_server:app --host 0.0.0.0 --port 8000 --workers 4

# Using Docker (create Dockerfile)
docker build -t prescription-backend .
docker run -p 8000:8000 prescription-backend
```

### Frontend Deployment
```bash
# Deploy to Streamlit Cloud, Heroku, or similar platforms
# Update API_BASE_URL in frontend/app.py to point to production backend
```

### Security Considerations
- Implement authentication and authorization
- Use HTTPS in production
- Validate and sanitize all inputs
- Implement rate limiting
- Regular security audits

## Limitations & Disclaimers

⚠️ **Important Medical Disclaimer**
- This system is for educational and demonstration purposes only
- Not intended for actual clinical decision-making
- Always consult qualified healthcare professionals
- Verify all recommendations with official drug references
- Not a substitute for professional medical advice

### Technical Limitations
- Limited drug database (expandable)
- Basic NLP extraction (can be enhanced)
- Simplified interaction rules (not exhaustive)
- No integration with external medical databases

## Future Enhancements

### Planned Features
- [ ] Integration with FDA drug databases
- [ ] Advanced ML models for interaction prediction
- [ ] Support for drug allergies and genetic factors
- [ ] Integration with EHR systems
- [ ] Multi-language support
- [ ] Mobile application development

### Technical Improvements
- [ ] Enhanced NLP with transformer models
- [ ] Real-time database synchronization
- [ ] Advanced caching mechanisms
- [ ] Comprehensive audit logging
- [ ] Performance optimization

## Contributing

We welcome contributions! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Review the API documentation
- Check the test files for usage examples

---

**Built with ❤️ using FastAPI, Streamlit, and modern Python technologies**
```

---

## .gitignore
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/
cover/

# Translations
*.mo
*.pot

# Django stuff:
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
.pybuilder/
target/

# Jupyter Notebook
.ipynb_checkpoints

# IPython
profile_default/
ipython_config.py

# pyenv
.python-version

# pipenv
Pipfile.lock

# poetry
poetry.lock

# pdm
.pdm.toml

# PEP 582
__pypackages__/

# Celery stuff
celerybeat-schedule
celerybeat.pid

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/

# pytype static type analyzer
.pytype/

# Cython debug symbols
cython_debug/

# PyCharm
.idea/

# VS Code
.vscode/

# Streamlit
.streamlit/

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Project specific
*.zip
temp/
logs/
data/
*.db
*.sqlite

# API keys and secrets
.env.local
.env.production
secrets.json
config/production.json
```