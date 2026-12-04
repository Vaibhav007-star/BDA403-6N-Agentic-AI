# Individual Learning Reflection — Lab 3

**Student Name:** Vaibhav  
**Registration Number:** 24215227  
**Project:** Crop Yield & Soil Nutrient Analytics API (`Lab03-FastAPI-DataScience`)

---

### 1. Why did you select this particular application?
I selected an **agricultural data science** application—specifically **Crop Yield & Soil Nutrient Analytics**—because agriculture is a high-impact domain where data-driven decisions directly improve productivity and resource efficiency. Rather than using a generic textbook example, modeling soil nutrients (N, P, K), pH, rainfall, and yield per hectare made the API practical and meaningful to design.

### 2. How does your API address a data science problem?
Field agricultural data is often raw and scattered across spreadsheets, making it hard to spot nutrient deficiencies, compare regional productivity, or catch anomalous weather/yield readings. My API turns a static CSV dataset into an interactive analytical service that computes normalized productivity (`yield_per_hectare`), summarizes crop performance across seasons and regions, scores soil suitability, and flags statistical outliers automatically.

### 3. What custom actions did you implement?
I implemented three data science custom actions using **Pandas** and **FastAPI**:
1. **`POST /actions/yield-summary`**: Aggregates `yield_per_hectare` by `crop`, `season`, or `region`, computing `count`, `mean`, `median`, `min`, `max`, and `std`, and highlights the top-performing group.
2. **`POST /actions/soil-health-check`**: Evaluates user-supplied Nitrogen, Phosphorus, Potassium, and soil pH values against crop-specific agronomic thresholds, computes a `0–100` suitability score, and generates targeted recommendations.
3. **`POST /actions/detect-outliers`**: Applies the Interquartile Range (IQR) statistical method (`Q1 - 1.5*IQR`, `Q3 + 1.5*IQR`) to detect anomalous field observations such as extreme rainfall events.

### 4. What is the significance of the OpenAPI specification?
The OpenAPI specification (`openapi.json`) provides a standardized, machine-readable contract describing every endpoint, HTTP method, request body schema, validation constraint, and response format. Because FastAPI generates it automatically from Python type hints and Pydantic models, tools like **Swagger UI (`/docs`)** and **ReDoc (`/redoc`)** can render interactive documentation and let users test the API directly in the browser without writing client code first.

### 5. What challenges did you encounter, and how did you resolve them?
- **Normalizing yield across different farm sizes:** Comparing raw `yield_tonnes` across farms of different sizes is misleading. I resolved this by computing a derived `yield_per_hectare` metric inside `load_dataset()` so all descriptive statistics and outlier checks compare productivity fairly.
- **Input validation for domain constraints:** Soil pH cannot exceed `0–14` and area cannot be zero or negative. I used Pydantic `Field` constraints (`ge=0.0, le=14.0`, `gt=0`) and `Literal` types so invalid requests fail cleanly with `422 Unprocessable Entity` before reaching the Pandas logic.

### 6. What improvements would you make in the future?
- Integrate a trained **machine learning model** (e.g., Random Forest or XGBoost) to predict expected crop yield from soil and weather inputs.
- Replace CSV storage with a lightweight **SQLite / PostgreSQL** database for concurrent writes.
- Add **CSV file upload** (`UploadFile`) so users can run yield summaries and IQR outlier detection on their own agricultural datasets.
