import csv
from pprint import pprint 
from datetime import datetime

#File path
pathA = "data/ListA.csv"
pathB = "data/ListB.csv"

#Validate date format - if the date is not in the correct format, return False
def validate_date(date_str: str, format: str) -> bool:
    try:
        datetime.strptime(date_str, format) # Change string to datetime object if format is correct return True
        return True

    except ValueError:
        return False

#Validate a single row and return a list of errors
def validate_row(row: dict, date_format: str) -> list:
    errors = []

    #Validate date format
    if not validate_date(row['Transaction Date'], date_format):
        errors.append("Invalid date format")
    
    #Validate numeric fields
    numeric_fields = ['Amount', 'Fees1', 'Fees2', 'Net Total']

    for field in numeric_fields:
        try:
            float(row[field].replace(",", ""))

        except ValueError:
            errors.append(f"Invalid {field}")

    return errors

    

#Return a dictionary of values from a column in a csv file
def load_csv_data(path: str, key_column: str, date_format: str) -> dict:

    '''
    return format 
    {'2696111': {
                '#': '1',
                'Amount': '3,900.00',
                'Fees1': '-0.8',
                'Fees2': '-21.3',
                'Net Total': '3,877.90',
                'Order Number': '2696111',
                'Status': 'Success',
                'Transaction Date': '2025-04-16'    
            }
        }
    '''
    
    with open(path, "r") as file:
        reader = csv.DictReader(file)
        result = {}

        #Validate each row and only store valid rows
        for row in reader:
            errors = validate_row(row, date_format)
            if errors:
                print(f"Errors in row {row[key_column]}: {errors}")
            else:
                result[row[key_column]] = row

        return result

def write_csv(filename: str, data: dict, keys: set):

    #Get fieldnames from first row of data
    fieldnames = list(data.values())[0].keys() #Using list

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        #Write header to csv file
        writer.writeheader()

        #Write rows to csv file
        for key in keys:
            writer.writerow(data[key])

def main():

    try:
        #Store data in variable and validate date format
        data_a = load_csv_data(pathA, "Order Number", "%Y-%m-%d")
        data_b = load_csv_data(pathB, "Invoice Number", "%d-%m-%Y")

        #Store keys in variable as a set for intersection
        order_numbers = set(data_a.keys())
        invoice_numbers = set(data_b.keys())

        #Find the intersection of the two sets
        match = order_numbers & invoice_numbers
        missing_in_A = invoice_numbers - order_numbers
        missing_in_B = order_numbers - invoice_numbers

        #write to csv file
        write_csv("output/Matched_Records.csv", data_a, match)
        write_csv("output/Missing_In_A.csv", data_b, missing_in_A)
        write_csv("output/Missing_In_B.csv", data_a, missing_in_B)
        
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}")

    except Exception as e:
        print(f"Error: {e}")

    finally:
        print("Operation completed")

if __name__ == "__main__":
    main()



