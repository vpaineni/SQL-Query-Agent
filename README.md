# SQL Query Agent

SQL Query Agent is a Streamlit application that converts natural-language questions into schema-aware PostgreSQL queries. It generates and explains both read and write queries while restricting database execution to validated, read-only SQL.

Users can work with the connected sample PostgreSQL database or upload their own PostgreSQL schema for query generation and exploration.

**Repository:** [vpaineni/SQL-Query-Agent](https://github.com/vpaineni/SQL-Query-Agent)

**Website:** [SQL Query Agent](https://sql-queryagent-vpaineni.streamlit.app/)

## Features

### Query Workspace

- Generate PostgreSQL from natural-language questions.
- Format generated SQL for readability.
- Validate SQL using SQLGlot.
- Classify read, write, and invalid queries.
- Explain generated queries in plain English.
- Execute validated read-only queries.
- Display query results and download them as CSV.
- Generate write queries for review without executing them.
- Upload or paste custom PostgreSQL schemas.
- Disable execution for queries generated from custom schemas.

### Schema Explorer

- View tables, columns, data types, keys, and constraints.
- Explore table relationships through a static relationship graph.
- Inspect normalized PostgreSQL DDL.
- Generate an AI schema summary on demand.
- Generate suggested natural-language questions on demand.
- Explore either the connected database or an uploaded schema.

### Learn SQL

- Review PostgreSQL fundamentals.
- Browse SELECT, INSERT, UPDATE, and DELETE references.
- Learn common patterns such as joins, aggregation, CTEs, and window functions.
- Use a PostgreSQL cheat sheet.
- Send practice questions directly to the Query Workspace.
- Learn how to write more effective prompts for SQL generation.

### Session History

- Store up to 50 generated queries for the current session.
- Search and filter previous queries.
- View SQL, explanations, validation status, and execution results.
- Reuse previous questions and schemas.
- Download generated queries as `.sql` files.
- Delete individual entries or clear the session history.
- Store up to 100 result rows per history entry.

## Query Safety

The application uses a full SQL parser instead of regex-based validation.

- SQL is parsed and classified with SQLGlot.
- Only validated read-only statements can be executed.
- Write and DDL statements can be generated but cannot be executed.
- Queries generated from uploaded schemas cannot be executed.
- Database execution uses a read-only PostgreSQL transaction.
- Uploaded schemas are treated as metadata and are never connected automatically.

## Gemini Model Chain

The application tries the configured Gemini models in this order:

1. `gemini-3.5-flash`
2. `gemini-3.1-flash-lite`
3. `gemini-2.5-flash-lite`

The next model is attempted when the previous model returns an HTTP `429` rate-limit response.

## Technology Stack

- Python 3.12
- Streamlit
- PostgreSQL
- Google Gemini API
- SQLGlot
- Psycopg 2
- Pandas

## Project Structure

```text
SQL-Query-Agent/
├── app.py
├── app_config.py
├── app_state.py
├── app_style.py
├── database_conn.py
├── history_manager.py
├── llm_service.py
├── prompt_builder.py
├── ui_components.py
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── navigation-logo-dark.png
│   ├── favicon-dark-64.png
│   └── favicon-dark-256.png
├── pages/
│   ├── query_workspace.py
│   ├── schema_explorer.py
│   ├── learn_sql.py
│   └── history.py
├── schema/
│   ├── schema_input.py
│   ├── schema_loader.py
│   ├── schema_models.py
│   └── schema_uploader.py
├── sql_tools/
│   ├── sql_executor.py
│   ├── sql_explainer.py
│   └── sql_validator.py
└── Example/
    └── example_schema.sql
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/vpaineni/SQL-Query-Agent.git
cd SQL-Query-Agent
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure local settings

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=your_postgresql_connection_string
GEMINI_MODEL=gemini-3.5-flash
GEMINI_FALLBACK_MODEL=gemini-3.1-flash-lite
GEMINI_SECOND_FALLBACK_MODEL=gemini-2.5-flash-lite
```

The application reads settings in this order:

1. Streamlit secrets
2. Environment variables or `.env`
3. Built-in model defaults where applicable

Never commit `.env` or `.streamlit/secrets.toml`.

### 5. Run the application

```bash
streamlit run app.py
```

## Deploying on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Create an application from [vpaineni/SQL-Query-Agent](https://github.com/vpaineni/SQL-Query-Agent).
3. Select `app.py` as the entrypoint.
4. Select Python 3.12.
5. Open **Advanced settings** and add the following root-level secrets:

```toml
GEMINI_API_KEY = "your-gemini-api-key"
DATABASE_URL = "your-postgresql-connection-string"
GEMINI_MODEL = "gemini-3.5-flash"
GEMINI_FALLBACK_MODEL = "gemini-3.1-flash-lite"
GEMINI_SECOND_FALLBACK_MODEL = "gemini-2.5-flash-lite"
```

6. Deploy the application.

## Database Requirements

The configured database must be PostgreSQL and accessible from the deployment environment.

For safer deployment, use a database account with read-only permissions. The application also enforces read-only execution at the SQL-validation and transaction levels.

## Custom Schemas

Custom schemas can be uploaded as SQL files or pasted into the application.

- Only schema SQL is accepted.
- Uploaded DDL is parsed with SQLGlot.
- Custom schemas can be explored and used for SQL generation.
- Generated queries cannot be executed because an uploaded schema is not automatically connected to a database.

## Session Data

Query history is stored only in Streamlit session state.

- It is not written to PostgreSQL.
- It is not saved to disk.
- It is cleared when the session ends or the user clears it manually.

## Security Notes

- Never commit API keys or database credentials.
- Rotate any credential that may have been exposed.
- Use a read-only PostgreSQL account in production.
- Review generated write queries before using them outside the application.
- Treat AI-generated SQL as assisted output that should be validated before production use.
