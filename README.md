# CBAM cost estimator for Indian rebar (CN 7214 20 00)

Live demo: https://cbam-estimator-qqbw3ftg34vcbcpcwjendp.streamlit.app/

![CBAM cost estimator screenshot](screenshot.png)

## What it is

Estimates the EU CBAM certificate cost per tonne and total for Indian rebar exports, using the EU default emissions values. Estimate only, not legal or financial advice.

## Why

Every constant is stored in `data.json` with its source (legal text and page) and a verified flag, and the app shows them next to the result, so a user can check each number.

## The calculation

```text
marked_up_default = india_default_total * (1 + markup[year])
free_allocation_adjustment = cbam_factor[year] * cscf[year] * benchmark_route_C_column_B
net = marked_up_default - free_allocation_adjustment
cost_per_tonne = net * certificate_price_eur[quarter]
```

## Run it

Install Streamlit:

```bash
pip install streamlit
```

Start the app:

```bash
python -m streamlit run app.py
```

Run the tests:

```bash
python tests.py
```

## Limitations

- India-origin rebar only
- Defaults only (no actual emissions)
- 2026 only for now, because the cross-sectoral correction factor is only stored for 2026
- No carbon price deduction
- Q1 and Q2 certificate prices are not yet verified against the price page
- The Q4 price is not published yet
- The CBAM factor is verified against Commission guidance, not the legal text

## Files

- `calc.py`: calculation
- `data.json`: constants and sources
- `app.py`: Streamlit page
- `tests.py`: tests

## How it was built

Every constant in this project was checked against the EU source documents, and each one is recorded in data.json with its source and a verified flag. I built and maintained the codebase, handled the data updates directly, including verifying the certificate prices and keying them by year and managed the testing and commits throughout development.