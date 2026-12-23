| Claim | Result | What the source returned |
|---|---|---|
| The ONS Beta API serves series EAFU | FAIL | HTTP 404: nothing at this address. `"No API is defined for GET /timeseries/EAFU/data"` |
| The ONS website serves series EAFU as JSON | PASS | description.cdid = 'EAFU' |
| ONS EAFU is a clothing and footwear volume series | FAIL | title does not contain '(vol'. `RSI:textiles, clothing & footwear (val nsa):All Business Index` |
| ONS has a retail series EAFP | FAIL | HTTP 404: nothing at this address. `Page not found - Office for National Statistics` |
| FRED GBRPRCNTO01IXOBSAM is UK PPI non-food | FAIL | title does not contain 'Producer Price'. `Production, Sales, Work Started and Orders: Production Volume: Economic Activity: Construction for United King` |
| FRED GBRPRCNTO01IXOBSAM is UK construction production | PASS | title matches |
| FRED CPIAUCSL downloads as CSV without a key | PASS | column is there |
| The FRED API returns CPIAUCSL observations | CANNOT CHECK | HTTP 400: the source wants a key or a login. `{"error_code":400,"error_message":"Bad Request. Variable api_key is not set. Read https:\/\/fred.stlouisfed.or` |
| Open-Meteo archive accepts windgusts_10m_max | PASS | key is there |
| Open-Meteo archive also accepts wind_gusts_10m_max | PASS | key is there |
| Open-Meteo archive accepts wind_gust_max_10m (planted wrong on purpose) | FAIL | HTTP 400: the source rejects this request. `{"error":true,"reason":"Invalid value: Cannot initialize ForecastVariableDaily from invalid String value wind_` |
| GOV.UK bank holidays JSON has england-and-wales.events | PASS | key is there |
| The Nationwide house price index is at /about/house-price-index | FAIL | HTTP 404: nothing at this address. `Page not found \| Nationwide` |
| The Nationwide house price index is at /house-price-index | PASS | HTTP 200 |
| DESNZ weekly fuel prices are at the oil-and-petroleum-products page | PASS | HTTP 200; redirected, update the address |
