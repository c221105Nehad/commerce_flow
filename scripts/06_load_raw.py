
import argparse
import csv
import hashlib
import os

from getpass import getpass
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import sql


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3000,
    "dbname": "commerceflow_db",
    "connect_timeout": 10,
}


# Each source file maps to one raw PostgreSQL table.
# Column order must match the original CSV headers.

SOURCES = {

    "customers": (
        "olist_customers_dataset.csv",
        (
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state",
        ),
    ),

    "geolocation": (
        "olist_geolocation_dataset.csv",
        (
            "geolocation_zip_code_prefix",
            "geolocation_lat",
            "geolocation_lng",
            "geolocation_city",
            "geolocation_state",
        ),
    ),

    "order_items": (
        "olist_order_items_dataset.csv",
        (
            "order_id",
            "order_item_id",
            "product_id",
            "seller_id",
            "shipping_limit_date",
            "price",
            "freight_value",
        ),
    ),

    "payments": (
        "olist_order_payments_dataset.csv",
        (
            "order_id",
            "payment_sequential",
            "payment_type",
            "payment_installments",
            "payment_value",
        ),
    ),

    "reviews": (
        "olist_order_reviews_dataset.csv",
        (
            "review_id",
            "order_id",
            "review_score",
            "review_comment_title",
            "review_comment_message",
            "review_creation_date",
            "review_answer_timestamp",
        ),
    ),

    "orders": (
        "olist_orders_dataset.csv",
        (
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ),
    ),

    "products": (
        "olist_products_dataset.csv",
        (
            "product_id",
            "product_category_name",
            "product_name_lenght",
            "product_description_lenght",
            "product_photos_qty",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
        ),
    ),

    "sellers": (
        "olist_sellers_dataset.csv",
        (
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state",
        ),
    ),

    "category_translation": (
        "product_category_name_translation.csv",
        (
            "product_category_name",
            "product_category_name_english",
        ),
    ),
}


# =====================================================
# 2. SOURCE FILE CHECKSUM
# =====================================================

def calculate_checksum(file_path: Path) -> str:
    """Calculate SHA-256 checksum without loading the file into memory."""

    hasher = hashlib.sha256()

    with file_path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            hasher.update(chunk)

    return hasher.hexdigest()


# =====================================================
# 3. CHECK WHETHER FILE WAS ALREADY INGESTED
# =====================================================

def already_ingested(
    conn,
    filename: str,
    checksum: str
) -> bool:

    with conn.cursor() as cur:

        cur.execute(
            """
            SELECT 1
            FROM raw.ingestion_batches
            WHERE source_file = %s
              AND source_checksum_sha256 = %s
              AND status = 'completed'
            LIMIT 1;
            """,
            (filename, checksum),
        )

        result = cur.fetchone() is not None

    conn.commit()

    return result


# =====================================================
# 4. CREATE BATCH RECORD
# =====================================================

def create_batch(
    conn,
    batch_id,
    filename,
    relative_path,
    checksum
):

    with conn.cursor() as cur:

        cur.execute(
            """
            INSERT INTO raw.ingestion_batches (
                batch_id,
                source_file,
                source_path,
                source_checksum_sha256,
                status
            )
            VALUES (%s, %s, %s, %s, 'started');
            """,
            (
                batch_id,
                filename,
                relative_path,
                checksum,
            ),
        )

    conn.commit()


# =====================================================
# 5. LOAD ONE CSV FILE
# =====================================================

def load_file(
    conn,
    table_name: str,
    filename: str,
    columns: tuple
):

    file_path = RAW_DIR / filename

    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    print("\n" + "=" * 65)
    print(f"INGESTING: {filename}")
    print(f"TARGET: raw.{table_name}")

    # Calculate file checksum.
    checksum = calculate_checksum(file_path)

    # Avoid accidental duplicate loading.
    if already_ingested(conn, filename, checksum):

        print("SKIPPED: This exact file was already ingested successfully.")
        return 0

    batch_id = uuid4()

    relative_path = file_path.relative_to(
        PROJECT_ROOT
    ).as_posix()

    # Register the batch before loading.
    create_batch(
        conn,
        batch_id,
        filename,
        relative_path,
        checksum,
    )

    rows_read = 0

    try:

        # All source records and successful batch
        # status update commit together.
        with conn.transaction():

            with file_path.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:

                reader = csv.DictReader(
                    file,
                    restkey="_extra_fields",
                    restval=None,
                )

                # Validate the source structure.
                if reader.fieldnames != list(columns):

                    raise ValueError(
                        f"CSV header mismatch in {filename}.\n"
                        f"Expected: {list(columns)}\n"
                        f"Received: {reader.fieldnames}"
                    )

                copy_columns = [
                    *columns,
                    "_batch_id",
                    "_source_file",
                    "_source_row_number",
                ]

                copy_query = sql.SQL(
                    "COPY {} ({}) FROM STDIN"
                ).format(
                    sql.Identifier("raw", table_name),
                    sql.SQL(", ").join(
                        sql.Identifier(column)
                        for column in copy_columns
                    ),
                )

                with conn.cursor() as cur:

                    with cur.copy(copy_query) as copy:

                        for row_number, row in enumerate(
                            reader,
                            start=1
                        ):

                            # Reject malformed rows with extra fields.
                            if row.get("_extra_fields") is not None:

                                raise ValueError(
                                    f"Unexpected extra fields in "
                                    f"{filename}, row {row_number}"
                                )

                            # Reject records with structurally
                            # missing trailing columns.
                            if any(
                                row.get(column) is None
                                for column in columns
                            ):

                                raise ValueError(
                                    f"Missing CSV fields in "
                                    f"{filename}, row {row_number}"
                                )

                            # Preserve non-empty source strings.
                            # Convert empty CSV cells into SQL NULL.
                            values = [
                                None if row[column] == ""
                                else row[column]
                                for column in columns
                            ]

                            # Append ingestion metadata.
                            values.extend([
                                batch_id,
                                filename,
                                row_number,
                            ])

                            copy.write_row(values)

                            rows_read += 1

                    # Update batch status inside the same transaction
                    # as the source records.
                    cur.execute(
                        """
                        UPDATE raw.ingestion_batches
                        SET
                            status = 'completed',
                            rows_read = %s,
                            rows_loaded = %s,
                            completed_at = CURRENT_TIMESTAMP
                        WHERE batch_id = %s;
                        """,
                        (
                            rows_read,
                            rows_read,
                            batch_id,
                        ),
                    )

        print(f"STATUS: COMPLETED")
        print(f"BATCH ID: {batch_id}")
        print(f"ROWS LOADED: {rows_read:,}")

        return rows_read

    except Exception as exc:

        # The COPY transaction is rolled back if loading fails.
        # Record the failure in a separate transaction.
        with conn.transaction():

            with conn.cursor() as cur:

                cur.execute(
                    """
                    UPDATE raw.ingestion_batches
                    SET
                        status = 'failed',
                        rows_read = %s,
                        rows_loaded = 0,
                        completed_at = CURRENT_TIMESTAMP,
                        error_message = %s
                    WHERE batch_id = %s;
                    """,
                    (
                        rows_read,
                        str(exc)[:4000],
                        batch_id,
                    ),
                )

        print(f"STATUS: FAILED")
        print(f"ERROR: {exc}")

        raise


# =====================================================
# 6. MAIN EXECUTION
# =====================================================

def main():

    parser = argparse.ArgumentParser(
        description="CommerceFlow raw data ingestion pipeline"
    )

    parser.add_argument(
        "--only",
        choices=sorted(SOURCES.keys()),
        help="Load only one selected source table.",
    )

    args = parser.parse_args()

    if not RAW_DIR.exists():
        raise SystemExit(
            f"Raw source directory not found: {RAW_DIR}"
        )

    selected_sources = (
        {args.only: SOURCES[args.only]}
        if args.only
        else SOURCES
    )

    db_user = os.getenv(
        "COMMERCEFLOW_DB_USER",
        "postgres"
    )

    db_password = os.getenv(
        "COMMERCEFLOW_DB_PASSWORD"
    )

    if not db_password:

        db_password = getpass(
            f"PostgreSQL password for {db_user}: "
        )

    total_loaded = 0

    print("\nCOMMERCEFLOW — RAW DATA INGESTION")
    print("=" * 65)

    try:

        with psycopg.connect(
            **DB_CONFIG,
            user=db_user,
            password=db_password,
        ) as conn:

            with conn.cursor() as cur:

                cur.execute(
                    """
                    SELECT
                        current_database(),
                        current_setting('port');
                    """
                )

                database, port = cur.fetchone()

            conn.commit()

            print(f"Connected database: {database}")
            print(f"PostgreSQL port: {port}")

            for table_name, source in selected_sources.items():

                filename, columns = source

                loaded = load_file(
                    conn,
                    table_name,
                    filename,
                    columns,
                )

                total_loaded += loaded

        print("\n" + "=" * 65)
        print("INGESTION EXECUTION FINISHED")
        print(f"New records loaded: {total_loaded:,}")

    except psycopg.Error as exc:

        raise SystemExit(
            f"PostgreSQL error: {exc}"
        ) from exc


if __name__ == "__main__":
    main()
