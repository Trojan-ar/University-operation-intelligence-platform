# University Operations Intelligence Platform — Single College Edition

## Dedicated college
Sardar Patel College, Chandrapur

This college was selected from the supplied `CollegeCourseList.csv` because it has a substantial set of course records and is a clear single-institution example for the prototype.

## Run
Open this folder in VS Code, then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open the Local URL shown by Streamlit, normally:

http://localhost:8501

## Pages
- HOME — dedicated college profile
- Executive Dashboard
- Academic Intelligence
- Course Catalog
- AI Recommendations
- Methodology

## Data integrity
All current KPIs and charts are derived from the supplied course dataset. The dataset does not provide actual student counts, placement rate, NAAC grade, attendance, transport demand, hostel occupancy or faculty workload, so those values are intentionally not fabricated. The AI Recommendation page explains how those future datasets will activate the full project.

The project concept follows the supplied PPT: multi-source campus data → preprocessing → predictive modeling → recommendation engine → dashboard.
