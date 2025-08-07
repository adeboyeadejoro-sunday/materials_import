import streamlit as st
import pandas as pd
import json
from io import StringIO
import uuid

from datetime import datetime

today_str = datetime.today().strftime("%d%m%Y")


st.set_page_config(page_title="CSV to Nested JSON", layout="centered")

st.title("📄 → 🧱 CSV to Complex JSON Converter")

# Upload CSV
uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded_file is not None:
    # Read CSV into DataFrame
    data = pd.read_csv(uploaded_file, dtype='str').fillna('')
    st.success("CSV loaded successfully!")

    # Allow user to specify default location
    location = st.text_input("Enter default location for lots", value="Berlin")

    if st.button("Convert and Download JSON Files"):
        items_prepared = 0
        items_skipped = 0
        st.subheader("Download your files:")
        for _, row in data.iterrows():
            if row.get("Odoo", "").strip().lower() != "item not in odoo":
                items_skipped += 1
                continue  # Skip rows already in Odoo

            sku = row.get("SKU", "")
            if sku.strip().lower() == "supplier sample":
                # Generate a short, unique ID for the supplier sample SKU
                unique_short_id = str(uuid.uuid4()).replace('-', '')[:5]
                sku = f"SPS{today_str}-{unique_short_id}"
            
            # Generate two separate, unique strings for the Odoo IDs
            prod_unique_id = str(uuid.uuid4()).replace('-', '')[:15]
            lot_unique_id = str(uuid.uuid4()).replace('-', '')[:15]
            
            prod_odoo_id_value = f"MB_{prod_unique_id}"
            lot_odoo_id_value = f"MB_{lot_unique_id}"

            json_object = {
                "prod_sku": sku,
                "prod_name": row.get("Name ↗️", ""),
                "prod_odoo_id": prod_odoo_id_value,
                "category": "RMQ Probe",
                "consumption_time": None,
                "prod_lots": [
                    {
                        "lot_ldb_id": None,
                        "lot_odoo_id": lot_odoo_id_value,
                        "lot_name": row.get("LOT", ""),
                        "best_before": None,
                        "expiration_date": None,
                        "location": location,
                        "mos": [],
                        "raw_materials": []
                    }
                ]
            }
            
            # Convert to JSON string
            json_str = json.dumps([json_object], indent=2, ensure_ascii=False)
            
            # Create a download button for each file
            file_name = f"{sku}_output.json"
            st.download_button(
                label=f"📥 Download {file_name}",
                data=json_str,
                file_name=file_name,
                mime="application/json"
            )
            items_prepared += 1

        st.success(f"✅ {items_prepared} new items prepared for JSON export.")
        if items_skipped > 0:
            st.warning(f"ℹ️ {items_skipped} rows were skipped because they are already in Odoo.")
        matching_rows = data[data["Odoo"].str.strip() == "Item Not in Odoo"]
        st.write(f"{len(matching_rows)} rows match 'Items Not in Odoo'")