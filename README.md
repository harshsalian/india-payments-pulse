# India Payments Pulse (Streamlit)

Pastel geo dashboard for PhonePe Pulse data (2018 Q1 - 2022 Q4).

## Folder layout

```
your-repo/
├── app.py
├── utils.py
├── clean_data.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml          <- put the downloaded config.toml here
├── raw_data/                <- your ORIGINAL 6 CSVs (only needed if you re-run cleaning)
└── data/                    <- the 6 CLEAN CSVs (already provided)
    ├── aggregated_transaction.csv
    ├── aggregated_user.csv
    ├── map_transaction.csv
    ├── map_user.csv
    ├── top_transaction.csv
    ├── top_user.csv
    └── india_states.geojson <- created automatically on first run (see below)
```

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Map boundaries (GeoJSON)

On first run the app downloads an India-states GeoJSON into `data/india_states.geojson`.
If your machine is offline or the download fails, the app still works and shows a bubble map.
To get the filled map, download any India-states GeoJSON (state name in a property such as
`ST_NM`) and save it as `data/india_states.geojson`.

## Re-cleaning the raw data

```bash
python clean_data.py --raw raw_data --out data
```

## Data notes

* Device-brand data (`aggregated_user`) ends at **2022 Q1**; the Users tab falls back to it for later periods.
* Lakshadweep has no "Financial Services" rows in a few early quarters (not reported).
* `top_*` files are a subset of `map_*` (top districts only), so the app uses `map_*`.
* Dadra & Nagar Haveli and Daman & Diu are one merged UT in the data.
