# Inside_Airbnb-Trends-and-Patterns

# AIRBNB DATA ANALYSIS

## 1. Description
This project performs Exploratory Data Analysis (EDA) on Airbnb listings in New York City. It studies listing distribution, neighbourhoods, room types, prices, availability, host activity, customer reviews and ratings. The analysis was carried out in Python using Jupyter Notebook. After cleaning and preprocessing, the dataset was exported as Airbnb_New.csv for further use in an interactive Streamlit dashboard.

## 2. Objectives
•	Understand the structure and important attributes of the Airbnb listings dataset.
•	Remove duplicate records and handle missing values, inconsistent categories and incorrect data types.
•	Analyse listings across neighbourhood groups and individual neighbourhoods.
•	Compare average prices across neighbourhoods and room types.
•	Study listing availability and monthly/yearly patterns using review dates.
•	Identify hosts with many listings and compare verified and unconfirmed host groups.
•	Understand customer preferences through room-type counts and neighbourhood review activity.
•	Examine review counts, review ratings and their relationships with price and other listing features.
•	Identify unusually high or low prices and prepare a cleaned dataset for dashboard use.

## 3. Dataset Features
Dataset: Airbnb_Open_Data.csv (New York City Airbnb listings). The project report describes the original dataset as containing approximately 102,599 records and 26 columns.
•	Listing and host details: id, name, host_id, host_name, host_identity_verified, calculated_host_listings_count.
•	Location details: neighbourhood_group, neighbourhood, country, country_code.
•	Property details: room_type, minimum_nights, cancellation_policy, instant_bookable.
•	Pricing details: price, service_fee.
•	Guest engagement: number_of_reviews, review_rate_number, last_review.
•	Availability: availability_365.
•	Derived features created for analysis: last_review_month, last_review_year and availability_category.
## 4. Analysis Findings
The notebook performed the following analyses. The numerical results below are the saved outputs from the notebook execution, not live Airbnb market statistics.

### 4.1 Listing Distribution Analysis
Listings were counted by neighbourhood group and neighbourhood. Room types were also compared across neighbourhood groups.
•	Neighbourhood-group listing counts: Manhattan 26,369; Brooklyn 24,454; Queens 8,043; Bronx 1,657; Staten Island 549.
•	Top neighbourhoods by listing count: Bedford-Stuyvesant 4,652; Williamsburg 4,508; Harlem 3,183; Bushwick 2,935; Hell's Kitchen 2,562.
•	Manhattan and Brooklyn had the largest listing counts in the saved output.
### 4.2 Pricing Analysis
Average prices were calculated by neighbourhood to identify higher- and lower-priced areas. The top 10 and bottom 10 neighbourhoods were compared. Room-type price statistics and a correlation heatmap were also examined.
•	Average price by room type: Entire home/apt about $623.10; Hotel room about $633.35; Private room about $624.48; Shared room about $618.19.
•	Examples among the highest average-price neighbourhoods were New Dorp (about $1,046), Chelsea, Staten Island (about $1,042) and Fort Wadsworth (about $1,024).
•	The heatmap explored relationships among price, review rating, host listing count and availability.
### 4.3 Availability Trends
The availability_365 field was grouped into low, moderate, high and very high availability categories. Month and year were extracted from last_review to explore time-based patterns. Review years 2040 and 2058 were excluded from date-trend analysis as implausible future dates.
The saved city-level Manhattan summary showed average availability of about 155.01 days.
### 4.4 Host Analysis
The analysis identified hosts with the highest calculated listing counts, compared average review ratings and prices for verified and unconfirmed hosts, and examined review counts and ratings by host and room type.
•	Average review rating: verified hosts 3.305; unconfirmed hosts 3.297.
•	Average price: verified hosts about $621.93; unconfirmed hosts about $625.28.
•	The difference in average ratings between verified and unconfirmed hosts was small.
### 4.5 Customer Preferences and Reviews
Room-type frequency counts were used to identify common property types, and neighbourhoods with the highest total reviews were identified. The analysis also explored relationships between review activity/ratings and minimum nights, availability and price.
•	Room-type counts: Entire home/apt 32,754; Private room 26,937; Shared room 1,326; Hotel room 79.
•	Average ratings by room type: Hotel room 3.54; Shared room 3.35; Private room 3.31; Entire home/apt 3.29.
•	Manhattan's saved summary showed 575,601 total reviews.
•	Review counts were used as an indicator of customer engagement, not as confirmed booking counts.
### 4.6 Anomaly and Outlier Analysis
A box plot was used to inspect listing-price distribution and identify unusually high or low prices. Neighbourhood-level mean prices and standard deviations were calculated to highlight unusual price levels and variation. Very high neighbourhood averages should be interpreted carefully, particularly when the number of listings is small.
### 4.7 City-Level Summary Example
The saved Manhattan summary contained 26,368 listings, 6,505 hosts, an average listing price of about $621.27, average availability of about 155.01 days and 575,601 total reviews. The listing count differs slightly from the neighbourhood-group table in the saved notebook output; both figures are retained as reported.

## 5. Conclusion
The project shows how raw Airbnb listing data can be converted into useful information through data cleaning, exploratory analysis and visualisation. In the saved notebook results, Manhattan and Brooklyn had the highest listing counts, while entire homes/apartments and private rooms were the most common property types. Prices varied across neighbourhoods and room types, and some neighbourhoods showed unusually high average prices. Verified and unconfirmed hosts had very similar average review ratings. Availability, review counts and ratings provided additional ways to compare listings, hosts and locations. The cleaned Airbnb_New.csv dataset provides a consistent starting point for an interactive Streamlit dashboard.
