import pdfplumber
import pandas as pd
import re
from datetime import datetime

def extract_transactions(pdf_path):
    # Initialize list to store transactions
    transactions = []
    
    # Open PDF with pdfplumber
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Extract tables from the page
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    # Skip headers or empty rows
                    if not row or len(row) < 3 or row[0].lower().startswith('date'):
                        continue
                    # Assume columns: date, description, amount (adjust as needed)
                    try:
                        date = row[0].strip()
                        description = row[1].strip()
                        amount = row[-1].strip()  # Last column often amount
                        
                        # Parse date (e.g., "09/04/2025" or "04-Sep-2025")
                        try:
                            date = pd.to_datetime(date).strftime('%Y-%m-%d')
                        except:
                            continue  # Skip rows with invalid dates
                        
                        # Clean amount (e.g., "$50.00" -> 50.00, handle negatives)
                        amount = re.sub(r'[^\d.-]', '', amount)  # Keep digits, decimal, negative
                        amount = float(amount)
                        
                        # Infer category (simple heuristic, customize as needed)
                        category = infer_category(description)
                        
                        transactions.append({
                            'date': date,
                            'category': category,
                            'description': description,
                            'amount': amount
                        })
                    except:
                        continue  # Skip malformed rows
    
    return transactions

def infer_category(description):
    # Simple category inference (customize for your eStatement)
    description = description.lower()
    if 'grocery' in description or 'supermarket' in description:
        return 'Food'
    elif 'bus' in description or 'taxi' in description or 'uber' in description:
        return 'Transport'
    elif 'electricity' in description or 'internet' in description:
        return 'Bills'
    elif 'movie' in description or 'concert' in description:
        return 'Entertainment'
    elif 'clothing' in description or 'store' in description:
        return 'Shopping'
    else:
        return 'Other'

def save_to_csv(transactions, output_csv='expenses.csv'):
    if transactions:
        df = pd.DataFrame(transactions)
        df.to_csv(output_csv, index=False)
        print(f"Saved {len(transactions)} transactions to {output_csv}")
    else:
        print("No transactions found in the PDF.")

if __name__ == '__main__':
    # Replace with your eStatement PDF file path
    pdf_path = '/Users/eunahjung/budgetingWebApp/eStatements/2025-08-26_Statement.pdf'
    transactions = extract_transactions(pdf_path)
    save_to_csv(transactions)