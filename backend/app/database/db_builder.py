import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from models import Base, BusinessDefinition

# Load environment variables
load_dotenv()
APP_DB_URL = os.getenv("APP_DATABASE_URL")
TARGET_DB_URL = os.getenv("TARGET_DATABASE_URL")

def build_dataset_schema(dataset_name: str, csv_folder_path: str):
    """
    Creates a new schema in the Target DB for the specific dataset,
    loads the CSVs into it, and extracts business definitions into the App DB.
    """
    target_engine = create_engine(TARGET_DB_URL)
    app_engine = create_engine(APP_DB_URL)
    
    # Ensure app tables exist
    Base.metadata.create_all(bind=app_engine)

    # 1. Dynamically create the PostgreSQL Schema for this dataset
    with target_engine.connect() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {dataset_name};"))
        conn.commit()
        print(f"Schema '{dataset_name}' created/verified in Target DB.")

    print(f"Scanning {csv_folder_path} for dataset files...")
    
    print(os.getcwd())
    print(os.path.abspath(csv_folder_path))

    for filename in os.listdir(csv_folder_path):
        if filename.endswith(".csv"):
            table_name = filename.replace(".csv", "")
            file_path = os.path.join(csv_folder_path, filename)
            
            try:
                df = pd.read_csv(file_path)
                print(f"Processing table: {table_name}")
                
                # 2. Extract Knowledge / Business Definitions
                if 'column_name' in df.columns and 'value_description' in df.columns:
                    extract_business_logic(df, dataset_name, table_name, app_engine)
                
                # 3. Clean dataframe for Target DB insertion
                cols_to_drop = [c for c in ['original_column_name', 'column_description', 'data_format', 'value_description'] if c in df.columns]
                clean_df = df.drop(columns=cols_to_drop)
                
                # 4. Insert data into the SPECIFIC SCHEMA in the Target Database
                clean_df.to_sql(
                    name=table_name, 
                    con=target_engine, 
                    schema=dataset_name, # <--- This directs it to the right schema
                    if_exists='replace', 
                    index=False
                )
                print(f"Successfully loaded {table_name} into {dataset_name} schema.")
                
            except Exception as e:
                print(f"Error processing {filename}: {str(e)}")

def extract_business_logic(df: pd.DataFrame, dataset_name: str, table_name: str, app_engine):
    """
    Extracts non-null value_description text and saves it.
    Now includes 'dataset_name' so the Knowledge Agent knows which dataset it belongs to.
    """
    logic_df = df.dropna(subset=['value_description'])
    if logic_df.empty:
        return

    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=app_engine)
    db = SessionLocal()

    try:
        for _, row in logic_df.iterrows():
            col_name = row['column_name']
            val_desc = str(row['value_description']).strip()
            
            if val_desc:
                # We prefix the table name with the dataset name so it's globally unique
                new_def = BusinessDefinition(
                    table_name=f"{dataset_name}.{table_name}",
                    column_name=col_name,
                    definition_text=val_desc
                )
                db.add(new_def)
        
        db.commit()
        print(f"Extracted {len(logic_df)} business definitions from {table_name}.csv")
    except Exception as e:
        db.rollback()
        print(f"Failed to save definitions for {table_name}: {str(e)}")
    finally:
        db.close()

if __name__ == "__main__":
    # Example Usage: When onboarding the superhero dataset
    dataset_name = "superhero"
    dataset_path = os.path.join(os.getcwd(), "data/csv_schemas/superhero")
    
    build_dataset_schema(dataset_name, dataset_path)