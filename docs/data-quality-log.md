# Data quality log

I checked the raw orders file first before calculating any answers. Raw orders had 340,249 rows. This log shows what I found, what I changed and the row counts before and after.

## Issues found

| Issue | Rows affected | What I did | Before | After |
|---|---:|---|---:|---:|
| Duplicate order rows | 3,702 duplicate rows | Kept one row for each order_id. Only 1,133 were fully exact duplicates. The other copies had a different city spelling or time format, but the order details were the same after fixing city and time. | 340,249 rows | 336,547 rows |
| Test orders | 917 rows | Removed all test orders. All of them were for customer C_TEST_QA and GMV was Rs 1. 886 were delivered and 31 were cancelled. 17 test rows were also duplicate copies, so 900 test rows were removed after duplicate removal. | 336,547 rows | 335,647 rows |
| City spellings | 102,359 rows had a non-standard city name | Mapped 13 raw city values to 4 cities. Bangalore and BLR became Bengaluru. Bombay became Mumbai. Gurgaon became Gurugram. Hyd became Hyderabad. I also removed extra spaces in names like "bengaluru ". | 13 city values | 4 cities |
| UTC and IST time mixed | 102,224 rows | All legacy_pos rows had UTC time ending with Z. I converted those rows to IST by adding 5 hours 30 minutes. App rows were already in IST. This matters because night starts at midnight. | 102,224 UTC rows | 0 UTC rows in cleaned data |
| Refunds as negative rows | 10,128 raw refund rows, 10,005 after duplicate removal | Refund order_id ends with -R, for example O123-R. I removed -R and joined the refund to the original delivered order. Every refund matched an original order. | 10,128 refund rows | 10,005 refund rows |
| Refund time trap | All 10,005 clean refund rows | Every refund row time was exactly 6 hours after the original order. If I used the refund row time, night refunds would look like morning day refunds. So I counted a refund with the original order city, night/day group and launch date. | Refund time used | Original order time used |
| Cancelled orders | 8,661 clean cancelled rows | Kept them out of delivered order answers. The brief says answers are on delivered orders. | 335,647 clean rows | 316,981 delivered rows |
| Missing delivered minutes | 18,921 raw rows | All missing values were in cancelled or refunded rows. Delivered rows had no missing delivered minutes, so on-time percentage could be calculated for all delivered orders. | 18,921 missing | 0 missing in delivered rows |
| Promo code missing | 280,899 raw rows | Left it as missing. It only means no promo code was used. Discount amount was already given in the discount column. | 280,899 missing | No change |

## Row count check

- Raw rows: 340,249
- After removing 3,702 duplicate rows: 336,547
- After removing 900 remaining test rows: 335,647
- Clean delivered orders: 316,981
- Clean refund rows: 10,005
- Clean cancelled rows: 8,661

316,981 + 10,005 + 8,661 = 335,647, so the row count matches.

## Refund rule I used

I counted every refund with its original order. This means the refund uses the original order city, night or day group and launch date. I used the same rule in the notebook, SQL file and report so the numbers match everywhere.

This choice changes net GMV since launch by Rs 13,216 compared with using the refund row date. The reason is that some refunds were recorded after launch for orders placed before launch. I did not count those refunds in since-launch net GMV because the original order was before launch.
