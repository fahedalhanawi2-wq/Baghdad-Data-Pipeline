import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# 1. Load the Data
# We tell Python: "Read the CSV, and treat the 'time' column as actual clock time, not just text."
df = pd.read_csv("baghdad_weather.csv")
df['time'] = pd.to_datetime(df['time'])
df = df.drop_duplicates(subset='time').sort_values('time')

# 2. Summarise each day
# The robot saves one reading per run, so a single line of every reading gets noisy after months.
# Group the readings by calendar day: the coldest, the average and the hottest reading of each day.
daily = df.set_index('time')['temperature'].resample('D').agg(['min', 'mean', 'max']).dropna()
trend = daily['mean'].rolling(7, min_periods=3).mean()  # 7-day average to show the season

# 3. Setup the "Canvas"
fig, ax = plt.subplots(figsize=(12, 6))  # 12 inches wide, 6 inches tall

# 4. Draw: the daily range as a shaded band, the 7-day average as a line
ax.fill_between(daily.index, daily['min'], daily['max'], color='#f4a261', alpha=0.35, label='Daily range (min to max reading)')
ax.plot(trend.index, trend, color='#c0392b', linewidth=2.5, label='7-day average')

# Mark the hottest reading in the whole dataset
hottest = df.loc[df['temperature'].idxmax()]
ax.annotate(f"{hottest['temperature']:.1f}°C\n{hottest['time']:%d %b %H:%M}",
            xy=(hottest['time'], hottest['temperature']), xytext=(28, -4), textcoords='offset points',
            ha='left', va='center', fontsize=9, arrowprops=dict(arrowstyle='-', color='#555'))
ax.set_ylim(top=hottest['temperature'] + 4)  # headroom so the label never touches the title

# 5. Add Labels (The "Why")
ax.set_title(f"Baghdad temperature, {df['time'].min():%d %b %Y} to {df['time'].max():%d %b %Y}"
             f"  ({len(df):,} automated readings)", fontsize=13, fontweight='bold')
ax.set_ylabel("Temperature (°C)")
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
ax.grid(True, linestyle='--', alpha=0.4)  # Add a grid so it looks professional
ax.legend(loc='upper left')
ax.text(1.0, -0.08, "Source: Open-Meteo current-weather API, collected hourly by GitHub Actions",
        transform=ax.transAxes, ha='right', fontsize=8, color='#666')
fig.tight_layout()

# 6. Save the Painting
fig.savefig("weather_graph.png", dpi=150)
print("✅ Graph saved as 'weather_graph.png'")
print(f"   {len(df):,} readings, {len(daily)} days, hottest {hottest['temperature']}°C on {hottest['time']:%d %b %Y}")
