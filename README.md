# Solo Hotel Selection DSS - TOPSIS

A Streamlit application for helping choose hotels in Solo using the **TOPSIS** (*Technique for Order of Preference by Similarity to Ideal Solution*) method. Users can manage hotel alternatives, criteria, weights, and budget limits, then view rankings and details for each calculation stage.

## Features

- Manage hotel alternative data.
- Add or modify criteria and their units.
- Configure weights and **Benefit** or **Cost** criterion types.
- Configure a hotel price limit.
- Calculate distances to ideal solutions, preference scores, and hotel rankings.
- Display normalization matrices, weighted matrices, ideal solutions, and calculation results.
- Display recommendations and preference score charts.
- Download calculation results as an Excel file.

## Technology

- Python
- Streamlit
- pandas
- NumPy
- openpyxl
- Matplotlib

## Prerequisites

- Python 3.10 or newer is recommended.
- `pip` for managing Python packages.

## Installation

1. Enter the project directory.

   ```bash
   cd "D:\Collage\7thsmt\decision support system\hotel_dss"
   ```

2. Create and activate a virtual environment (optional but recommended).

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies.

   ```bash
   python -m pip install -r requirements.txt
   ```

## Running the Application

```bash
streamlit run app.py
```

Streamlit normally opens the application at `http://localhost:8501`. If it does not open automatically, open the address manually.

## Usage Flow

1. Open **Alternatif** to manage hotel names and criterion values.
2. Open **Kriteria** to manage criterion names, units, and types.
3. Open **Pembobotan** to configure criterion weights.
4. Open **Perhitungan** to view TOPSIS stages and download the Excel result.
5. The **Beranda** page displays the main recommendation and ranking chart.

Each added criterion must have complete values for all hotels before it can be included in the calculation. TOPSIS requires at least two hotels that meet the active data and filter conditions.

## TOPSIS Method

For a decision matrix \(X\), TOPSIS performs:

1. Vector normalization:

   \[
   r_{ij}=\frac{x_{ij}}{\sqrt{\sum_{i=1}^{m}x_{ij}^{2}}}
   \]

2. Weighted normalized matrix calculation:

   \[
   y_{ij}=w_jr_{ij}
   \]

3. Determination of the positive ideal solution \(A^+\) and negative ideal solution \(A^-\), considering benefit and cost criteria.
4. Calculation of Euclidean distances \(D_i^+\) and \(D_i^-\).
5. Preference score calculation:

   \[
   V_i=\frac{D_i^-}{D_i^+ + D_i^-}
   \]

A \(V_i\) value closer to 1 indicates an alternative closer to the ideal solution.

## Project Structure

```text
hotel_dss/
├── app.py                  # Streamlit application entry point
├── app_lama.py             # Legacy application version
├── topsis.py               # TOPSIS implementation
├── umum.py                 # Shared data and utility functions
├── requirements.txt        # Python dependencies
├── hotel_dataset.xlsx      # Hotel and criteria dataset
├── halaman/
│   ├── beranda.py          # Recommendation and chart
│   ├── alternatif.py       # Hotel alternative management
│   ├── kriteria.py         # Criteria management
│   ├── pembobotan.py       # Weight configuration
│   └── perhitungan.py      # Calculation details and Excel export
└── .streamlit/
    └── config.toml         # Streamlit theme and configuration
```

## Dataset Format

`hotel_dataset.xlsx` contains two sheets:

- `data_hotel`: the first column contains hotel names, and subsequent columns contain criterion values. Criterion column names use a code format, for example `C1_Price_Rp`.
- `criteria`: contains `Code`, `Name_Criteria`, `Unit`, `Attribute`, and `Weight`.

The `Attribute` values are normally `Benefit` or `Cost`. Sheet weights are converted to percentages when loaded by the application and normalized again during calculation.

## Notes

- Data and settings are edited within the Streamlit session and can be restored to the initial data using buttons available on the management pages.
- `app_lama.py` is a legacy version and is not the primary entry point. Use `app.py` for the current multi-page application.
