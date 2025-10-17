import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error
df = pd.read_csv('year_sales.csv')
df['Year'] = pd.to_datetime(df['Year'])
df.set_index('Year', inplace=True)
def check_stationarity(series):
    result = adfuller(series)
    print('ADF Statistic:', result[0])
    print('p-value:', result[1])
    print('Critical values:')
    for key, value in result[4].items():
        print('\t%s: %.3f' % (key, value))
    return result[1]
print("Checking stationarity of the series:")
p_value = check_stationarity(df['Sales'])
if p_value > 0.05:
    print("\nSeries is not stationary, applying differencing...")
    df['Sales_diff'] = df['Sales'].diff()
    df_diff = df.dropna()
    print("\nChecking stationarity after differencing:")
    check_stationarity(df_diff['Sales_diff'])
else:
    print("\nSeries is stationary")
train_size = int(len(df) * 0.8)
train = df[:train_size]
test = df[train_size:]
print("\nFitting ARIMA model...")
model = ARIMA(train['Sales'], order=(1, 1, 1))
model_fit = model_fit = model.fit()
predictions = model_fit.forecast(steps=len(test))
predictions = pd.Series(predictions, index=test.index)
rmse = np.sqrt(mean_squared_error(test['Sales'], predictions))
print(f'\nRoot Mean Square Error: {rmse:.2f}')
plt.figure(figsize=(15, 10))
plt.subplot(2, 1, 1)
plt.plot(train.index, train['Sales'], label='Training Data', color='blue')
plt.plot(test.index, test['Sales'], label='Test Data', color='green')
plt.plot(predictions.index, predictions, label=f'Predictions (RMSE: {rmse:.2f})', 
         color='red', linestyle='--')
pred_conf = model_fit.get_forecast(len(test))
conf_int = pred_conf.conf_int()
plt.fill_between(test.index,
                 conf_int.iloc[:, 0],
                 conf_int.iloc[:, 1],
                 color='red',
                 alpha=0.1,
                 label='95% Confidence Interval')
plt.title('Time Series Analysis: Sales Forecast', fontsize=14)
plt.xlabel('Year')
plt.ylabel('Sales')
plt.legend()
plt.grid(True)
plt.subplot(2, 1, 2)
residuals = test['Sales'] - predictions
plt.plot(test.index, residuals, label='Residuals', color='purple')
plt.axhline(y=0, color='r', linestyle='--')
plt.title('Residual Plot', fontsize=14)
plt.xlabel('Year')
plt.ylabel('Residual Value')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('time_series_analysis.png', dpi=300, bbox_inches='tight')
plt.close()
print("\nModel Summary:")
print(model_fit.summary())
mae = np.mean(np.abs(residuals))
mape = np.mean(np.abs(residuals / test['Sales'])) * 100
print("\nError Metrics:")
print(f"Mean Absolute Error (MAE): {mae:.2f}")
print(f"Mean Absolute Percentage Error (MAPE): {mape:.2f}%")
print(f"Root Mean Square Error (RMSE): {rmse:.2f}")