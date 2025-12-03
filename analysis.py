print(">>> STARTING SCRIPT <<<")

import pandas as pd
import matplotlib.pyplot as plt
import os

file_path = "Data Analyst Exercise (1) (1).xlsx"   

print("Loading Excel file...")
def find_header_row(df):
    for i in range(10):  # check first 10 rows
        row = df.iloc[i].astype(str).str.lower()
        if ("country name" in row.values) and ("country code" in row.values):
            return i
    return None

print("Detecting header row for GDP...")
raw_gdp = pd.read_excel(file_path, sheet_name="GDP_WorldBank", header=None)
gdp_header_row = find_header_row(raw_gdp)
print("GDP Header row found at:", gdp_header_row)

print("Detecting header row for Population...")
raw_pop = pd.read_excel(file_path, sheet_name="Population_WorldBank", header=None)
pop_header_row = find_header_row(raw_pop)
print("Population Header row found at:", pop_header_row)

# Load again with correct header row
gdp = pd.read_excel(file_path, sheet_name="GDP_WorldBank", header=gdp_header_row)
pop = pd.read_excel(file_path, sheet_name="Population_WorldBank", header=pop_header_row)
print("Loaded successfully.\n")
print("GDP Columns:", gdp.columns.tolist())
print("POP Columns:", pop.columns.tolist())

print("Cleaning data...")
gdp = gdp.dropna(axis=1, how='all')
pop = pop.dropna(axis=1, how='all')
gdp = gdp.dropna(subset=["Country Name"])
pop = pop.dropna(subset=["Country Name"])
print("Cleaning done.\n")

print("Transforming GDP (wide → long)...")
gdp_long = gdp.melt(
    id_vars=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
    var_name="Year",
    value_name="GDP"
)
print("Transforming Population (wide → long)...")
pop_long = pop.melt(
    id_vars=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
    var_name="Year",
    value_name="Population"
)
print("Transformation done.\n")

print("Converting Year to numeric...")
gdp_long["Year"] = pd.to_numeric(gdp_long["Year"], errors="coerce")
pop_long["Year"] = pd.to_numeric(pop_long["Year"], errors="coerce")
gdp_long = gdp_long[gdp_long["Year"] > 1950]
pop_long = pop_long[pop_long["Year"] > 1950]
print("Year cleaned.\n")

print("Merging GDP and Population...")
df = pd.merge(
    gdp_long,
    pop_long[["Country Code", "Year", "Population"]],
    on=["Country Code", "Year"],
    how="inner"
)
print("Merge complete.\n")

print("Calculating GDP per capita...")
df["GDP_per_capita"] = df["GDP"] / df["Population"]
print("Calculation done.\n")

print("Saving cleaned data to Excel...")
output_path = "cleaned_galytix_output.xlsx"
with pd.ExcelWriter(output_path) as writer:
    gdp_long.to_excel(writer, sheet_name="Cleaned_GDP", index=False)
    pop_long.to_excel(writer, sheet_name="Cleaned_Population", index=False)
    df.to_excel(writer, sheet_name="Merged_Final", index=False)
print(f"Cleaned data saved to: {output_path}\n")

print("Generating visualizations...")
latest_year = df["Year"].max()
df_latest = df[df["Year"] == latest_year]
top10 = df_latest.sort_values(by="GDP", ascending=False).head(10)

plt.figure(figsize=(12, 6))
plt.bar(top10["Country Name"], top10["GDP"])
plt.xticks(rotation=45, ha='right')
plt.ylabel("GDP (current USD)")
plt.title(f"Top 10 Countries by GDP — {latest_year}")
plt.tight_layout()
plt.savefig("top10_gdp.png")
plt.close()

india = df[df["Country Name"] == "India"]
if not india.empty:
    plt.figure(figsize=(10, 5))
    plt.plot(india["Year"], india["GDP"])
    plt.xlabel("Year")
    plt.ylabel("GDP")
    plt.title("GDP Trend of India")
    plt.tight_layout()
    plt.savefig("india_gdp_trend.png")
    plt.close()

print("Plots saved:")
print(" top10_gdp.png")
print(" india_gdp_trend.png\n")

print(">>> ALL STEPS COMPLETED SUCCESSFULLY <<<")
