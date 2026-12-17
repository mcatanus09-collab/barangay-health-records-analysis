# Barangay Health Records Dataset Analysis

**Research title:** Analysis of Barangay Health Records Dataset in La Fortuna, Veruela, Agusan del Sur

## Files included
- `Barangay_Health_Records_Analysis.ipynb` — complete Google Colab notebook for data cleaning, descriptive statistics, charts, and CSV exports.
- `data/sample_health_records.csv` — synthetic demonstration data only. It is not an official barangay dataset and must not be presented as real findings.

## Run in Google Colab
1. Extract this ZIP file.
2. Open https://colab.research.google.com/
3. Select **File → Upload notebook** and choose `Barangay_Health_Records_Analysis.ipynb`.
4. Run the cells from top to bottom.
5. When prompted, upload your own CSV file. Use only authorized, de-identified records.
6. The notebook will clean the data, show summary tables and charts, and download two result CSV files.

## Required CSV columns
`Date, Sex, Age, Barangay, Health_Concern, Service_Type, Status`

Example date format: `2026-01-05`. Age must be numeric. Column names must match exactly unless you edit the notebook's `required` list.

## Important privacy and research note
Do not include patient names, exact addresses, phone numbers, patient numbers, or other identifying details. Use anonymized/de-identified records and follow the barangay/LGU's data access rules and applicable privacy requirements. The sample dataset is synthetic and only demonstrates how the notebook works. Replace it with your verified dataset before interpreting or submitting research results.

## Troubleshooting
- If you see a missing-column error, check the CSV headers against the required column list.
- If dates are not recognized, use `YYYY-MM-DD`.
- Blank or invalid dates and ages are excluded during cleaning; check the printed row counts.
