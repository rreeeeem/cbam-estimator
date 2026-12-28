import streamlit as st

import calc

# Set the page title and the short notice shown directly under it.
st.title("CBAM cost estimator for Indian rebar (CN 7214 20 00)")
st.write("Estimate only. Every number below shows its source.")

# Collect the user's shipment details: year, import quarter, and tonnes exported.
year = st.number_input("Year", value=2026, step=1, format="%d")
quarter = st.selectbox("Quarter of import", ["Q1", "Q2", "Q3", "Q4"])
tonnes = st.number_input("Tonnes of rebar exported to the EU", value=100, min_value=1, step=1)

# Wait until the user clicks the Calculate button before running the estimator.
if st.button("Calculate"):
    # Call calc to get the CBAM figures, or show the error message with no numbers if a value is missing.
    try:
        result = calc.cost_per_tonne(int(year), quarter)
    except ValueError as exc:
        st.error(str(exc))
    else:
        # Compute total cost from the unrounded cost per tonne so rounding only affects what is displayed.
        net_certs = result["net"]
        cost_eur_per_tonne = result["cost_per_tonne_eur"]
        total_cost_eur = cost_eur_per_tonne * tonnes

        # Display the three headline results (net certificates to 4 decimals, euro amounts to 2 decimals).
        col1, col2, col3 = st.columns(3)
        col1.metric("Net certificates per tonne", f"{net_certs:,.4f}")
        col2.metric("Cost per tonne (EUR)", f"{cost_eur_per_tonne:,.2f}")
        col3.metric("Total cost (EUR)", f"{total_cost_eur:,.2f}")

        # Show the step-by-step buildup of net certificates using the values returned by calc.
        st.subheader("How this number is built")
        st.write(f"Default emissions with mark-up: {result['marked_up_default']:.4f} tCO2e per tonne")
        st.write(f"Minus free allocation adjustment: {result['free_allocation_adjustment']:.4f} tCO2e per tonne")
        st.write(f"Net certificates to surrender: {result['net']:.4f} per tonne")

        # Build the assumptions table with one row per constant returned by calc.
        st.subheader("Assumptions used")
        inputs_used = result["inputs_used"]
        rows = [
            {
                "name": item["name"],
                "value": item["value"],
                "source": item["source"],
                "verified": item["verified"],
                "note": item.get("note"),
            }
            for item in inputs_used
        ]
        st.table(rows)

        # Warn the user in yellow if any constant used in this estimate is not verified.
        unverified = [item["name"] for item in inputs_used if item.get("verified") is not True]
        if unverified:
            st.warning(
                "The following assumption(s) are not verified: " + ", ".join(unverified)
            )
