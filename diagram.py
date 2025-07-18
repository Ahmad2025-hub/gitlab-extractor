import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import os
import sys

# Verify that the input CSV file exists and is not empty
if not os.path.exists("Overview.csv") or os.path.getsize("Overview.csv") == 0:
    print("Error: 'Overview.csv' not found or is empty.")
    sys.exit(1)

# Load CSV
df = pd.read_csv("Overview.csv")

# Ensure all required columns are present
required_columns = {"Name", "Sprint1", "Sprint2", "Sprint3"}
if not required_columns.issubset(df.columns):
    print(
        f"Error: 'Overview.csv' does not contain all required columns: {required_columns}"
    )
    sys.exit(1)

# Normalize usernames by replacing underscores and capitalizing first names
df["Name"] = df["Name"].apply(
    lambda username: username.replace("_", ".").split(".")[0].capitalize()
)

# Convert time values from seconds to hours for each sprint column
for sprint in ["Sprint1", "Sprint2", "Sprint3"]:
    df[sprint] = df[sprint].apply(lambda time: time / 3600)

# Compute the total time tracked by each person and sort the data by total time
df["Total"] = df["Sprint1"] + df["Sprint2"] + df["Sprint3"]
df = df.sort_values("Total", ascending=True)

if df["Total"].sum() == 0:
    print("Warning: No time tracked, diagram will not be created.")
    sys.exit(0)

# Custom colors
colors = ["#BCDCC4", "#54A066", "#23242F"]

# Create horizontal stacked bar chart
ax = df.plot.barh(
    y=["Sprint1", "Sprint2", "Sprint3"],
    x="Name",
    stacked=True,
    legend=True,
    color=colors,
)
ax.xaxis.set_major_locator(ticker.MultipleLocator(40))
ax.xaxis.set_minor_locator(ticker.MultipleLocator(20))
plt.xlabel("Zeit (Stunden)")
plt.title("Erfasster Zeitaufwand pro Person")
plt.tight_layout()
plt.grid(axis="x")
plt.savefig("Projektabrechnung/Zeitaufwand.png")
plt.show()
