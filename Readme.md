# GlobalVision Support Cases Analysis

## Overview
This project analyzes Salesforce account and support case data to derive business insights and actionable recommendations for improving customer support operations.

## Requirements
```bash
pip install pandas matplotlib seaborn numpy

json, sqlite3, sys and traceback are already included in Python standard library
```

## How to Run
1. Place the data files in the same directory as the script:
   - `accounts_anonymized.json`
   - `support_cases_anonymized.json`
   

2. Run the analysis:
```bash
python globalVision_analysis.py
```

3. Run the query tests (it is necessary to manually copy the queries from the script to the tester):
```bash
python query_tester.py
```

## Output Files
The script generates:
- `dashboard.png` - Main visualization with 4 charts
- `status_analysis.png` - Case status distribution chart
- `globalVision_analysis_output.txt` - Complete text report with all metrics and insights

## Project Structure
```
├── globalVision_analysis.py    # Main analysis script
├── accounts_anonymized.json    # Account data (1,415 records)
├── support_cases_anonymized.json # Support case data (10,000 records)
├── dashboard.png               # Generated dashboard
├── status_analysis.png         # Status distribution chart
├── globalVision_analysis_output.txt # Text report
└── README.md                   # This file
```

## Technologies Used
- **Python 3.x** - Main programming language
- **SQLite3** - In-memory SQL database for data processing
- **Pandas** - Data manipulation and analysis
- **Matplotlib/Seaborn** - Data visualization
- **JSON** - Data format for input files
- **numpy** - Numerical operations

## Key Findings
1. **20.1% duplicate rate** - Indicates customer visibility issues
2. **60% of cases are Licensing-related** - Automation opportunity
3. **IT industry has 63.8 cases/account** - 10x higher than average
4. **Urgent cases resolved in 2.8 days** - Effective prioritization

## Recommendations
1. **Self-Service License Portal** - Could reduce support volume by 25-30%
2. **Customer Portal with Status Tracking** - Could reduce duplicates by 80%
3. **Investigate IT industry** - 63.8 cases/account is a huge anomaly    

## Author
Victor Hugo Monteiro da Silva  
January 2026