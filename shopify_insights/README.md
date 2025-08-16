# Shopify Store Insights-Fetcher Backend

# Overview

The Shopify Store Insights-Fetcher is a robust Python backend service designed to fetch, analyze, and persist insights from any public Shopify store—**without using the official Shopify API**. Built with FastAPI, it provides a clean RESTful interface for extracting product, brand, and competitor data, making it ideal for market research, competitor analysis, and e-commerce intelligence.

---

## Features

- **No Shopify API Required:** Scrapes public Shopify stores directly, bypassing API rate limits and authentication.
- **Comprehensive Insights:** Fetches product listings, brand context, contact info, and more.
- **Competitor Analysis:** Bonus endpoint to discover and analyze competitor stores.
- **SQL Persistence:** All fetched data is stored in a local SQLite database for easy querying and future analysis.
- **Robust Error Handling:** Gracefully manages scraping failures, serialization issues, and edge cases.
- **Modern API:** Built with FastAPI for speed, automatic docs (Swagger UI), and easy extensibility.

---

## Project Structure

```
shopify_insights/
├── app/
│   ├── main.py            # FastAPI app, endpoints, error handling
│   ├── models.py          # Pydantic models for data structures
│   ├── services/
│   │   ├── fetcher.py     # Shopify scraping logic
│   │   ├── competitor.py  # Competitor analysis logic
│   │   └── db.py          # SQLite DB context manager
│   ├── schemas.py         # Response schemas
│   ├── config.py          # Configurations
│   └── utils.py           # Utility functions
├── shopify_insights.db    # SQLite database
├── requirements.txt       # Python dependencies
└── README.md              # Project documentation
```

---

## Quickstart

### 1. Clone the Repository

```sh
git clone <your-repo-url>
cd shopify_insights
```

### 2. Install Dependencies

```sh
pip install -r requirements.txt
```

### 3. Run the Server

```sh
python -m uvicorn app.main:app --reload
```

- The API will be available at: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Interactive docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## API Endpoints

### 1. `/fetch-insights`

- **POST**
- **Body:** `{ "store_url": "https://examplestore.com" }`
- **Returns:** Product, brand, and contact insights for the given Shopify store.

### 2. `/fetch-insights-with-competitors`

- **POST**
- **Body:** `{ "store_url": "https://examplestore.com" }`
- **Returns:** Insights for the target store **plus** a list of competitor stores and their insights.

---

## Example Request

```json
POST /fetch-insights
{
   "store_url": "https://www.tattly.com"
}
```

---

## How It Works

- **Scraping:** Uses `requests` and `BeautifulSoup` to extract data from Shopify store public endpoints and HTML.
- **Persistence:** All fetched data is saved to `shopify_insights.db` (SQLite). You can switch to MySQL with minor config changes.
- **Competitor Discovery:** Finds similar Shopify stores and fetches their insights for comparison.
- **Error Handling:** All errors are logged and returned in a user-friendly format.

---

## Customization

- **Switch to MySQL:** Update `app/services/db.py` and `config.py` for MySQL connection.
- **Extend Models:** Add new fields to `models.py` and update scraping logic in `fetcher.py`.
- **Add Endpoints:** Define new routes in `main.py` as needed.

---

## Requirements

- Python 3.8+
- See `requirements.txt` for all dependencies

---

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## License

This project is licensed under the MIT License.

---

## Acknowledgements

- [FastAPI](https://fastapi.tiangolo.com/)
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/)
- [requests](https://docs.python-requests.org/)

---

## Contact

For questions or support, please open an issue or contact the maintainer.
