import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import re

# CSV laden
df = pd.read_csv("Overview.csv")
df["Name"] = df["Name"].apply(lambda username: username.replace("_", ".").split(".")[0].capitalize())
df["Sprint1"] = df["Sprint1"].apply(lambda time: time / 3600)
df["Sprint2"] = df["Sprint2"].apply(lambda time: time / 3600)
df["Sprint3"] = df["Sprint3"].apply(lambda time: time / 3600)
df["Total"] = df["Sprint1"] + df["Sprint2"] + df["Sprint3"]
df = df.sort_values("Total", ascending=True)

# Balkendiagramm erstellen
ax = df.plot.barh(
    y=["Sprint1", "Sprint2", "Sprint3"],
    x="Name",
    stacked=True,
    legend=True
)
ax.xaxis.set_major_locator(ticker.MultipleLocator(40))
ax.xaxis.set_minor_locator(ticker.MultipleLocator(20))
plt.xlabel("Zeit (Stunden)")
plt.ylabel("Name")
plt.title("Erfasster Zeitaufwand pro Person")
plt.tight_layout()
plt.grid(axis="x")
plt.savefig('Zeitaufwand.png')
plt.show()
