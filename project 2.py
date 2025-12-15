import os
import yaml
import pandas as pd
import matplotlib.pyplot as plt

# Step 1: Path to your main folder (change this to your path)
base_dir = r"C:\Users\SAMBANDAM\Downloads\data"

# Step 2: Create an empty dictionary to store all tickers’ data
all_tickers = {}

# Step 3: Loop through all folders and files
for folder in os.listdir(base_dir):
    folder_path = os.path.join(base_dir, folder)

    # Only look inside folders like 2023-10, 2024-10, etc.
    if os.path.isdir(folder_path):
        for file in os.listdir(folder_path):
            if file.endswith(".yaml"):
                file_path = os.path.join(folder_path, file)

                # 📄 Step 4: Open and read the YAML file
                with open(file_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)

                    # Step 5: Each YAML file contains a list of tickers
                    for record in data:
                        ticker = record["Ticker"]

                        # Create list for ticker if not already there
                        if ticker not in all_tickers:
                            all_tickers[ticker] = []

                        # Add this record (row of data) to that ticker’s list
                        all_tickers[ticker].append(record)

# Step 6: Save each ticker’s data into a CSV file
output_folder = "C:\Project 2"
os.makedirs(output_folder, exist_ok=True)

for ticker, records in all_tickers.items():
    df = pd.DataFrame(records)
    df.to_csv(os.path.join(output_folder, f"{ticker}.csv"), index=False)
    print(f"Saved {ticker}.csv")

print("✅ All CSVs created successfully!")

#no null values
df1.isnull().sum()

#To calculate yearly return
df1['date'] = pd.to_datetime(df1['date'], format='mixed', dayfirst=True)
df1['year'] = df1['date'].dt.year
df1 = df1.sort_values(['Ticker', 'date'])
grouped = df1.groupby(['year', 'Ticker'])
first_close = grouped.first()['close']
last_close  = grouped.last()['close']
result = pd.DataFrame({
    'First_Close': first_close,
    'Last_Close': last_close
})
result['Yearly_Return'] = (result['Last_Close'] - result['First_Close']) / result['First_Close']
result = result.reset_index()
print(result)

# Overall number of green vs. red stocks
num_green = (df1['close'] > df1['open']).sum()   # green if Close > Open
num_red   = (df1['close'] < df1['open']).sum()   # red if Close < Open

# Average price (mean of Open, Close, High, Low)
avg_price = df1[['open', 'close', 'high', 'low']].mean()

avg_price = avg_price.mean()

# Average volume
avg_volume = df1['volume'].mean()

# Create a summary DataFrame
market_summary = pd.DataFrame({
    'Metric': ['Green Stocks', 'Red Stocks', 'Average Price', 'Average Volume'],
    'Value': [num_green, num_red, avg_price, avg_volume]
})

print(market_summary)

df1['Daily_Return'] = (
    df1.groupby('Ticker')['close'].pct_change()
)

volatility = (
    df1.groupby('Ticker')['Daily_Return']
    .std()
    .reset_index(name='Volatility')
)

top_10_volatile = volatility.sort_values(
    'Volatility', ascending=False
).head(10)

plt.figure(figsize=(10,5))
plt.bar(top_10_volatile['Ticker'], top_10_volatile['Volatility'])
plt.xticks(rotation=45)
plt.title("Top 10 Most Volatile Stocks")
plt.show()

df1['Cumulative_Return'] = (
    df1.groupby('Ticker')['Daily_Return']
    .transform(lambda x: (1 + x).cumprod())
)

top_5 = (
    df1.groupby('Ticker')
    .tail(1)
    .sort_values('Cumulative_Return', ascending=False)
    .head(5)
)

for ticker in top_5['Ticker']:
    data = df1[df1['Ticker'] == ticker]
    plt.plot(data['date'], data['Cumulative_Return'], label=ticker)

plt.legend()
plt.title("Cumulative Return – Top 5 Stocks")
plt.show()

top_10_stocks = (
    df1.groupby('Ticker')['volume']
    .mean()
    .sort_values(ascending=False)
    .head(10)
    .index
)

# Create pivot table for only top 10
pivot_top10 = df1[df1['Ticker'].isin(top_10_stocks)].pivot(
    index='date',
    columns='Ticker',
    values='close'
)

corr_top10 = pivot_top10.corr()

plt.figure(figsize=(8,6))
sns.heatmap(
    corr_top10,
    annot=True,
    cmap='coolwarm',
    fmt=".2f",
    linewidths=0.5
)
plt.title("Stock Price Correlation (Top 10 Stocks)")
plt.show()

monthly_returns = (
    df1.groupby(['Ticker', 'month'])
    .apply(lambda x: (x['close'].iloc[-1] - x['close'].iloc[0]) / x['close'].iloc[0])
    .reset_index(name='Monthly_Return')
)

monthly_gainers = (
    monthly_returns.sort_values(['month','Monthly_Return'], ascending=[True, False])
    .groupby('month').head(5)
)

monthly_losers = (
    monthly_returns.sort_values(['month','Monthly_Return'], ascending=[True, True])
    .groupby('month').head(5)
)

print(monthly_gainers)
print(monthly_losers)

