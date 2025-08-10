import pandas as pd
import numpy as np
from typing import Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def clean_netflix_data(input_file: str) -> Tuple[pd.DataFrame, dict]:
    """
    Clean the Netflix dataset and return the cleaned DataFrame and cleaning statistics.
    """
    try:
        # Read the data
        df = pd.read_csv(input_file)
        cleaning_stats = {
            'original_rows': len(df),
            'cleaning_steps': []
        }

        # 1. Handle missing values
        missing_before = df.isnull().sum().sum()
        df['director'] = df['director'].fillna('Unknown')
        df['cast'] = df['cast'].fillna('Unknown')
        df['country'] = df['country'].fillna('Unknown')
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
        missing_after = df.isnull().sum().sum()
        cleaning_stats['cleaning_steps'].append({
            'step': 'Handle missing values',
            'missing_values_fixed': missing_before - missing_after
        })

        # 2. Clean duration
        df['duration_num'] = df['duration'].str.extract('(\d+)').astype(float)
        df['duration_unit'] = df['duration'].str.extract('([a-zA-Z]+)')
        cleaning_stats['cleaning_steps'].append({
            'step': 'Extract duration numbers and units',
            'rows_processed': len(df)
        })

        # 3. Clean country data
        df['country'] = df['country'].str.split(',').str[0]  # Take first country if multiple
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean country data',
            'rows_processed': len(df)
        })

        # 4. Clean cast data
        df['cast'] = df['cast'].str.replace('"', '')  # Remove quotes
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean cast data',
            'rows_processed': len(df)
        })

        # 5. Clean rating data
        df['rating'] = df['rating'].fillna('Not Rated')
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean rating data',
            'rows_processed': len(df)
        })

        # 6. Extract year and month from date_added
        df['year_added'] = df['date_added'].dt.year
        df['month_added'] = df['date_added'].dt.month
        cleaning_stats['cleaning_steps'].append({
            'step': 'Extract year and month from date_added',
            'rows_processed': len(df)
        })

        # 7. Clean description
        df['description'] = df['description'].str.strip()
        df['description'] = df['description'].fillna('No description available')
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean description',
            'rows_processed': len(df)
        })

        # 8. Remove duplicates
        duplicates_before = df.duplicated().sum()
        df = df.drop_duplicates()
        duplicates_after = df.duplicated().sum()
        cleaning_stats['cleaning_steps'].append({
            'step': 'Remove duplicates',
            'duplicates_removed': duplicates_before - duplicates_after
        })

        # 9. Clean type column
        df['type'] = df['type'].str.strip()
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean type column',
            'rows_processed': len(df)
        })

        # 10. Clean listed_in (genres)
        df['listed_in'] = df['listed_in'].str.strip()
        cleaning_stats['cleaning_steps'].append({
            'step': 'Clean genres',
            'rows_processed': len(df)
        })

        # Final statistics
        cleaning_stats['final_rows'] = len(df)
        cleaning_stats['columns_cleaned'] = list(df.columns)

        return df, cleaning_stats

    except Exception as e:
        logger.error(f"Error cleaning data: {str(e)}")
        raise

def main():
    try:
        # Clean the data
        df, stats = clean_netflix_data('netflix_cleaned.csv')
        
        # Save the cleaned data
        df.to_csv('netflix_cleaned_processed.csv', index=False)
        
        # Print cleaning statistics
        print("\nData Cleaning Statistics:")
        print(f"Original rows: {stats['original_rows']}")
        print(f"Final rows: {stats['final_rows']}")
        print("\nCleaning steps performed:")
        for step in stats['cleaning_steps']:
            print(f"- {step['step']}: {step.get('rows_processed', step.get('missing_values_fixed', step.get('duplicates_removed', 'N/A')))}")
        
        print("\nCleaned data saved to 'netflix_cleaned_processed.csv'")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main() 